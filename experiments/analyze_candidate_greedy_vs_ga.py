"""Paired comparison of the deterministic candidate NN and 20-seed GA result."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


BASELINE_DIR = Path("data/processed/candidate_nearest_neighbor_full")
GA_ANALYSIS_DIR = Path(
    "data/processed/ga_multiseed_full/ga_capacity_time_lc25_lt75_analysis_10seeds"
)
OUTPUT_DIR = Path("data/processed/comparisons/candidate_nn_vs_ga_lc25_lt75")
LAMBDA_CAPACITY = 25.0
LAMBDA_TIME = 75.0
NUM_SEEDS = 10


def mean_ci95(values: pd.Series) -> tuple[int, float, float, float, float]:
    valid = values.dropna().astype(float)
    count = len(valid)
    mean = float(valid.mean())
    std = float(valid.std(ddof=1))
    margin = 1.96 * std / math.sqrt(count)
    return count, mean, std, mean - margin, mean + margin


def comparison_row(
    metric,
    baseline_values,
    ga_values,
    favorable_direction,
):
    differences = ga_values - baseline_values
    count, difference, paired_std, ci_low, ci_high = mean_ci95(differences)
    return {
        "metric": metric,
        "favorable_direction": favorable_direction,
        "num_paired_routes": count,
        "baseline_mean": float(baseline_values.mean()),
        f"ga_{NUM_SEEDS}seed_mean": float(ga_values.mean()),
        "ga_minus_baseline": difference,
        "paired_difference_std": paired_std,
        "paired_difference_ci95_low": ci_low,
        "paired_difference_ci95_high": ci_high,
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    baseline = pd.read_csv(
        BASELINE_DIR / "results.csv",
        usecols=[
            "row_id",
            "predicted_distance_km",
            "best_fitness",
            "capacity_penalty",
            "time_penalty",
            "improvement_pct",
            "structurally_feasible",
            "operationally_feasible",
        ],
    ).sort_values("row_id")
    ga = pd.read_csv(
        GA_ANALYSIS_DIR / "route_stability_summary.csv"
    ).sort_values("row_id")
    if not np.array_equal(baseline["row_id"].to_numpy(), ga["row_id"].to_numpy()):
        raise ValueError("Baseline and GA row_id values do not align")

    paired = pd.DataFrame(
        {
            "row_id": baseline["row_id"].to_numpy(),
            "baseline_improvement_pct": baseline["improvement_pct"].to_numpy(),
            "ga_mean_improvement_pct": ga["mean_improvement_pct"].to_numpy(),
            "baseline_predicted_distance_km": baseline[
                "predicted_distance_km"
            ].to_numpy(),
            "ga_mean_predicted_distance_km": ga[
                "mean_predicted_distance_km"
            ].to_numpy(),
            "baseline_fitness": baseline["best_fitness"].to_numpy(),
            "baseline_capacity_penalty": baseline["capacity_penalty"].to_numpy(),
            "ga_mean_capacity_penalty": ga["mean_capacity_penalty"].to_numpy(),
            "baseline_time_penalty": baseline["time_penalty"].to_numpy(),
            "ga_mean_time_penalty": ga["mean_time_penalty"].to_numpy(),
            "baseline_operationally_feasible": baseline[
                "operationally_feasible"
            ].astype(bool).to_numpy(),
            "ga_operationally_feasible_seed_count": ga[
                "operationally_feasible_seed_count"
            ].to_numpy(),
        }
    )
    paired["ga_mean_fitness"] = (
        paired["ga_mean_predicted_distance_km"]
        + LAMBDA_CAPACITY * paired["ga_mean_capacity_penalty"]
        + LAMBDA_TIME * paired["ga_mean_time_penalty"]
    )
    paired["ga_minus_baseline_improvement_pct"] = (
        paired["ga_mean_improvement_pct"] - paired["baseline_improvement_pct"]
    )
    paired["ga_minus_baseline_distance_km"] = (
        paired["ga_mean_predicted_distance_km"]
        - paired["baseline_predicted_distance_km"]
    )
    paired["ga_minus_baseline_fitness"] = (
        paired["ga_mean_fitness"] - paired["baseline_fitness"]
    )
    paired["ga_operationally_feasible_seed_pct"] = (
        paired["ga_operationally_feasible_seed_count"] / NUM_SEEDS * 100.0
    )
    tolerance = 1e-12
    paired["fitness_winner"] = np.select(
        [
            paired["ga_minus_baseline_fitness"] < -tolerance,
            paired["ga_minus_baseline_fitness"] > tolerance,
        ],
        ["ga", "candidate_nearest_neighbor"],
        default="tie",
    )
    paired["distance_winner"] = np.select(
        [
            paired["ga_minus_baseline_distance_km"] < -tolerance,
            paired["ga_minus_baseline_distance_km"] > tolerance,
        ],
        ["ga", "candidate_nearest_neighbor"],
        default="tie",
    )

    comparison = pd.DataFrame(
        [
            comparison_row(
                "improvement_pct",
                paired["baseline_improvement_pct"],
                paired["ga_mean_improvement_pct"],
                "higher",
            ),
            comparison_row(
                "predicted_distance_km",
                paired["baseline_predicted_distance_km"],
                paired["ga_mean_predicted_distance_km"],
                "lower",
            ),
            comparison_row(
                "weighted_fitness_lc25_lt75",
                paired["baseline_fitness"],
                paired["ga_mean_fitness"],
                "lower",
            ),
            comparison_row(
                "capacity_penalty",
                paired["baseline_capacity_penalty"],
                paired["ga_mean_capacity_penalty"],
                "lower",
            ),
            comparison_row(
                "time_penalty",
                paired["baseline_time_penalty"],
                paired["ga_mean_time_penalty"],
                "lower",
            ),
        ]
    )
    baseline_operational_pct = float(
        paired["baseline_operationally_feasible"].mean() * 100.0
    )
    ga_operational_pct = float(
        paired["ga_operationally_feasible_seed_pct"].mean()
    )
    counts = {
        "num_routes": len(paired),
        "baseline_structurally_feasible_routes": int(
            baseline["structurally_feasible"].astype(bool).sum()
        ),
        "baseline_operationally_feasible_pct": baseline_operational_pct,
        "ga_mean_operationally_feasible_pct": ga_operational_pct,
        "ga_minus_baseline_operationally_feasible_pp": (
            ga_operational_pct - baseline_operational_pct
        ),
        "fitness_winner_counts": {
            str(key): int(value)
            for key, value in paired["fitness_winner"].value_counts().items()
        },
        "fitness_winner_pct": {
            str(key): float(value)
            for key, value in (
                paired["fitness_winner"].value_counts(normalize=True) * 100.0
            ).items()
        },
        "distance_winner_counts": {
            str(key): int(value)
            for key, value in paired["distance_winner"].value_counts().items()
        },
        "distance_winner_pct": {
            str(key): float(value)
            for key, value in (
                paired["distance_winner"].value_counts(normalize=True) * 100.0
            ).items()
        },
    }
    paired.to_csv(OUTPUT_DIR / "paired_route_comparison.csv", index=False)
    comparison.to_csv(OUTPUT_DIR / "method_comparison_summary.csv", index=False)
    (OUTPUT_DIR / "comparison_manifest.json").write_text(
        json.dumps(counts, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(comparison.to_string(index=False))
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
