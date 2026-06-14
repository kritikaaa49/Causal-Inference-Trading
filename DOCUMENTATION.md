# Causal Inference Trading Platform
## Official Engineering & Architecture Documentation
**Version:** 1.0.0
**Company:** ZeTheta Algorithms Private Limited
**Confidentiality:** STRICTLY PRIVATE & CONFIDENTIAL

---

## 1. Executive Summary
The Causal Inference Trading platform is an industrial-grade analytics system designed to transition quantitative research from correlation-based models to true causal inference. It serves as both a gamified educational platform and a robust backtesting engine, enabling players and researchers to build trading models based on identified cause-and-effect market drivers.

By integrating state-of-the-art causal libraries (`DoWhy`, `EconML`, `CausalML`) with a scalable FastAPI backend, the platform evaluates the resilience, robustness, and mathematical validity of trading signals under unobserved confounding and simulated market stress.

---

## 2. Architectural Overview

### 2.1 Technology Stack
- **Backend Framework:** FastAPI (Python 3.9+)
- **Database:** PostgreSQL (with SQLAlchemy ORM)
- **Causal Inference Engine:** DoWhy, EconML, CausalML, PyMC
- **Data Manipulation:** Pandas, NumPy, NetworkX
- **Testing & Deployment:** Pytest, Docker, Amazon ECS (via GitHub Actions)

### 2.2 Core Modules
1. **Infrastructure & Database:** Manages user profiles, historical backtest data, and stored Directed Acyclic Graphs (DAGs).
2. **Causal Framework:** Constructs graphical models and mathematically isolates confounders via backdoor and frontdoor criteria.
3. **Estimation & Effects:** Computes the Average Treatment Effect (ATE) and Conditional Average Treatment Effect (CATE) using Double Machine Learning.
4. **Trading Strategy Engine:** Converts causal effect magnitudes into risk-adjusted position sizes and calculates financial performance metrics (Sharpe Ratio, Maximum Drawdown).
5. **Gamification Engine:** Assesses strategy robustness and awards achievements (XP, Badges) based on rigorous out-of-sample testing.

---

## 3. Causal Framework & Discovery Module

### 3.1 Directed Acyclic Graphs (DAGs)
The `DAGBuilder` (located in `backend/causal/dag_builder.py`) utilizes `networkx` to represent assumptions about market mechanics. 
- **Nodes** represent market variables (e.g., Interest Rates, Market Regime, Asset Returns).
- **Edges** represent direct causal relationships.
- **Acyclicity Verification:** The engine strictly enforces DAG constraints to prevent logical feedback loops.
- **Confounder Identification:** Traverses ancestral paths to dynamically discover variables that act as confounders between a specific treatment (signal) and outcome (returns).

### 3.2 Causal Discovery
The `CausalDiscovery` class provides architectural stubs for unsupervised learning of causal structures. It is designed to wrap constraint-based methods (Peter-Clark/FCI algorithms) and score-based methods (Greedy Equivalence Search) to mine historical data for undiscovered causal links.

---

## 4. Estimation & Sensitivity Analysis

### 4.1 Treatment Effect Estimator
The `TreatmentEffectEstimator` class (`backend/causal/estimators.py`) abstracts the complex `DoWhy` pipeline into accessible APIs:
- **`identify_effect()`**: Analyzes the DAG to find valid statistical adjustment sets.
- **`estimate_effect_multiple_methods()`**: Computes the causal effect simultaneously using:
  - Propensity Score Matching
  - Backdoor Linear Regression
  - Propensity Score Stratification
- **`estimate_heterogeneous_effect()`**: Employs `EconML`'s Linear Double Machine Learning (DML) to compute Conditional Average Treatment Effects (CATE), enabling strategies tailored to specific market regimes.

### 4.2 Sensitivity & Robustness
A causal model is only as strong as its resistance to hidden biases. The `SensitivityAnalyzer` runs refutations:
- **Random Common Cause Refuter:** Injects a fake confounder.
- **Placebo Treatment Refuter:** Replaces the treatment with a randomized permutation.
- **Dummy Outcome Refuter:** Replaces the outcome with a random variable.
If the estimated causal effect drastically changes under these refuters, the strategy is flagged as highly fragile.

---

## 5. Trading & Backtesting Engine

### 5.1 Continuous Position Sizing
Traditional models often trigger binary Long/Short signals. The `BacktestEngine` (`backend/trading/engine.py`) takes a sophisticated approach:
- **Magnitude Scaling:** Positions are sized proportionally to the mathematical magnitude of the estimated causal effect.
- **Causal Uncertainty Penalty:** Positions are scaled *inversely* to the Standard Error (uncertainty) of the causal estimate. Highly uncertain signals are starved of capital to protect the portfolio.

### 5.2 Performance Metrics & Validation
- **Financial Profiling:** The engine computes Annualized Sharpe Ratios, Maximum Drawdowns, and Cumulative Returns.
- **Out-Of-Sample Testing:** The `StrategyValidator` enforces chronological train/test splits, calculating the "Sharpe Degradation Percentage" to expose overfitted, spurious correlations.
- **Stress Testing:** Injects Gaussian noise directly into the causal signals. A robust strategy must survive the stress test without falling below a baseline Sharpe threshold.

---

## 6. Gamification & User Progression

To encourage rigorous scientific inquiry among quant researchers, the `GamificationEngine` natively tracks user progress:
- **Experience Points (XP):** Awarded for constructing valid DAGs and deploying models.
- **Badges:** Granted for overcoming specific causal challenges:
  - *Confounder Hunter:* Identifying complex backdoor paths.
  - *Sensitivity Analyst:* Passing all DoWhy refutation tests.
  - *Causal Trader:* Achieving an Out-Of-Sample Sharpe Ratio > 1.0.

---

## 7. Deployment & CI/CD
The platform is fully containerized and cloud-ready.
- **Local:** Execute `docker-compose up --build` to spin up the FastAPI service and PostgreSQL database.
- **AWS Production:** The `.github/workflows/aws-deploy.yml` pipeline triggers on merges to the `main` branch. It executes the Pytest suite, builds a new Docker image, pushes it to Amazon ECR, and deploys it to an Amazon ECS cluster with zero downtime.

---
*End of Documentation*
