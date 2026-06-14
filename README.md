# Causal Inference Trading Platform

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-yellow.svg)
![License](https://img.shields.io/badge/license-Confidential-red.svg)

**Causal Inference Trading** is an industrial-grade, gamified analytics system designed to transition quantitative research from spurious correlation-based models to true causal inference. 

By integrating state-of-the-art causal libraries (`DoWhy`, `EconML`, `CausalML`) with a scalable FastAPI backend, the platform evaluates the resilience, robustness, and mathematical validity of trading signals under unobserved confounding and simulated market stress.

---

## 📖 Comprehensive Documentation
For a deep dive into the underlying mathematics, Directed Acyclic Graphs (DAGs), Double Machine Learning estimations, and AWS deployment architecture, please see the official **[Engineering Documentation (PDF)](DOCUMENTATION.pdf)** included in this repository.

## 🚀 Quick Start

### 1. Local Setup (Docker)
The easiest way to spin up the entire platform (FastAPI Backend + PostgreSQL Database) locally is using Docker.

```bash
# Build and run the containers
docker-compose up --build
```
The API will be available at `http://localhost:8000`.

### 2. Manual Installation
If you prefer to run the system natively:

```bash
# Create a virtual environment
python -m venv venv

# Activate environment (Windows)
.\venv\Scripts\activate

# Install heavy causal math dependencies
pip install -r requirements.txt

# Run the API server
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

## 🧪 Running Tests
The platform includes rigorous unit and integration tests mimicking end-to-end causal trading pipelines.

```bash
pytest tests/
```

## 🧩 Core Architecture Modules
- **`backend/causal/`**: Contains the `DAGBuilder`, `CausalDiscovery` algorithms, and `TreatmentEffectEstimators` (Propensity Score Matching, Backdoor Regression, DML).
- **`backend/trading/`**: Contains the continuous position-sizing `BacktestEngine` and the Out-Of-Sample `StrategyValidator`.
- **`backend/gamification/`**: Tracks XP and awards badges (e.g., *Causal Trader*, *IV Maestro*) based on strategy robustness.
- **`.github/workflows/`**: Automated CI/CD pipeline to deploy the application straight to Amazon ECS.

---

**© ZeTheta Algorithms Private Limited. Strictly Private and Confidential – Not for Circulation.**
