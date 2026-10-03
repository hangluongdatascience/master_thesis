"""Two-objective local lambda screen on the fixed 10% tuning sample.

Stage 1 evaluates a 3x3 grid around (50, 50), plus three boundary/ablation
points, using seeds 42--44 and the original quick-screen GA budget (20, 10).
Only run-level summaries are retained; the fixed sample row IDs and completion
markers make every run reproducible and resumable.
"""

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
from src.core.baseline_runner import build_summary
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes


OUTPUT_DIR = Path("data/processed/ga_lambda_local_tuning_10pct")
SAMPLE_ROW_IDS_PATH = OUTPUT_DIR / "tuning_sample_row_ids.csv"
SAMPLE_FRAC = 0.10
SAMPLE_RANDOM_STATE = 42
SEEDS = [42, 43, 44]
LOCAL_VALUES = [25.0, 50.0, 75.0]
LOCAL_PAIRS = [(capacity, time_) for capacity in LOCAL_VALUES for time_ in LOCAL_VALUES]
BOUNDARY_PAIRS = [(0.0, 0.0), (0.0, 50.0), (50.0, 0.0)]
LAMBDA_PAIRS = LOCAL_PAIRS + BOUNDARY_PAIRS

BASE_GA_CONFIG = {
    "population_size": 20,
    "generations": 10,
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


def load_or_create_sample(valid_route_df: pd.DataFrame) -> pd.DataFrame:
    if SAMPLE_ROW_IDS_PATH.exists():
        row_ids = pd.read_csv(SAMPLE_ROW_IDS_PATH)["row_id"].tolist()
        missing = sorted(set(row_ids) - set(valid_route_df.index))
        if missing:
            raise ValueError(f"Stored tuning sample contains missing row IDs: {missing[:5]}")
        return valid_route_df.loc[row_ids].sort_index()

    sample_df = valid_route_df.sample(
        frac=SAMPLE_FRAC,
        random_state=SAMPLE_RANDOM_STATE,
    ).sort_index()
    SAMPLE_ROW_IDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"row_id": sample_df.index}).to_csv(SAMPLE_ROW_IDS_PATH, index=False)
    return sample_df


def add_decision_metrics(summary_df: pd.DataFrame, results_df: pd.DataFrame) -> None:
    success = results_df[results_df["success"]].copy()
    route_count = len(success)
    operational = success["operational_violations"].fillna("")
    worse_count = int((success["improvement_km"] < 0).sum())
    capacity_count = int(operational.str.contains("capacity_limit_exceeded").sum())
    time_count = int(operational.str.contains("time_limit_exceeded").sum())
    both_count = int(
        (
            operational.str.contains("capacity_limit_exceeded")
            & operational.str.contains("time_limit_exceeded")
        ).sum()
    )

    summary_df["median_improvement_pct"] = success["improvement_pct"].median()
    summary_df["std_improvement_pct"] = success["improvement_pct"].std(ddof=1)
    summary_df["num_worse_routes"] = worse_count
    summary_df["worse_route_pct"] = worse_count / route_count * 100.0
    summary_df["num_capacity_violations"] = capacity_count
    summary_df["capacity_violation_pct"] = capacity_count / route_count * 100.0
    summary_df["num_time_violations"] = time_count
    summary_df["time_violation_pct"] = time_count / route_count * 100.0
    summary_df["num_both_violations"] = both_count
    summary_df["both_violation_pct"] = both_count / route_count * 100.0
    summary_df["max_distance_abs_error_km"] = success["distance_abs_error_km"].max()
    summary_df["max_fitness_abs_error"] = success["fitness_abs_error"].max()


def aggregate_completed_runs() -> pd.DataFrame:
    paths = sorted(OUTPUT_DIR.glob("lc*_lt*/seed_*/summary.csv"))
    if not paths:
        return pd.DataFrame()
    run_summaries = pd.concat([pd.read_csv(path) for path in paths], ignore_index=True)
    run_summaries.to_csv(OUTPUT_DIR / "run_summaries.csv", index=False)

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
    pair_summary = (
        run_summaries.groupby(["lambda_capacity", "lambda_time"])[metrics]
        .agg(["mean", "std", "min", "max"])
        .reset_index()
    )
    pair_summary.columns = [
        "_".join(str(part) for part in column if str(part))
        if isinstance(column, tuple)
        else column
        for column in pair_summary.columns
    ]
    pair_summary.to_csv(OUTPUT_DIR / "pair_summary.csv", index=False)
    return run_summaries


def main() -> None:
    started = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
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
            "purpose": "local lambda screen; selection by distance/feasibility trade-off",
            "sample_frac": SAMPLE_FRAC,
            "sample_random_state": SAMPLE_RANDOM_STATE,
            "seeds": SEEDS,
            "lambda_pairs": LAMBDA_PAIRS,
            "base_ga_config": BASE_GA_CONFIG,
            "python": sys.version,
            "platform": platform.platform(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "logical_cpu_count": os.cpu_count(),
            "max_workers": int(os.getenv("GA_MAX_WORKERS", "4")),
        },
    )
    print(f"Lambda pairs: {LAMBDA_PAIRS}")
    print(f"Seeds: {SEEDS}")
    print(f"Pending runs: {len(pending)} / {len(LAMBDA_PAIRS) * len(SEEDS)}")
    if not pending:
        aggregate_completed_runs()
        print("All local tuning runs already completed.")
        return

    locations = load_locations("data/raw/df_location_encoded.csv")
    routes = load_routes("data/raw/df_raw_encoded.csv")
    valid_routes = filter_valid_routes(routes)
    sample = load_or_create_sample(valid_routes)
    location_dict = build_location_dict(locations)
    region_lookup = build_region_lookup(locations)
    print(f"Fixed tuning sample: {len(sample)} routes")
    print("Estimating operational lookups once...")
    operational_lookups = estimate_operational_lookups(routes, location_dict)

    for number, (lambda_capacity, lambda_time, seed) in enumerate(pending, start=1):
        run_started = time.time()
        summary_path, marker_path = run_paths(lambda_capacity, lambda_time, seed)
        method = (
            f"ga_local_lc{int(lambda_capacity)}_lt{int(lambda_time)}"
            f"_p20_g10_seed{seed}"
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
        summary.insert(1, "sample_scope", "fixed 10% tuning sample")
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

    print(f"All stage-1 runs completed in {time.time() - started:.2f}s")


if __name__ == "__main__":
    main()
