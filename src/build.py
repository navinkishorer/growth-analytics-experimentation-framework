from __future__ import annotations

import argparse
from pathlib import Path
import sys

from sqlalchemy import text

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.db import get_engine
from src.load_raw import load_csvs


def run_sql_dir(sql_dir: Path) -> None:
    engine = get_engine()
    with engine.begin() as conn:
        for sql_file in sorted(sql_dir.glob("*.sql")):
            sql = sql_file.read_text()
            print(f"Running {sql_file}")
            conn.execute(text(sql))


def main() -> None:
    parser = argparse.ArgumentParser(description="Load raw data + build warehouse models in Postgres.")
    parser.add_argument("--sql-dir", default="sql", help="Root SQL directory")
    parser.add_argument("--raw-dir", default="data/raw", help="Raw CSV directory")
    args = parser.parse_args()

    sql_root = Path(args.sql_dir)
    raw_dir = Path(args.raw_dir)

    load_csvs(raw_dir)

    for sub in ["01_staging", "02_marts", "03_experiments"]:
        run_sql_dir(sql_root / sub)

    print("Build complete in Postgres")


if __name__ == "__main__":
    main()
