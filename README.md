# Growth Analytics + Experimentation Framework

A local product analytics and experimentation framework designed to
simulate how modern growth teams analyze acquisition, activation,
retention, and experiment performance.

The project models a realistic analytics workflow used by product and
growth analytics teams. It generates synthetic product usage data,
builds warehouse tables, computes funnel metrics, and evaluates A/B
experiment lift.

The goal is to demonstrate how analytics infrastructure supports product
decision-making.

------------------------------------------------------------------------

# Project Overview

Modern product teams rely on structured analytics pipelines to answer
questions such as:

• Where do users drop off in the activation funnel?\
• Which experiments increase conversion or retention?\
• How do cohorts behave over time?

This project recreates that workflow end-to-end.

It generates event data, builds warehouse models, computes product
metrics, and produces experiment readouts and dashboards.

The result is a local analytics environment similar to what growth and
product analytics teams operate internally.

------------------------------------------------------------------------

# Key Features

## AARRR Growth Metrics

The system computes core product metrics across the lifecycle:

• Acquisition\
• Activation\
• Retention\
• Revenue

These metrics can be monitored across cohorts and time windows.

------------------------------------------------------------------------

## Funnel Conversion Analysis

User events are transformed into staged funnel models that track
progression across product milestones.

Example:

Visit → Signup → Activation → Purchase

Conversion rates and drop-off points are calculated directly from event
logs.

------------------------------------------------------------------------

## Cohort Retention Modeling

Users are grouped into signup cohorts and tracked across time.

Retention heatmaps show how engagement changes week-over-week.

This mirrors the retention analysis commonly used by product analytics
teams.

------------------------------------------------------------------------

## Experimentation Framework

The project includes an A/B experiment analysis system.

It evaluates:

• Control vs treatment conversion\
• Absolute lift\
• Relative lift\
• Statistical significance

Experiment results are automatically summarized into readable experiment
reports.

------------------------------------------------------------------------

# Architecture

CSV Inputs\
↓\
Raw Tables (Postgres)\
↓\
Staging Models\
↓\
Analytics Marts\
├ Funnel Metrics\
├ Cohort Retention\
└ Experiment Results\
↓\
Python Analysis Layer\
↓\
Streamlit Dashboard + Experiment Reports

------------------------------------------------------------------------

# Technology Stack

**Data Warehouse**\
Postgres running locally via Docker Compose.

**Data Modeling**\
SQL transformations stored in the `sql/` directory.

**Analytics Layer**\
Python scripts for experiment analysis and metric computation.

**Dashboard**\
Streamlit application for visualizing product metrics.

**Testing**\
Unit tests validate experiment metric calculations.

------------------------------------------------------------------------

# Repository Structure

    .
    ├── app/
    │   └── streamlit_app.py
    │
    ├── data/
    │   └── raw/
    │
    ├── reports/
    │   └── experiment_readouts/
    │
    ├── sql/
    │   ├── 01_staging/
    │   ├── 02_marts/
    │   └── 03_experiments/
    │
    ├── src/
    │   ├── generate_data.py
    │   ├── load_raw.py
    │   ├── build.py
    │   └── experiments/
    │
    ├── tests/
    │
    ├── docker-compose.yml
    ├── Makefile
    └── README.md

------------------------------------------------------------------------

# Data Pipeline

## 1. Generate Synthetic Data

Synthetic product usage data is created to simulate a realistic product
environment.

Generated datasets include:

• users\
• events\
• experiment exposures\
• experiment definitions

Files are written to:

    data/raw/

------------------------------------------------------------------------

## 2. Load Raw Tables

CSV files are ingested into Postgres raw tables:

    raw_users
    raw_events
    raw_exposures
    raw_experiments

This mimics a typical warehouse ingestion layer.

------------------------------------------------------------------------

## 3. Build Warehouse Models

SQL models are executed sequentially.

    01_staging → clean event models
    02_marts → funnel and retention metrics
    03_experiments → experiment performance tables

------------------------------------------------------------------------

## 4. Analyze Experiments

Python scripts evaluate A/B test results.

Metrics computed:

• Control conversion\
• Treatment conversion\
• Absolute lift\
• Relative lift

Markdown experiment summaries are generated automatically.

Output location:

    reports/experiment_readouts/

------------------------------------------------------------------------

## 5. Dashboard Visualization

A Streamlit dashboard displays:

• AARRR metrics\
• Funnel conversion rates\
• Cohort retention heatmaps\
• Experiment results

------------------------------------------------------------------------

# Quickstart

Clone the repository and run the full demo pipeline.

``` bash
cp .env.example .env
make setup
make demo
make test
make app
```

------------------------------------------------------------------------

# Database Configuration

Defaults defined in `.env.example`

    PGHOST=localhost
    PGPORT=5432
    PGDATABASE=analytics
    PGUSER=postgres
    PGPASSWORD=postgres

------------------------------------------------------------------------

# Make Commands

Start local Postgres:

    make up-db

Generate synthetic data:

    make generate-data

Build warehouse models:

    make build

Run experiment analysis:

    make analyze-experiments

Launch dashboard:

    make app

Run the entire demo pipeline:

    make demo

Run unit tests:

    make test

Stop database container:

    make down-db

------------------------------------------------------------------------

# Example Analytics Questions Answered

• What percentage of users reach activation after signup?\
• Which cohort shows the highest retention after week 4?\
• Which experiment variant produced the highest lift?\
• Where does the largest funnel drop-off occur?

These questions reflect the daily work of product and growth analytics
teams.

------------------------------------------------------------------------

# Skills Demonstrated

• Product analytics metric design\
• Experimentation frameworks\
• Funnel and retention analysis\
• Data warehouse modeling\
• SQL transformation pipelines\
• Python analytics workflows\
• Reproducible analytics environments\
• Dashboard visualization

------------------------------------------------------------------------

# Future Improvements

• Bayesian experiment evaluation\
• Multi-variant testing support\
• dbt integration for warehouse modeling\
• event instrumentation simulation\
• automated experiment monitoring

------------------------------------------------------------------------

# Author

Navin Kishore Ravi Kumar

Data Analytics \| Growth Analytics \| Experimentation Systems
