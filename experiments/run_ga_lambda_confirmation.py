"""Confirm four stage-1 lambda candidates with p50/g50 and five seeds."""

from __future__ import annotations

import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from experiments.run_ga_full import run_variant
from experiments.run_ga_lambda_local_tuning import add_decision_metrics
from src.core.baseline_runner import build_summary
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes


OUTPUT_DIR = Path("data/processed/ga_lambda_confirmation_10pct")
SAMPLE_ROW_IDS_PATH = Path(
    "data/processed/ga_lambda_local_tuning_10pct/tuning_sample_row_ids.csv"
)
LAMBDA_PAIRS = [(25.0, 50.0), (50.0, 50.0), (25.0, 75.0), (75.0, 75.0)]
SEEDS = [42, 43, 44, 45, 46]
BASE_GA_CONFIG = {
    "population_size": 50,
    "generations": 50,
    "crossover_rate": 0.9,
    "mutation_rate": 0.1,
    "elitism_size": 2,
    "tournament_size": 3,
}


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(path)


def run_paths(lambda_capacity: float, lambda_time: float, seed: int) -> tuple[Path, Path]:
    run_dir = (
        OUTPUT_DIR
        / f"lc{int(lambda_capacity)}_lt{int(lambda_time)}"
        / f"seed_{seed:03d}"
    )
    return run_dir / "summary.csv", run_dir / "complete.json"


def aggregate_completed_runs() -> None:
    paths = sorted(OUTPUT_DIR.glob("lc*_lt*/seed_*/summary.csv"))
    if not paths:
        return
    runs = pd.concat([pd.read_csv(path) for path in paths], ignore_index=True)
    runs.to_csv(OUTPUT_DIR / "run_summaries.csv", index=False)
    metrics = [
        "avg_improvement_pct",
        "improved_route_pct",
        "operationally_feasible_pct",
        "avg_capacity_penalty",
        "avg_time_penalty",
        "worse_route_pct",
        "capacity_violation_pct",
        "time_violation_pct",
        "both_violation_pct",
        "wall_runtime_sec",
    ]
    summary = (
        runs.groupby(["lambda_capacity", "lambda_time"])[metrics]
        .agg(["mean", "std", "min", "max"])
        .reset_index()
    )
    summary.columns = [
        "_".join(str(part) for part in column if str(part))
        if isinstance(column, tuple)
        else column
        for column in summary.columns
    ]
    summary.to_csv(OUTPUT_DIR / "pair_summary.csv", index=False)


def main() -> None:
    started = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not SAMPLE_ROW_IDS_PATH.exists():
        raise FileNotFoundError(
            "Stage-1 sample row IDs are required before confirmation: "
            f"{SAMPLE_ROW_IDS_PATH}"
        )

    pending = [
        (capacity, time_, seed)
        for capacity, time_ in LAMBDA_PAIRS
        for seed in SEEDS
        if not run_paths(capacity, time_, seed)[1].exists()
    ]
    write_json(
        OUTPUT_DIR / "run_manifest.json",
        {
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "selection_rationale": {
                "25_50": "distance-favouring non-zero-penalty candidate",
                "50_50": "original reference configuration",
                "25_75": "higher-feasibility trade-off candidate",
                "75_75": "highest stage-1 combined operational feasibility",
            },
            "sample_row_ids_path": str(SAMPLE_ROW_IDS_PATH),
            "lambda_pairs": LAMBDA_PAIRS,
            "seeds": SEEDS,
            "base_ga_config": BASE_GA_CONFIG,
            "python": sys.version,
            "platform": platform.platform(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "logical_cpu_count": os.cpu_count(),
            "max_workers": int(os.getenv("GA_MAX_WORKERS", "4")),
        },
    )
    print(f"Confirmation pairs: {LAMBDA_PAIRS}")
    print(f"Seeds: {SEEDS}")
    print(f"Pending runs: {len(pending)} / {len(LAMBDA_PAIRS) * len(SEEDS)}")
    if not pending:
        aggregate_completed_runs()
        print("All confirmation runs already completed.")
        return

    locations = load_locations("data/raw/df_location_encoded.csv")
    routes = load_routes("data/raw/df_raw_encoded.csv")
    valid_routes = filter_valid_routes(routes)
    row_ids = pd.read_csv(SAMPLE_ROW_IDS_PATH)["row_id"].tolist()
    sample = valid_routes.loc[row_ids].sort_index()
    location_dict = build_location_dict(locations)
    region_lookup = build_region_lookup(locations)
    print(f"Fixed confirmation sample: {len(sample)} routes")
    print("Estimating operational lookups once...")
    operational_lookups = estimate_operational_lookups(routes, location_dict)

    for number, (lambda_capacity, lambda_time, seed) in enumerate(pending, start=1):
        run_started = time.time()
        summary_path, marker_path = run_paths(lambda_capacity, lambda_time, seed)
        method = (
            f"ga_confirm_lc{int(lambda_capacity)}_lt{int(lambda_time)}"
            f"_p50_g50_seed{seed}"
        )
        config = {
            **BASE_GA_CONFIG,
            **operational_lookups,
            "lambda_capacity": lambda_capacity,
            "lambda_time": lambda_time,
            "random_seed": seed,
        }
        print(
            f"[{number}/{len(pending)}] lc={lambda_capacity:g}, "
            f"lt={lambda_time:g}, seed={seed}"
        )
        results = run_variant(sample, location_dict, region_lookup, config, method)
        summary = build_summary(results)
        summary.insert(0, "method", method)
        summary.insert(1, "sample_scope", "fixed 10% confirmation sample")
        summary.insert(2, "lambda_capacity", lambda_capacity)
        summary.insert(3, "lambda_time", lambda_time)
        summary.insert(4, "experiment_seed", seed)
        summary.insert(5, "population_size", BASE_GA_CONFIG["population_size"])
        summary.insert(6, "generations", BASE_GA_CONFIG["generations"])
        add_decision_metrics(summary, results)
        summary["wall_runtime_sec"] = time.time() - run_started
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary.to_csv(summary_path, index=False)
        write_json(
            marker_path,
            {
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                "lambda_capacity": lambda_capacity,
                "lambda_time": lambda_time,
                "seed": seed,
                "num_result_rows": len(results),
                "summary_path": str(summary_path),
                "wall_runtime_sec": time.time() - run_started,
            },
        )
        aggregate_completed_runs()
        print(f"Completed in {time.time() - run_started:.2f}s")

    print(f"All confirmation runs completed in {time.time() - started:.2f}s")


if __name__ == "__main__":
    main()
