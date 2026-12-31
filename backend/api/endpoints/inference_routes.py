"""Modular v2 inference, uncertainty, graph-schema, and pathway-attribution routes."""

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import torch
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


class UncertaintyForecastRequest(BaseModel):
    subject_id: int = Field(..., json_schema_extra={"example": 1001})
    waveforms: Dict[str, List[float]] = Field(
        ...,
        json_schema_extra={
            "example": {
                "ECG": [0.1] * 10,
                "ABP": [110.0] * 10,
                "RESP": [18.0] * 10,
            }
        },
    )
    vitals_and_labs: Dict[str, float] = Field(
        ...,
        json_schema_extra={
            "example": {
                "creatinine": 1.4,
                "bun": 22.0,
                "urine_output": 35.0,
                "spo2": 0.96,
                "respiratory_rate": 18.0,
                "pao2_fio2": 320.0,
                "heart_rate": 88.0,
                "mean_arterial_pressure": 72.0,
                "systolic_bp": 115.0,
                "bilirubin_total": 0.9,
                "alt": 25.0,
                "ast": 30.0,
                "gcs": 15.0,
                "pupil_reaction": 1.0,
                "temperature": 37.0,
            }
        },
    )
    n_samples: int = Field(default=8, ge=3, le=30, description="Perturbation samples for uncertainty spread")
    noise_std: float = Field(default=0.03, ge=0.0, le=0.2, description="Relative Gaussian noise scale for sensitivity")


def _validate_waveforms(waveforms: Dict[str, List[float]]) -> Dict[str, List[float]]:
    normalized = {k: list(v) for k, v in waveforms.items()}
    provided_lengths = {k: len(v) for k, v in normalized.items() if len(v) > 0}
    target_len = next(iter(provided_lengths.values()), 100)
    if any(length != target_len for length in provided_lengths.values()):
        raise HTTPException(
            status_code=422,
            detail=f"Waveform length mismatch: {provided_lengths}. All channels must match length.",
        )
    if target_len < 10:
        raise HTTPException(
            status_code=422,
            detail=f"Waveforms must have at least 10 data points (got {target_len}).",
        )
    for ch in ("ECG", "ABP", "RESP"):
        if ch not in normalized or len(normalized[ch]) == 0:
            normalized[ch] = [0.0] * target_len
    return normalized


