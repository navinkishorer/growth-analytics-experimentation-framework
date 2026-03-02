from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.db import get_engine


def load_csvs(raw_dir: Path) -> None:
    users = pd.read_csv(raw_dir / "users.csv", parse_dates=["signup_ts"])
    events = pd.read_csv(raw_dir / "events.csv", parse_dates=["event_ts"])
    exposures = pd.read_csv(raw_dir / "exposures.csv", parse_dates=["exposure_ts"])
    experiments = pd.read_csv(raw_dir / "experiments.csv", parse_dates=["start_date", "end_date"])

    engine = get_engine()
    with engine.begin() as conn:
        users.to_sql("raw_users", conn, if_exists="replace", index=False)
        events.to_sql("raw_events", conn, if_exists="replace", index=False)
        exposures.to_sql("raw_exposures", conn, if_exists="replace", index=False)
        experiments.to_sql("raw_experiments", conn, if_exists="replace", index=False)

    print(f"Loaded raw CSV files from {raw_dir} into Postgres tables raw_*")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load raw CSV files into Postgres raw_* tables.")
    parser.add_argument("--raw-dir", default="data/raw")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    required = ["users.csv", "events.csv", "exposures.csv", "experiments.csv"]
    missing = [name for name in required if not (raw_dir / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing raw input files: {missing}")

    load_csvs(raw_dir)


if __name__ == "__main__":
    main()
