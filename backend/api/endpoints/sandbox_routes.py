"""Modular v2 MARL 'What-If' intervention sandbox and counterfactual rollout routes."""

from typing import Any, Callable, Dict, List, Optional

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.marl.env_simulator import ChronoOrganNetMultiAgentEnv

ORGAN_NAMES = ["Renal", "Pulmonary", "Cardiovascular", "Hepatic", "CNS"]
PATHO_STRESSORS = ["Renal Stress", "Pulmonary Stress", "Cardiovascular Stress"]
THERAPY_NAMES = ["IV Fluids", "Vasopressors", "Oxygen Support (FiO2/PEEP)", "Dialysis (CRRT)"]


class RolloutRequest(BaseModel):
    horizon_steps: int = Field(default=6, ge=1, le=24, description="Simulated hours forward")
    patho_action: List[float] = Field(
        default=[0.15, 0.1, 0.08],
        min_length=3,
        max_length=3,
        description="Stressors in [0, 1]: [Renal, Pulmonary, Cardiovascular]",
    )
    therapy_action: List[float] = Field(
        default=[0.3, 0.2, 0.4, 0.0],
        min_length=4,
        max_length=4,
        description="Doses in [0, 1]: [IV Fluids, Vasopressors, Oxygen, Dialysis]",
    )
    seed: Optional[int] = Field(default=42, description="Optional seed for reproducible comparisons")


def _serialize_obs(obs: Dict[str, Any]) -> Dict[str, Any]:
    return {
        agent: {
            "organ_states": [round(float(x), 4) for x in state["organ_states"]],
            "vitals_and_labs": [round(float(x), 4) for x in state["vitals_and_labs"]],
            "active_interventions": [round(float(x), 4) for x in state["active_interventions"]],
        }
        for agent, state in obs.items()
    }


def _simulate_trajectory(
    horizon_steps: int,
    patho_action: np.ndarray,
    therapy_action: np.ndarray,
    seed: Optional[int],
) -> Dict[str, Any]:
    """Run an isolated rollout so counterfactual comparisons never mutate the live session."""
    env = ChronoOrganNetMultiAgentEnv()
    obs, _ = env.reset(seed=seed)
    steps: List[Dict[str, Any]] = []
    cumulative_reward = 0.0

    for hour in range(1, horizon_steps + 1):
        obs, rewards, terminated, truncated, _ = env.step(
            {"patho_agent": patho_action, "therapy_agent": therapy_action}
        )
        therapy_reward = float(rewards.get("therapy_agent", 0.0))
        cumulative_reward += therapy_reward
        organ_states = obs["therapy_agent"]["organ_states"]
        # In ChronoOrganNetMultiAgentEnv, organ_states measure dysfunction/failure risk (0 = healthy, 1 = failed)
        mean_dysfunction = float(np.mean(organ_states))
        steps.append(
            {
                "hour": hour,
                "mean_dysfunction_index": round(mean_dysfunction, 4),
                "therapy_reward": round(therapy_reward, 4),
                "organ_dysfunction": {
                    ORGAN_NAMES[i]: round(float(organ_states[i]), 4)
                    for i in range(len(ORGAN_NAMES))
                },
            }
        )
        if terminated.get("__all__", False) or truncated.get("__all__", False):
            break

    final_dysfunction = steps[-1]["mean_dysfunction_index"] if steps else 0.0
    return {
        "steps_completed": len(steps),
        "cumulative_therapy_reward": round(cumulative_reward, 4),
        "final_mean_dysfunction_index": round(final_dysfunction, 4),
        "trajectory": steps,
    }


def create_sandbox_router(get_context: Callable[[], Optional[Any]]) -> APIRouter:
    router = APIRouter(prefix="/api/v2/sandbox", tags=["MARL What-If Sandbox (v2)"])

    @router.get("/schema")
    def get_sandbox_schema() -> Dict[str, Any]:
        """Describe the MARL agents, organ indices, and intervention action vectors."""
        return {
            "organs": ORGAN_NAMES,
            "patho_agent_actions": PATHO_STRESSORS,
            "therapy_agent_actions": THERAPY_NAMES,
            "action_bounds": [0.0, 1.0],
            "max_episode_hours": 24,
        }

    @router.post("/reset")
    async def reset_sandbox() -> Dict[str, Any]:
        ctx = get_context()
        if ctx is None:
            raise HTTPException(status_code=503, detail="Simulator not initialized.")
        obs, _ = ctx.marl_env.reset()
        return {
            "status": "reset_success",
            "organs": ORGAN_NAMES,
            "observation": _serialize_obs(obs),
        }

    @router.post("/rollout")
    async def compare_counterfactual_rollout(req: RolloutRequest) -> Dict[str, Any]:
        """Compare 'No Intervention' vs 'Proposed Therapy' over the next N simulated hours."""
        p_act = np.array(np.clip(req.patho_action, 0.0, 1.0), dtype=np.float32)
        t_act = np.array(np.clip(req.therapy_action, 0.0, 1.0), dtype=np.float32)
        zero_therapy = np.zeros(4, dtype=np.float32)

        baseline = _simulate_trajectory(req.horizon_steps, p_act, zero_therapy, req.seed)
        intervention = _simulate_trajectory(req.horizon_steps, p_act, t_act, req.seed)

        dysfunction_delta = round(
            intervention["final_mean_dysfunction_index"] - baseline["final_mean_dysfunction_index"], 4
        )
        reward_delta = round(
            intervention["cumulative_therapy_reward"] - baseline["cumulative_therapy_reward"], 4
        )

        # Lower dysfunction index = healthier patient; higher cumulative reward = better net policy
        if dysfunction_delta < -0.01 and reward_delta >= 0:
            recommendation = "Proposed therapy reduced simulated organ dysfunction versus no intervention."
        elif dysfunction_delta > 0.01 or reward_delta < -0.5:
            recommendation = "Proposed therapy worsened simulated outcomes (possible over-dosing/toxicity penalty); adjust doses."
        else:
            recommendation = "Minimal net difference versus baseline over this horizon."

        return {
            "horizon_steps": req.horizon_steps,
            "patho_action": [round(float(x), 3) for x in p_act],
            "therapy_action": [round(float(x), 3) for x in t_act],
            "no_intervention_baseline": baseline,
            "proposed_therapy_rollout": intervention,
            "comparison": {
                "final_dysfunction_delta": dysfunction_delta,
                "cumulative_reward_delta": reward_delta,
                "note": "Negative final_dysfunction_delta means LOWER organ failure risk (better).",
                "recommendation": recommendation,
            },
            "disclaimer": "Synthetic physiological simulator for research & decision-support demonstration only.",
        }

    return router
