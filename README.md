# 🚀 Growth Analytics & Experimentation Framework

[![Postgres](https://img.shields.io/badge/Database-PostgreSQL-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Python](https://img.shields.io/badge/Analytics-Python%203.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License:
MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A simulated **product analytics and experimentation environment**
designed to demonstrate how modern growth and product analytics teams
analyze **acquisition, activation, retention, and experiment
performance**.

This framework models a realistic analytics workflow:

Synthetic event generation → warehouse modeling → growth metric
computation → statistical experiment evaluation → stakeholder reporting.

------------------------------------------------------------------------

# 🧭 Project Overview

Growth teams rely on structured analytics systems to answer critical
product questions:

-   Where do users drop off in the onboarding funnel?
-   Which acquisition channels produce the most retained users?
-   Did a new experiment increase conversion rates?
-   How does retention evolve across signup cohorts?

This project simulates that workflow using a **local analytics stack
built with Postgres, Python, and Streamlit.**

------------------------------------------------------------------------

# 🛠 Architecture

``` mermaid
graph TD
    A[Synthetic Data Generation] -->|CSV| B[(Postgres Raw Tables)]
    B --> C{SQL Transformations}
    C -->|01 Staging| D[Clean Event Tables]
    D -->|02 Marts| E[Funnel Metrics & Cohorts]
    D -->|03 Experiments| F[Experiment Aggregations]
    E --> G[Python Analytics Layer]
    F --> G
    G --> H[Streamlit Dashboard]
    G --> I[Markdown Experiment Reports]
```

# 🔄 Pipeline Stages

1. **Synthetic Event Generation:** Simulated product events such as visits, signups, activations, and purchases are generated to mimic real user behavior.

2. **Warehouse Storage (Postgres):** Raw event logs are loaded into a PostgreSQL warehouse running locally via Docker.

3. **SQL Transformation Models:** Modular SQL scripts clean, normalize, and transform raw events into analytics-ready tables.

4. **Python Analytics Layer:** Python computes funnel metrics, cohort retention, and statistical experiment analysis.

5. **Streamlit Visualization:** A Streamlit dashboard presents growth metrics, experiment results, and product analytics insights.

------------------------------------------------------------------------

# 📊 Core Analytics Capabilities

## AARRR Growth Metrics

The framework tracks the core lifecycle metrics:

-   **Acquisition**
-   **Activation**
-   **Retention**
-   **Revenue**

Metrics are calculated across cohorts and time windows.

------------------------------------------------------------------------

## 🧪 Experimentation Framework

A structured A/B testing system evaluates product changes.

Key outputs:

-   Control vs Treatment conversion rates
-   Absolute and relative lift
-   Statistical significance (p-values)
-   Confidence intervals

Automated Markdown summaries are generated for experiment results.

------------------------------------------------------------------------

## 📉 Product Analytics Modeling

### Funnel Analysis

Visit → Signup → Activation → Purchase

The system identifies where users drop off in the funnel.

### Cohort Retention

Cohort analysis tracks engagement across multiple weeks after signup.

------------------------------------------------------------------------

# 💻 Technology Stack

| Layer | Tool |
|------|------|
| Warehouse | PostgreSQL |
| Modeling | SQL |
| Analytics | Python (Pandas, SciPy) |
| Visualization | Streamlit |
| Workflow | Makefile |
| Infrastructure | Docker |

------------------------------------------------------------------------

# 🚀 Quickstart

### 1. Setup Environment

``` bash
cp .env.example .env
```

### 2. Run Pipeline

``` bash
make setup
make demo
```

### 3. Launch Dashboard

``` bash
make test
make app
```

------------------------------------------------------------------------

# 📁 Repository Structure

```
.
├── app/                    # Streamlit dashboard
├── data/
│   └── raw/                # Synthetic datasets
├── reports/                # Experiment summaries
├── sql/
│   ├── 01_staging/         # Data cleaning
│   ├── 02_marts/           # Funnel + retention models
│   └── 03_experiments/     # Experiment aggregation
├── src/                    # Python processing logic
├── tests/                  # Unit tests
├── Makefile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

------------------------------------------------------------------------

## 🛠 Makefile Commands

| Command | Action |
|--------|--------|
| `make up-db` | Start Postgres |
| `make generate-data` | Generate synthetic events |
| `make build` | Run SQL models |
| `make analyze-experiments` | Compute experiment metrics |
| `make app` | Launch dashboard |
| `make demo` | Run full pipeline |


------------------------------------------------------------------------

# 🎯 Example Questions Answered

-   Where is the largest drop-off in the activation funnel?
-   Which signup cohort has the highest 4-week retention?
-   Did Experiment B produce a statistically significant lift?
-   Which acquisition channels produce the highest LTV users?

------------------------------------------------------------------------

# 🔮 Future Roadmap

- [ ] **Bayesian Inference:** Move beyond Frequentist p-values to calculate the *Probability of Being Best* using PyMC.
- [ ] **dbt Core Integration:** Standardize the transformation layer with lineage tracking and automated data quality tests.
- [ ] **A/B/n & Multivariate Testing:** Expand the framework to support multiple treatment arms and interaction effects.
- [ ] **Metric Anomaly Detection:** Implement time-series monitoring to automatically flag significant drops in funnel conversion.

------------------------------------------------------------------------

# 👤 Author

**Navin Kishore Ravi Kumar**\
Data Analytics \| Growth Analytics \| Experimentation Systems
