"""Aggregate one full-data GA configuration across seeds 42--61."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd


VARIANT_CONFIGS = {
    "ga_distance_only": {"lambda_capacity": 0.0, "lambda_time": 0.0},
    "ga_capacity_time_lc25_lt75": {
        "lambda_capacity": 25.0,
        "lambda_time": 75.0,
    },
    "ga_capacity_time_lc50_lt50": {
        "lambda_capacity": 50.0,
        "lambda_time": 50.0,
    },
    "ga_capacity_time_lc50_lt100": {
        "lambda_capacity": 50.0,
        "lambda_time": 100.0,
    },
}
VARIANT = os.getenv("GA_ANALYSIS_VARIANT", "ga_capacity_time_lc25_lt75")
if VARIANT not in VARIANT_CONFIGS:
    raise ValueError(f"Unsupported GA_ANALYSIS_VARIANT: {VARIANT}")
INPUT_DIR = Path("data/processed/ga_multiseed_full") / VARIANT
raw_seeds = os.getenv("GA_ANALYSIS_SEEDS")
EXPECTED_SEEDS = (
    list(range(42, 62))
    if not raw_seeds
    else [int(value.strip()) for value in raw_seeds.split(",")]
)
analysis_suffix = "" if not raw_seeds else f"_{len(EXPECTED_SEEDS)}seeds"
OUTPUT_DIR = (
    Path("data/processed/ga_multiseed_full")
    / f"{VARIANT}_analysis{analysis_suffix}"
)
EXPECTED_ROUTES = 919_366
IMPROVEMENT_TOLERANCE_KM = 1e-9
T_CRITICAL_95 = {
    4: 2.7764451051977987,
    9: 2.2621571628540993,
    19: 2.093024054408263,
}

SEED_METRICS = [
    "avg_improvement_pct",
    "improved_route_pct",
    "operationally_feasible_pct",
    "avg_capacity_penalty",
    "avg_time_penalty",
    "avg_predicted_distance_km",
    "avg_best_fitness",
    "avg_runtime_sec",
    "wall_runtime_sec",
]

ROUTE_COLUMNS = [
    "row_id",
    "improvement_km",
    "improvement_pct",
    "predicted_distance_km",
    "capacity_penalty",
    "time_penalty",
    "structurally_feasible",
    "operationally_feasible",
    "success",
]


def completed_runs() -> list[tuple[int, Path, Path]]:
    runs = []
    for seed in EXPECTED_SEEDS:
        run_dir = INPUT_DIR / f"seed_{seed:03d}"
        marker_path = run_dir / "complete.json"
        if not marker_path.exists():
            raise FileNotFoundError(f"Missing completion marker for seed {seed}")
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
        if marker.get("seed") != seed or marker.get("num_result_rows") != EXPECTED_ROUTES:
            raise ValueError(f"Invalid completion marker for seed {seed}: {marker}")
        result_paths = list(run_dir.glob("*_results.csv"))
        summary_paths = list(run_dir.glob("*_summary.csv"))
        if len(result_paths) != 1 or len(summary_paths) != 1:
            raise ValueError(f"Expected one result and summary for seed {seed}")
        runs.append((seed, result_paths[0], summary_paths[0]))
    return runs


def aggregate_seed_summaries(runs: list[tuple[int, Path, Path]]) -> pd.DataFrame:
    summaries = pd.concat(
        [pd.read_csv(summary_path) for _, _, summary_path in runs],
        ignore_index=True,
    ).sort_values("experiment_seed")
    if summaries["experiment_seed"].astype(int).tolist() != EXPECTED_SEEDS:
        raise ValueError("Seed summaries do not match the preregistered seed order")
    if not (summaries["num_total_routes"] == EXPECTED_ROUTES).all():
        raise ValueError("At least one seed summary has an unexpected route count")
    if not (summaries["num_failed_routes"] == 0).all():
        raise ValueError("At least one seed contains failed routes")
    summaries.to_csv(OUTPUT_DIR / "seed_summaries.csv", index=False)

    rows = []
    degrees_of_freedom = len(summaries) - 1
    if degrees_of_freedom not in T_CRITICAL_95:
        raise ValueError(
            f"No registered 95% t critical value for df={degrees_of_freedom}"
        )
    t_critical = T_CRITICAL_95[degrees_of_freedom]
    for metric in SEED_METRICS:
        values = summaries[metric].astype(float)
        mean = float(values.mean())
        std = float(values.std(ddof=1))
        margin = t_critical * std / math.sqrt(len(values))
        rows.append(
            {
                "metric": metric,
                "num_seeds": len(values),
                "mean": mean,
                "std": std,
                "median": float(values.median()),
                "min": float(values.min()),
                "max": float(values.max()),
                "ci95_low": mean - margin,
                "ci95_high": mean + margin,
            }
        )
    aggregate = pd.DataFrame(rows)
    aggregate.to_csv(OUTPUT_DIR / "seed_metrics_with_ci.csv", index=False)
    return summaries


def aggregate_route_results(runs: list[tuple[int, Path, Path]]) -> dict:
    row_ids = None
    n = len(runs)
    improvement_sum = improvement_sumsq = None
    improvement_min = improvement_max = None
    improvement_valid_count = None
    predicted_sum = predicted_sumsq = None
    capacity_sum = time_sum = None
    structurally_feasible_count = operationally_feasible_count = None
    capacity_violation_count = time_violation_count = None
    improved_count = worse_count = None
    seed_outcome_rows = []

    for position, (seed, result_path, _) in enumerate(runs, start=1):
        print(f"Reading seed {seed} ({position}/{n})...")
        frame = pd.read_csv(result_path, usecols=ROUTE_COLUMNS)
        if len(frame) != EXPECTED_ROUTES:
            raise ValueError(f"Seed {seed} has {len(frame)} rows")
        current_row_ids = frame["row_id"].to_numpy(dtype=np.int64)
        if row_ids is None:
            row_ids = current_row_ids.copy()
            shape = len(frame)
            improvement_sum = np.zeros(shape, dtype=np.float64)
            improvement_sumsq = np.zeros(shape, dtype=np.float64)
            improvement_min = np.full(shape, np.inf, dtype=np.float64)
            improvement_max = np.full(shape, -np.inf, dtype=np.float64)
            improvement_valid_count = np.zeros(shape, dtype=np.uint8)
            predicted_sum = np.zeros(shape, dtype=np.float64)
            predicted_sumsq = np.zeros(shape, dtype=np.float64)
            capacity_sum = np.zeros(shape, dtype=np.float64)
            time_sum = np.zeros(shape, dtype=np.float64)
            structurally_feasible_count = np.zeros(shape, dtype=np.uint8)
            operationally_feasible_count = np.zeros(shape, dtype=np.uint8)
            capacity_violation_count = np.zeros(shape, dtype=np.uint8)
            time_violation_count = np.zeros(shape, dtype=np.uint8)
            improved_count = np.zeros(shape, dtype=np.uint8)
            worse_count = np.zeros(shape, dtype=np.uint8)
        elif not np.array_equal(row_ids, current_row_ids):
            raise ValueError(f"row_id order mismatch for seed {seed}")

        if not frame["success"].astype(bool).all():
            raise ValueError(f"Seed {seed} contains failed route rows")
        improvement = frame["improvement_pct"].to_numpy(dtype=np.float64)
        improvement_km = frame["improvement_km"].to_numpy(dtype=np.float64)
        predicted = frame["predicted_distance_km"].to_numpy(dtype=np.float64)
        capacity = frame["capacity_penalty"].to_numpy(dtype=np.float64)
        time_penalty = frame["time_penalty"].to_numpy(dtype=np.float64)
        if not all(
            np.isfinite(values).all()
            for values in [predicted, capacity, time_penalty]
        ):
            raise ValueError(f"Seed {seed} contains non-finite route metrics")

        improvement_valid = np.isfinite(improvement)
        finite_improvement = np.where(improvement_valid, improvement, 0.0)
        improvement_valid_count += improvement_valid.astype(np.uint8)
        improvement_sum += finite_improvement
        improvement_sumsq += finite_improvement * finite_improvement
        np.minimum(
            improvement_min,
            np.where(improvement_valid, improvement, np.inf),
            out=improvement_min,
        )
        np.maximum(
            improvement_max,
            np.where(improvement_valid, improvement, -np.inf),
            out=improvement_max,
        )
        predicted_sum += predicted
        predicted_sumsq += predicted * predicted
        capacity_sum += capacity
        time_sum += time_penalty
        structurally_feasible_count += frame["structurally_feasible"].to_numpy(
            dtype=np.uint8
        )
        operationally_feasible_count += frame["operationally_feasible"].to_numpy(
            dtype=np.uint8
        )
        capacity_violation_count += (capacity > 1e-12).astype(np.uint8)
        time_violation_count += (time_penalty > 1e-12).astype(np.uint8)
        improved_mask = improvement_valid & (
            improvement_km > IMPROVEMENT_TOLERANCE_KM
        )
        worse_mask = improvement_valid & (
            improvement_km < -IMPROVEMENT_TOLERANCE_KM
        )
        unchanged_mask = improvement_valid & ~(improved_mask | worse_mask)
        improved_count += improved_mask.astype(np.uint8)
        worse_count += worse_mask.astype(np.uint8)
        valid_count = int(improvement_valid.sum())
        seed_outcome_rows.append(
            {
                "experiment_seed": seed,
                "num_valid_improvement_routes": valid_count,
                "num_improved_routes": int(improved_mask.sum()),
                "num_unchanged_routes": int(unchanged_mask.sum()),
                "num_worse_routes": int(worse_mask.sum()),
                "improved_route_pct": float(
                    improved_mask.sum() / valid_count * 100.0
                ),
                "unchanged_route_pct": float(
                    unchanged_mask.sum() / valid_count * 100.0
                ),
                "worse_route_pct": float(worse_mask.sum() / valid_count * 100.0),
            }
        )

    improvement_mean = np.full(len(row_ids), np.nan, dtype=np.float64)
    np.divide(
        improvement_sum,
        improvement_valid_count,
        out=improvement_mean,
        where=improvement_valid_count > 0,
    )
    improvement_variance = np.full(len(row_ids), np.nan, dtype=np.float64)
    variance_numerator = np.zeros(len(row_ids), dtype=np.float64)
    valid_for_mean = improvement_valid_count > 0
    variance_numerator[valid_for_mean] = (
        improvement_sumsq[valid_for_mean]
        - improvement_sum[valid_for_mean] ** 2
        / improvement_valid_count[valid_for_mean]
    )
    valid_for_variance = improvement_valid_count > 1
    improvement_variance[valid_for_variance] = np.maximum(
        variance_numerator[valid_for_variance]
        / (improvement_valid_count[valid_for_variance] - 1),
        0.0,
    )
    improvement_min[~valid_for_mean] = np.nan
    improvement_max[~valid_for_mean] = np.nan
    predicted_mean = predicted_sum / n
    predicted_variance = np.maximum(
        (predicted_sumsq - predicted_sum * predicted_sum / n) / (n - 1),
        0.0,
    )
    route_summary = pd.DataFrame(
        {
            "row_id": row_ids,
            "mean_improvement_pct": improvement_mean,
            "std_improvement_pct": np.sqrt(improvement_variance),
            "improvement_pct_valid_seed_count": improvement_valid_count,
            "min_improvement_pct": improvement_min,
            "max_improvement_pct": improvement_max,
            "mean_predicted_distance_km": predicted_mean,
            "std_predicted_distance_km": np.sqrt(predicted_variance),
            "mean_capacity_penalty": capacity_sum / n,
            "mean_time_penalty": time_sum / n,
            "structurally_feasible_seed_count": structurally_feasible_count,
            "operationally_feasible_seed_count": operationally_feasible_count,
            "capacity_violation_seed_count": capacity_violation_count,
            "time_violation_seed_count": time_violation_count,
            "improved_seed_count": improved_count,
            "worse_seed_count": worse_count,
        }
    )
    route_summary.to_csv(OUTPUT_DIR / "route_stability_summary.csv", index=False)
    pd.DataFrame(seed_outcome_rows).to_csv(
        OUTPUT_DIR / "seed_outcome_rates_with_tolerance.csv",
        index=False,
    )

    summary = {
        "num_routes": int(len(route_summary)),
        "num_seeds": n,
        "num_route_seed_observations": int(len(route_summary) * n),
        "num_valid_improvement_observations": int(improvement_valid_count.sum()),
        "num_missing_improvement_observations": int(
            len(route_summary) * n - improvement_valid_count.sum()
        ),
        "num_improved_observations": int(improved_count.sum()),
        "num_unchanged_observations": int(
            improvement_valid_count.sum() - improved_count.sum() - worse_count.sum()
        ),
        "num_worse_observations": int(worse_count.sum()),
        "improvement_pct_available_all_seeds": int(
            (improvement_valid_count == n).sum()
        ),
        "improvement_pct_unavailable_all_seeds": int(
            (improvement_valid_count == 0).sum()
        ),
        "structurally_feasible_all_seeds": int(
            (structurally_feasible_count == n).sum()
        ),
        "operationally_feasible_all_seeds": int(
            (operationally_feasible_count == n).sum()
        ),
        "operationally_feasible_at_least_one_seed": int(
            (operationally_feasible_count > 0).sum()
        ),
        "operationally_feasible_no_seed": int(
            (operationally_feasible_count == 0).sum()
        ),
        "improved_all_seeds": int((improved_count == n).sum()),
        "improved_at_least_one_seed": int((improved_count > 0).sum()),
        "worse_at_least_one_seed": int((worse_count > 0).sum()),
        "worse_all_seeds": int((worse_count == n).sum()),
        "median_route_std_improvement_pct": float(
            np.nanmedian(np.sqrt(improvement_variance))
        ),
        "p95_route_std_improvement_pct": float(
            np.nanquantile(np.sqrt(improvement_variance), 0.95)
        ),
        "mean_of_route_mean_improvement_pct": float(np.nanmean(improvement_mean)),
        f"mean_best_of_{n}_improvement_pct": float(np.nanmean(improvement_max)),
        f"mean_worst_of_{n}_improvement_pct": float(np.nanmean(improvement_min)),
    }
    summary["structurally_feasible_all_seeds_pct"] = (
        summary["structurally_feasible_all_seeds"] / len(route_summary) * 100.0
    )
    valid_observations = summary["num_valid_improvement_observations"]
    for key in [
        "num_improved_observations",
        "num_unchanged_observations",
        "num_worse_observations",
    ]:
        summary[f"{key}_pct"] = summary[key] / valid_observations * 100.0
    for key in [
        "improvement_pct_available_all_seeds",
        "improvement_pct_unavailable_all_seeds",
        "operationally_feasible_all_seeds",
        "operationally_feasible_at_least_one_seed",
        "operationally_feasible_no_seed",
        "improved_all_seeds",
        "improved_at_least_one_seed",
        "worse_at_least_one_seed",
        "worse_all_seeds",
    ]:
        summary[f"{key}_pct"] = summary[key] / len(route_summary) * 100.0
    pd.DataFrame(
        [{"metric": key, "value": value} for key, value in summary.items()]
    ).to_csv(OUTPUT_DIR / "route_stability_overview.csv", index=False)
    return summary


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    runs = completed_runs()
    seed_summaries = aggregate_seed_summaries(runs)
    route_summary = aggregate_route_results(runs)
    payload = {
        "variant": VARIANT,
        **VARIANT_CONFIGS[VARIANT],
        "population_size": 50,
        "generations": 50,
        "seeds": EXPECTED_SEEDS,
        "num_seed_summaries": len(seed_summaries),
        "route_stability": route_summary,
    }
    (OUTPUT_DIR / "analysis_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
