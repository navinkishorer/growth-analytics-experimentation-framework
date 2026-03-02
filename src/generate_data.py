from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class Config:
    n_users: int = 5000
    days: int = 180
    seed: int = 42


def build_users(cfg: Config) -> pd.DataFrame:
    rng = np.random.default_rng(cfg.seed)
    start_date = pd.Timestamp("2025-09-01")
    signup_offsets = rng.integers(0, cfg.days, size=cfg.n_users)
    signup_ts = start_date + pd.to_timedelta(signup_offsets, unit="D") + pd.to_timedelta(
        rng.integers(0, 24 * 60, size=cfg.n_users), unit="m"
    )

    channels = rng.choice(
        ["seo", "paid_social", "email", "referral", "direct"],
        size=cfg.n_users,
        p=[0.30, 0.25, 0.15, 0.20, 0.10],
    )
    countries = rng.choice(["US", "CA", "GB", "IN", "DE"], size=cfg.n_users, p=[0.45, 0.10, 0.10, 0.25, 0.10])

    return pd.DataFrame(
        {
            "user_id": np.arange(1, cfg.n_users + 1),
            "signup_ts": signup_ts,
            "acquisition_channel": channels,
            "country": countries,
        }
    )


def build_events(users: pd.DataFrame, cfg: Config) -> pd.DataFrame:
    rng = np.random.default_rng(cfg.seed + 1)
    rows: list[dict] = []
    event_id = 1

    for row in users.itertuples(index=False):
        uid = int(row.user_id)
        signup_ts = pd.Timestamp(row.signup_ts)

        # Top-of-funnel + acquisition events
        landing_ts = signup_ts - pd.to_timedelta(rng.integers(5, 120), unit="m")
        rows.append({"event_id": event_id, "user_id": uid, "event_name": "landing_view", "event_ts": landing_ts, "revenue_usd": 0.0, "session_id": f"s_{uid}_0"})
        event_id += 1
        rows.append({"event_id": event_id, "user_id": uid, "event_name": "signup", "event_ts": signup_ts, "revenue_usd": 0.0, "session_id": f"s_{uid}_1"})
        event_id += 1

        activated = rng.random() < 0.62
        if activated:
            activate_ts = signup_ts + pd.to_timedelta(rng.integers(0, 4 * 24 * 60), unit="m")
            rows.append({"event_id": event_id, "user_id": uid, "event_name": "activate", "event_ts": activate_ts, "revenue_usd": 0.0, "session_id": f"s_{uid}_2"})
            event_id += 1

        retained_day_targets = [1, 2, 3, 7, 14, 21, 30, 45, 60]
        for day in retained_day_targets:
            base_prob = max(0.08, 0.55 - 0.007 * day)
            prob = base_prob + (0.12 if activated else -0.06)
            if rng.random() < max(0.02, min(0.9, prob)):
                app_open_ts = signup_ts + pd.to_timedelta(day, unit="D") + pd.to_timedelta(rng.integers(0, 24 * 60), unit="m")
                rows.append({"event_id": event_id, "user_id": uid, "event_name": "app_open", "event_ts": app_open_ts, "revenue_usd": 0.0, "session_id": f"s_{uid}_{day}"})
                event_id += 1

        purchase_prob = 0.11 + (0.14 if activated else 0.0)
        if rng.random() < purchase_prob:
            n_purchases = int(rng.integers(1, 4))
            for _ in range(n_purchases):
                purchase_ts = signup_ts + pd.to_timedelta(rng.integers(1, 60), unit="D") + pd.to_timedelta(rng.integers(0, 24 * 60), unit="m")
                revenue = float(np.round(max(3.0, rng.lognormal(mean=2.6, sigma=0.5)), 2))
                rows.append({"event_id": event_id, "user_id": uid, "event_name": "purchase", "event_ts": purchase_ts, "revenue_usd": revenue, "session_id": f"s_{uid}_p"})
                event_id += 1

        if rng.random() < 0.09:
            referral_ts = signup_ts + pd.to_timedelta(rng.integers(1, 30), unit="D")
            rows.append({"event_id": event_id, "user_id": uid, "event_name": "referral", "event_ts": referral_ts, "revenue_usd": 0.0, "session_id": f"s_{uid}_r"})
            event_id += 1

    events = pd.DataFrame(rows)
    events["event_ts"] = pd.to_datetime(events["event_ts"])
    events = events.sort_values(["event_ts", "user_id", "event_id"]).reset_index(drop=True)
    events["event_id"] = np.arange(1, len(events) + 1)
    return events


