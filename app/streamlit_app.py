from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

try:
    from src.db import get_engine
except ModuleNotFoundError:
    repo_root = Path(__file__).resolve().parents[1]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from src.db import get_engine


@st.cache_data
def query_df(sql: str) -> pd.DataFrame:
    return pd.read_sql(sql, get_engine())


st.set_page_config(page_title="Growth Analytics + Experimentation", layout="wide")
st.title("Growth Analytics + Experimentation Framework")
st.caption("Warehouse: Postgres")

# AARRR
st.header("AARRR Trends")
aarrr = query_df("SELECT * FROM mart_aarrr_daily ORDER BY metric_date")
if aarrr.empty:
    st.warning("No AARRR data available.")
else:
    aarrr["metric_date"] = pd.to_datetime(aarrr["metric_date"])
    st.line_chart(
        aarrr.set_index("metric_date")[["acquired_users", "activated_users", "d1_retained_users", "d7_retained_users", "d30_retained_users"]]
    )

    rev_ref = aarrr[["metric_date", "revenue_usd", "referral_users"]].set_index("metric_date")
    st.area_chart(rev_ref)

# Funnel
st.header("Funnel Conversion")
funnel = query_df("SELECT * FROM mart_funnel_daily ORDER BY metric_date")
if funnel.empty:
    st.warning("No funnel data available.")
else:
    latest = funnel.iloc[-1]
    kpi_cols = st.columns(4)
    kpi_cols[0].metric("Visit -> Signup", f"{latest['visit_to_signup']:.2%}")
    kpi_cols[1].metric("Signup -> Activate", f"{latest['signup_to_activate']:.2%}")
    kpi_cols[2].metric("Activate -> Purchase", f"{latest['activate_to_purchase']:.2%}")
    kpi_cols[3].metric("Visit -> Purchase", f"{latest['visit_to_purchase']:.2%}")

    st.line_chart(
        funnel.set_index("metric_date")[["visit_to_signup", "signup_to_activate", "activate_to_purchase", "visit_to_purchase"]]
    )

# Cohorts
st.header("Cohort Retention Heatmap")
cohorts = query_df("SELECT * FROM mart_cohort_retention ORDER BY cohort_week, week_number")
if cohorts.empty:
    st.warning("No cohort data available.")
else:
    heat = cohorts.pivot(index="cohort_week", columns="week_number", values="retention_rate").fillna(0.0)
    fig, ax = plt.subplots(figsize=(10, 5))
    im = ax.imshow(heat.values, aspect="auto", cmap="Blues", origin="lower")
    ax.set_xlabel("Weeks Since Signup")
    ax.set_ylabel("Cohort Week")
    ax.set_xticks(range(len(heat.columns)))
    ax.set_xticklabels([str(c) for c in heat.columns], rotation=0)
    y_step = max(1, len(heat.index) // 10)
    y_ticks = list(range(0, len(heat.index), y_step))
    ax.set_yticks(y_ticks)
    ax.set_yticklabels([str(heat.index[i]) for i in y_ticks])
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    st.pyplot(fig)

# Experiments
st.header("Experiment Board")
experiments = query_df("SELECT * FROM mart_experiment_results ORDER BY experiment_key, variant")
if experiments.empty:
    st.warning("No experiment data available.")
else:
    st.dataframe(experiments, use_container_width=True)

    if Path("reports/experiment_readouts").exists():
        st.subheader("Readouts")
        for md_file in sorted(Path("reports/experiment_readouts").glob("*.md")):
            with st.expander(md_file.name):
                st.markdown(md_file.read_text())
