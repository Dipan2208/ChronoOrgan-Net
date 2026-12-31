<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:071B33,35:123B5D,70:168AAD,100:48CAE4&height=220&section=header&text=ChronoOrgan-Net&fontSize=48&fontColor=FFFFFF&fontAlignY=38&desc=Hybrid%20Quantum-Classical%20Spatiotemporal%20Graph%20for%20ICU%20Cascade%20Prediction&descSize=15&descAlignY=60&animation=fadeIn" width="100%" alt="ChronoOrgan-Net Banner"/>

# ChronoOrgan-Net

**A real-time predictive Digital Twin for the ICU.**

*Anticipating multi-organ dysfunction cascades before critical alarms fire.*

<br/>

[![Live Demo](https://img.shields.io/badge/LIVE%20DASHBOARD-168AAD?style=for-the-badge&logo=vercel&logoColor=white)](https://chronoorgan-net.vercel.app)
[![Backend API](https://img.shields.io/badge/BACKEND%20API-123B5D?style=for-the-badge&logo=render&logoColor=white)](https://chronoorgan-net-backend.onrender.com)
[![API Docs](https://img.shields.io/badge/SWAGGER%20DOCS-071B33?style=for-the-badge&logo=fastapi&logoColor=48CAE4)](https://chronoorgan-net-backend.onrender.com/docs)
[![License: MIT](https://img.shields.io/badge/LICENSE-MIT-48CAE4?style=for-the-badge&labelColor=071B33)](LICENSE)

<br/>

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-Geometric-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![PennyLane](https://img.shields.io/badge/PennyLane-VQC-1F1F1F?style=flat-square&logo=python&logoColor=white)](https://pennylane.ai/)
[![React 19](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Redis](https://img.shields.io/badge/Redis-Hot_Buffer-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Cold_Storage-47A248?style=flat-square&logo=mongodb&logoColor=white)](https://mongodb.com/)

<br/>

**[Overview](#-overview) · [Live Links](#-live-deployment) · [Screenshots](#-interface-showcase) · [Workspaces](#-clinical-workspaces) · [Architecture](#-architecture--workflow) · [Quick Start](#-quick-start)**

</div>

---

<div align="center">

## ✦ Overview

</div>

ICU telemetry today is highly reactive—alarms sound only *after* a patient's vitals cross a critical threshold. By the time Multi-Organ Dysfunction Syndrome (MODS) becomes clinically apparent, systemic cascade failure has already begun.

**ChronoOrgan-Net** turns reactive monitoring into proactive simulation:

| Capability | How It Works |
|:---|:---|
| **Quantum-Classical Encoding** | Ingests 125Hz high-frequency telemetry (ECG, ABP, RESP) and compresses it with a TCN + 8-qubit **Quantum Variational Circuit (VQC)** into a unified 128-dim patient state vector. |
| **Spatiotemporal Organ Graph** | Models the human body as a 5-node graph (**Heart, Lungs, Brain, Liver, Kidneys**) using an **STGCN** to forecast how deterioration in one organ cascades to others. |
| **MARL Intervention Sandbox** | Lets physicians simulate therapy combinations (IV Fluids, Vasopressors, Oxygen Support, Dialysis/CRRT) and evaluate recovery or penalty scores *before* intervening. |
| **Explainable AI & Dual-Tier Speed** | Pairs live GNN/SHAP explanations with a **Redis** hot buffer and **MongoDB** cold time-series storage for sub-millisecond streaming and animated historical trajectories. |

---

<div align="center">

## ✦ Live Deployment

| Service | Platform | URL |
|:---|:---|:---|
| **Frontend Dashboard** | Vercel | [chronoorgan-net.vercel.app](https://chronoorgan-net.vercel.app) |
| **Backend API** | Render | [chronoorgan-net-backend.onrender.com](https://chronoorgan-net-backend.onrender.com) |
| **Interactive API Docs** | Swagger UI | [chronoorgan-net-backend.onrender.com/docs](https://chronoorgan-net-backend.onrender.com/docs) |

</div>

---

<div align="center">

## ✦ Interface Showcase

*Responsive role-based clinical workspaces optimized for low-latency browser rendering.*

<table>
<tr>
<td width="50%" align="center" valign="top">

### 1. Interactive Digital Twin
Systemic cascade warning and glowing organ hazard mapping with live 125Hz telemetry streams.

<img src="docs/digital-twin.png" width="100%" alt="Interactive Digital Twin"/>

</td>
<td width="50%" align="center" valign="top">

### 2. MARL Intervention Sandbox
Simulate IV Fluids, Vasopressors, Oxygen Support, and Dialysis/CRRT with instant reward and trajectory updates.

<img src="docs/marl-sandbox.png" width="100%" alt="MARL Intervention Sandbox"/>

</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">

### 3. Historical Trajectory (Cold Storage)
Animated trendlines pulling from MongoDB to track temporal recovery or decline across individual organs.

<img src="docs/trajectory.png" width="100%" alt="Historical Trajectory"/>

</td>
<td width="50%" align="center" valign="top">

### 4. Dynamic Nurse Task Queue
AI-prioritized intervention queue translating live risk spikes (e.g., GCS drops, renal decline) into scored tasks.

<img src="docs/nurse-queue.png" width="100%" alt="Dynamic Nurse Task Queue"/>

</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">

### 5. Quantum VQC & SHAP Explainer
Live latent embedding matrix and SHAP feature importance alongside interactive clinical input sliders.

<img src="docs/vqc-shap.png" width="100%" alt="Quantum VQC and SHAP Explainer"/>

</td>
<td width="50%" align="center" valign="top">

### 6. Patient & Family Status Hub
Plain-English stability summary translating predictive telemetry into heart rhythm, oxygen level, and organ status.

<img src="docs/patient-hub.png" width="100%" alt="Patient and Family Status Hub"/>

</td>
</tr>
</table>

</div>

---

<div align="center">

## ✦ Clinical Workspaces

*The interface dynamically adapts to the active clinical role.*

| Role | Workspace | Key Capabilities |
|:---|:---|:---|
| **Physician** | Digital Twin Sandbox | Monitor 125Hz waveforms, inspect spatiotemporal organ hazards, and simulate therapies via the MARL Sandbox against the PyTorch backend. |
| **Nurse** | Dynamic Task Re-ranker | Replaces static shift checklists with a live AI-scored queue triggered by subtle trajectory shifts (e.g., acute HR spikes). |
| **Patient & Family** | Status Hub | Converts complex predictive metrics into a calm, plain-English traffic-light stability report with one-click export. |

</div>

---

<div align="center">

## ✦ Architecture & Workflow

*Bridging an ultra-low-latency streaming buffer with hybrid quantum-classical deep learning.*

```mermaid
flowchart LR
  subgraph Frontend["React UI (Vite + TS)"]
    UI["Dashboard Panels"]
    CAN["Canvas Waveforms"]
    REC["Recharts / Tickers"]
  end

  subgraph Backend["FastAPI Engine"]
    WS["WebSocket Manager"]
    REST["REST Endpoints"]
    FLUSH["Async Flusher"]
  end

  subgraph AI_Pipeline["PyTorch Neuro-Symbolic Engine"]
    TCN["Waveform TCN"]
    VQC["Quantum VQC Encoder"]
    STGCN["Spatiotemporal GCN"]
    MARL["Multi-Agent RL"]
  end

  subgraph Storage["Dual-Tier Database"]
    REDIS[("Redis (In-Memory)<br/>Sub-ms Hot Buffer")]
    MONGO[("MongoDB (Cold)<br/>Time-Series History")]
  end

  Frontend -- "Action Payloads" --> REST
  Frontend <== "125Hz Live Data" ==> WS
  WS --> REDIS
  REST --> AI_Pipeline
  FLUSH -- "Batches every 5s" --> MONGO
  REST -- "Historical Query" --> MONGO
```

</div>

### The 5-Step Execution Pipeline

1. **Ingestion & Buffering (Redis):** High-frequency ECG, ABP, and RESP waveforms alongside clinical labs are immediately buffered in Redis to prevent database locking.
2. **Quantum-Classical Encoding:** `WaveformTCNCompressor` extracts temporal embeddings from waveforms, fused with clinical features inside an 8-qubit `QuantumVQCEncoder` to produce a 128-dimensional patient state vector.
3. **Spatiotemporal Graph Prediction:** `PhysiologyGraphBuilder` maps the state onto a 5-node organ graph (Heart, Lungs, Brain, Liver, Kidneys). `STGCN` computes both system-wide cascade risk and per-organ hazard scores.
4. **Intervention Sandbox (MARL):** Adjusting therapy sliders triggers `POST /api/marl/step`. `ChronoOrganNetMultiAgentEnv` simulates the adversarial interplay between disease progression (`Patho-Agent`) and therapy (`Therapy-Agent`), returning updated organ states and rewards.
5. **Temporal Bridge (MongoDB):** Every 5 seconds, an async background flusher commits the latest snapshot from Redis to MongoDB (`chronoorgan_net`). The UI polls `/api/history/{metric}` to render live scrolling ICU trendlines.

---

<div align="center">

## ✦ Tech Stack

| Layer | Technologies |
|:---|:---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Recharts, HTML5 Canvas |
| **Backend** | Python 3.12, FastAPI, Uvicorn, WebSockets, Docker |
| **AI & Quantum** | PyTorch, PyTorch Geometric (STGCN), PennyLane (8-qubit VQC), Custom MARL, SHAP & GNNExplainer |
| **Data Layer** | Redis (Upstash TLS hot buffer), MongoDB Atlas (time-series cold storage) |
| **Deployment** | Vercel (Frontend), Render (Dockerized Backend) |

</div>

---

<div align="center">

## ✦ Environment Variables

*Never commit `.env` files to version control—configure them locally or inside Render / Vercel.*

| Location | Variable | Description |
|:---|:---|:---|
| `backend/.env` / Render | `MONGO_URI` | MongoDB Atlas connection string |
| `backend/.env` / Render | `REDIS_URL` | Redis connection string (use `rediss://` for Upstash TLS) |
| `frontend/.env` / Vercel | `VITE_API_URL` | Deployed backend base URL (e.g., `https://chronoorgan-net-backend.onrender.com`) |

</div>

---

<div align="center">

## ✦ Quick Start

*Ensure you have **Python 3.12**, **Node.js**, and local or cloud instances of **Redis** and **MongoDB**.*

</div>

**1. Clone & Start the FastAPI Backend**

```powershell
git clone https://github.com/Dipan2208/ChronoOrgan-Net.git
cd ChronoOrgan-Net/backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.main:app --reload
```

**2. Start the React Frontend** *(in a separate terminal)*

```powershell
cd ChronoOrgan-Net/frontend
npm install
npm run dev
```

Open `http://localhost:5173` and click **Toggle Live Engine** in the top-right header to start the WebSocket telemetry stream.

---

<div align="center">

## ✦ Author

**Dipanjana Ghosh**  
*Computer Science & Engineering Undergraduate · VIT-AP University*

<br/>

[![Portfolio](https://img.shields.io/badge/PORTFOLIO-168AAD?style=for-the-badge&logo=vercel&logoColor=white)](https://dipanjana-portfolio.vercel.app)
[![LinkedIn](https://img.shields.io/badge/LINKEDIN-123B5D?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/dipanjana-ghosh-a99a522b6)
[![GitHub](https://img.shields.io/badge/GITHUB-071B33?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Dipan2208)
[![Email](https://img.shields.io/badge/EMAIL-48CAE4?style=for-the-badge&logo=gmail&logoColor=071B33)](mailto:dipanjanaghosh489@gmail.com)

<br/>

<sub>Released under the <a href="LICENSE">MIT License</a> · © 2026 Dipanjana Ghosh</sub>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:071B33,35:123B5D,70:168AAD,100:48CAE4&height=110&section=footer" width="100%" alt="Footer Wave"/>

</div>