def build_experiments(users: pd.DataFrame, events: pd.DataFrame, cfg: Config) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(cfg.seed + 2)
    max_signup = pd.to_datetime(users["signup_ts"]).max()
    exp_start = (max_signup - pd.Timedelta(days=45)).normalize()
    exp_end = (max_signup - pd.Timedelta(days=5)).normalize()

    experiment_catalog = pd.DataFrame(
        [
            {
                "experiment_key": "checkout_copy_test",
                "start_date": exp_start.date(),
                "end_date": exp_end.date(),
                "primary_metric": "purchase",
                "guardrail_metric": "support_ticket",
            }
        ]
    )

    eligible = users[pd.to_datetime(users["signup_ts"]).dt.date <= exp_end.date()].copy()
    eligible = eligible.sample(frac=0.65, random_state=cfg.seed)
    variants = rng.choice(["control", "treatment"], size=len(eligible), p=[0.5, 0.5])

    exposure_ts = pd.to_datetime(eligible["signup_ts"]) + pd.to_timedelta(rng.integers(1, 14, size=len(eligible)), unit="D")
    exposures = pd.DataFrame(
        {
            "exposure_id": np.arange(1, len(eligible) + 1),
            "user_id": eligible["user_id"].to_numpy(),
            "experiment_key": "checkout_copy_test",
            "variant": variants,
            "exposure_ts": exposure_ts,
        }
    )

    # Inject experiment effect events within 14 days post-exposure.
    injected_rows: list[dict] = []
    next_event_id = int(events["event_id"].max()) + 1
    for row in exposures.itertuples(index=False):
        purchase_prob = 0.16 if row.variant == "control" else 0.19
        support_prob = 0.03 if row.variant == "control" else 0.04

        if rng.random() < purchase_prob:
            purchase_ts = pd.Timestamp(row.exposure_ts) + pd.to_timedelta(rng.integers(1, 14), unit="D")
            injected_rows.append(
                {
                    "event_id": next_event_id,
                    "user_id": int(row.user_id),
                    "event_name": "purchase",
                    "event_ts": purchase_ts,
                    "revenue_usd": float(np.round(max(3.0, rng.lognormal(mean=2.5, sigma=0.4)), 2)),
                    "session_id": f"exp_{row.user_id}_p",
                }
            )
            next_event_id += 1

        if rng.random() < support_prob:
            support_ts = pd.Timestamp(row.exposure_ts) + pd.to_timedelta(rng.integers(0, 14), unit="D")
            injected_rows.append(
                {
                    "event_id": next_event_id,
                    "user_id": int(row.user_id),
                    "event_name": "support_ticket",
                    "event_ts": support_ts,
                    "revenue_usd": 0.0,
                    "session_id": f"exp_{row.user_id}_g",
                }
            )
            next_event_id += 1

    if injected_rows:
        injected = pd.DataFrame(injected_rows)
        events = pd.concat([events, injected], ignore_index=True)
        events = events.sort_values(["event_ts", "user_id", "event_id"]).reset_index(drop=True)
        events["event_id"] = np.arange(1, len(events) + 1)

    return experiment_catalog, exposures, events


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic growth + experimentation CSV data.")
    parser.add_argument("--output-dir", default="data/raw", help="Directory for raw CSV files")
    parser.add_argument("--n-users", type=int, default=5000)
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    cfg = Config(n_users=args.n_users, days=args.days, seed=args.seed)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    users = build_users(cfg)
    events = build_events(users, cfg)
    experiments, exposures, events = build_experiments(users, events, cfg)

    users.to_csv(out_dir / "users.csv", index=False)
    events.to_csv(out_dir / "events.csv", index=False)
    exposures.to_csv(out_dir / "exposures.csv", index=False)
    experiments.to_csv(out_dir / "experiments.csv", index=False)

    print(f"Wrote {len(users)} users, {len(events)} events, {len(exposures)} exposures to {out_dir}")


if __name__ == "__main__":
    main()
