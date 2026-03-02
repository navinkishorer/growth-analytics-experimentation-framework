from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy import text

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from src.db import get_engine
from src.metrics import (
    absolute_lift,
    confidence_interval_diff,
    conversion_rate,
    guardrail_delta,
    relative_lift,
    two_sided_p_value,
    z_score,
)


def render_readout(
    experiment_key: str,
    control_users: int,
    treatment_users: int,
    control_conversions: int,
    treatment_conversions: int,
    control_guardrail: float,
    treatment_guardrail: float,
) -> str:
    cvr_c = conversion_rate(control_conversions, control_users)
    cvr_t = conversion_rate(treatment_conversions, treatment_users)

    abs_lift = absolute_lift(cvr_c, cvr_t)
    rel_lift = relative_lift(cvr_c, cvr_t)
    z = z_score(control_conversions, control_users, treatment_conversions, treatment_users)
    p_val = two_sided_p_value(z)
    ci_low, ci_high = confidence_interval_diff(
        control_conversions,
        control_users,
        treatment_conversions,
        treatment_users,
        alpha=0.05,
    )
    guardrail_rel = guardrail_delta(control_guardrail, treatment_guardrail)

    decision = "Ship" if (p_val < 0.05 and abs_lift > 0 and guardrail_rel <= 0.10) else "Do Not Ship"

    return f"""# Experiment Readout: {experiment_key}

- Generated at: {datetime.utcnow().isoformat()}Z
- Decision: **{decision}**

## Sample Sizes
- Control users: {control_users}
- Treatment users: {treatment_users}

## Primary Metric (purchase conversion)
- Control conversion rate: {cvr_c:.4%}
- Treatment conversion rate: {cvr_t:.4%}
- Absolute lift: {abs_lift:.4%}
- Relative lift: {rel_lift:.2%}
- 95% CI for absolute lift: [{ci_low:.4%}, {ci_high:.4%}]
- Z-score: {z:.4f}
- Two-sided p-value: {p_val:.6f}

## Guardrail (support ticket rate)
- Control guardrail rate: {control_guardrail:.4%}
- Treatment guardrail rate: {treatment_guardrail:.4%}
- Guardrail relative delta: {guardrail_rel:.2%}

## Interpretation
- Significance threshold is 0.05 (two-sided).
- Guardrail threshold is +10% relative deterioration.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Run experiment lift analysis and generate markdown readouts.")
    parser.add_argument("--output-dir", default="reports/experiment_readouts")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    engine = get_engine()
    experiments = pd.read_sql("SELECT DISTINCT experiment_key FROM mart_experiment_results", engine)
    if experiments.empty:
        print("No experiment results found. Run build first.")
        return

    for exp_key in experiments["experiment_key"].tolist():
        with engine.connect() as conn:
            result = pd.read_sql(
                text(
                    """
                    SELECT
                        experiment_key,
                        variant,
                        users,
                        conversions,
                        conversion_rate,
                        guardrail_rate
                    FROM mart_experiment_results
                    WHERE experiment_key = :exp_key
                    """
                ),
                conn,
                params={"exp_key": exp_key},
            )

        if set(result["variant"]) != {"control", "treatment"}:
            print(f"Skipping {exp_key}: missing control or treatment")
            continue

        control = result[result["variant"] == "control"].iloc[0]
        treatment = result[result["variant"] == "treatment"].iloc[0]

        readout = render_readout(
            experiment_key=exp_key,
            control_users=int(control["users"]),
            treatment_users=int(treatment["users"]),
            control_conversions=int(control["conversions"]),
            treatment_conversions=int(treatment["conversions"]),
            control_guardrail=float(control["guardrail_rate"]),
            treatment_guardrail=float(treatment["guardrail_rate"]),
        )

        out_file = output_dir / f"{exp_key}.md"
        out_file.write_text(readout)
        print(f"Wrote {out_file}")


if __name__ == "__main__":
    main()