def create_inference_router(
    get_context: Callable[[], Optional[Any]],
    build_model_inputs: Callable[[Any, Any], Tuple[torch.Tensor, torch.Tensor]],
    patient_schema: type[BaseModel],
) -> APIRouter:
    router = APIRouter(prefix="/api/v2/inference", tags=["Inference & Explainability (v2)"])

    @router.get("/graph-schema")
    def get_graph_schema() -> Dict[str, Any]:
        """Return the 5-organ nodes, their biomarkers, and the 9 directed cascade edges."""
        ctx = get_context()
        if ctx is None:
            raise HTTPException(status_code=503, detail="Models not loaded yet.")

        builder = ctx.graph_builder
        edges = builder.base_edges.tolist()
        pathways = [
            {
                "edge_index": idx,
                "source": builder.get_organ_name(src),
                "target": builder.get_organ_name(dst),
                "pathway": f"{builder.get_organ_name(src)} -> {builder.get_organ_name(dst)}",
            }
            for idx, (src, dst) in enumerate(zip(edges[0], edges[1]))
        ]
        node_biomarkers = {
            "Renal": ["creatinine", "bun", "urine_output"],
            "Pulmonary": ["spo2", "respiratory_rate", "pao2_fio2"],
            "Cardiovascular": ["heart_rate", "mean_arterial_pressure", "systolic_bp"],
            "Hepatic": ["bilirubin_total", "alt", "ast"],
            "CNS": ["gcs", "pupil_reaction", "temperature"],
        }
        return {
            "num_nodes": len(builder.ORGAN_MAP),
            "num_edges": len(pathways),
            "organs": [builder.get_organ_name(i) for i in range(len(builder.ORGAN_MAP))],
            "node_biomarkers": node_biomarkers,
            "directed_pathways": pathways,
        }

    @router.post("/forecast")
    async def forecast_with_uncertainty(req: UncertaintyForecastRequest) -> Dict[str, Any]:
        """Run ST-GCN cascade prediction with perturbation-based uncertainty estimates."""
        ctx = get_context()
        if ctx is None:
            raise HTTPException(status_code=503, detail="Models not loaded yet.")

        waves = _validate_waveforms(req.waveforms)
        slice_obj = patient_schema(
            subject_id=req.subject_id,
            waveforms=waves,
            vitals_and_labs=req.vitals_and_labs,
        )
        history_tensor, edge_weights = build_model_inputs(slice_obj, ctx)
        flat_weights = edge_weights.squeeze()

        with torch.no_grad():
            base_hazards, base_cascade = ctx.stgcn_model(
                history_tensor, ctx.graph_builder.base_edges, flat_weights
            )

        # Estimate local predictive sensitivity (uncertainty proxy) via small Gaussian perturbations
        cascade_samples: List[float] = [float(base_cascade[0, 0].item())]
        organ_samples: List[List[float]] = [
            [float(base_hazards[0, i].item()) for i in range(5)]
        ]
        with torch.no_grad():
            for _ in range(req.n_samples - 1):
                noisy_hist = history_tensor + torch.randn_like(history_tensor) * req.noise_std
                noisy_hazards, noisy_cascade = ctx.stgcn_model(
                    noisy_hist, ctx.graph_builder.base_edges, flat_weights
                )
                cascade_samples.append(float(noisy_cascade[0, 0].item()))
                organ_samples.append([float(noisy_hazards[0, i].item()) for i in range(5)])

        cascade_arr = np.array(cascade_samples, dtype=np.float32)
        organ_arr = np.array(organ_samples, dtype=np.float32)
        cascade_std = float(np.std(cascade_arr))
        cascade_mean = float(np.mean(cascade_arr))

        if cascade_std < 0.02:
            confidence_band = "High"
        elif cascade_std < 0.06:
            confidence_band = "Moderate"
        else:
            confidence_band = "Low (Review Inputs)"

        organ_summary = {
            ctx.graph_builder.get_organ_name(i): {
                "hazard_mean": round(float(np.mean(organ_arr[:, i])), 4),
                "uncertainty_std": round(float(np.std(organ_arr[:, i])), 4),
            }
            for i in range(5)
        }

        edges = ctx.graph_builder.base_edges.tolist()
        named_attention = sorted(
            [
                {
                    "pathway": f"{ctx.graph_builder.get_organ_name(src)} -> {ctx.graph_builder.get_organ_name(dst)}",
                    "weight": round(float(flat_weights[idx].item()), 4),
                }
                for idx, (src, dst) in enumerate(zip(edges[0], edges[1]))
            ],
            key=lambda item: item["weight"],
            reverse=True,
        )

        return {
            "subject_id": req.subject_id,
            "cascade_alert_probability": round(cascade_mean, 4),
            "uncertainty_std": round(cascade_std, 4),
            "confidence_band": confidence_band,
            "uncertainty_method": "latent_perturbation_spread",
            "n_samples": req.n_samples,
            "organ_specific_hazards": organ_summary,
            "ranked_attention_pathways": named_attention,
            "research_note": (
                "Weights are currently uncalibrated prototype weights; train on MIMIC-IV cohorts "
                "before reporting clinical calibration (AUROC/Brier/ECE)."
            ),
        }

    @router.post("/explain")
    async def explain_pathways(data: patient_schema) -> Dict[str, Any]:  # type: ignore[valid-type]
        """Return ranked organ-to-organ cascade pathways using PhysiologyGNNExplainer."""
        ctx = get_context()
        if ctx is None:
            raise HTTPException(status_code=503, detail="Models not loaded yet.")

        history_tensor, edge_weights = build_model_inputs(data, ctx)
        explanations = ctx.gnn_explainer.explain_cascade(
            history_tensor, ctx.graph_builder.base_edges, edge_weights
        )
        return {
            "subject_id": getattr(data, "subject_id", None),
            "num_pathways_evaluated": len(explanations),
            "top_pathway": explanations[0] if explanations else None,
            "cascade_pathway_importance": explanations,
        }

    return router
