"""Profile persistently worse and high-variability routes for the main GA."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


MAIN_ANALYSIS_DIR = Path(
    "data/processed/ga_multiseed_full/ga_capacity_time_lc25_lt75_analysis_10seeds"
)
BASELINE_RESULTS = Path("data/processed/candidate_nearest_neighbor_full/results.csv")
OUTPUT_DIR = Path("data/processed/analysis/ga_main_failure_cases_10seeds")
NUM_SEEDS = 10


def summarize_group(frame: pd.DataFrame, group_column: str) -> pd.DataFrame:
    grouped = frame.groupby(group_column, observed=True, dropna=False)
    result = grouped.agg(
        num_routes=("row_id", "size"),
        mean_original_distance_km=("original_distance_km", "mean"),
        median_original_distance_km=("original_distance_km", "median"),
        mean_improvement_pct=("mean_improvement_pct", "mean"),
        median_improvement_pct=("mean_improvement_pct", "median"),
        mean_route_std_improvement_pct=("std_improvement_pct", "mean"),
        mean_capacity_penalty=("mean_capacity_penalty", "mean"),
        mean_time_penalty=("mean_time_penalty", "mean"),
        mean_operationally_feasible_seed_pct=(
            "operationally_feasible_seed_pct",
            "mean",
        ),
        worse_all_routes=("worse_all", "sum"),
        worse_any_routes=("worse_any", "sum"),
        high_variability_routes=("high_variability", "sum"),
    ).reset_index()
    result["route_pct"] = result["num_routes"] / len(frame) * 100.0
    result["worse_all_pct"] = (
        result["worse_all_routes"] / result["num_routes"] * 100.0
    )
    result["worse_any_pct"] = (
        result["worse_any_routes"] / result["num_routes"] * 100.0
    )
    result["high_variability_pct"] = (
        result["high_variability_routes"] / result["num_routes"] * 100.0
    )
    return result


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stability = pd.read_csv(MAIN_ANALYSIS_DIR / "route_stability_summary.csv")
    route_context = pd.read_csv(
        BASELINE_RESULTS,
        usecols=["row_id", "original_distance_km", "num_nodes", "original_route"],
    )
    frame = stability.merge(route_context, on="row_id", validate="one_to_one")
    frame["operationally_feasible_seed_pct"] = (
        frame["operationally_feasible_seed_count"] / NUM_SEEDS * 100.0
    )
    frame["worse_all"] = frame["worse_seed_count"] == NUM_SEEDS
    frame["worse_any"] = frame["worse_seed_count"] > 0
    frame["improved_all"] = frame["improved_seed_count"] == NUM_SEEDS
    variability_threshold = float(frame["std_improvement_pct"].quantile(0.95))
    frame["high_variability"] = (
        frame["std_improvement_pct"] >= variability_threshold
    )
    frame["outcome_stability"] = np.select(
        [
            frame["improved_all"],
            frame["worse_all"],
            frame["worse_any"],
        ],
        ["improved_all_10", "worse_all_10", "mixed_with_worse"],
        default="never_worse_not_improved_all",
    )

    valid_distance = frame["original_distance_km"] > 0
    frame["original_distance_decile"] = pd.NA
    frame.loc[valid_distance, "original_distance_decile"] = pd.qcut(
        frame.loc[valid_distance, "original_distance_km"],
        10,
        labels=[f"D{value}" for value in range(1, 11)],
        duplicates="drop",
    ).astype(str)
    frame["original_distance_decile"] = frame[
        "original_distance_decile"
    ].fillna("zero_distance")

    outcome_summary = summarize_group(frame, "outcome_stability")
    node_count_summary = summarize_group(frame, "num_nodes")
    distance_summary = summarize_group(frame, "original_distance_decile")
    outcome_summary.to_csv(OUTPUT_DIR / "outcome_stability_summary.csv", index=False)
    node_count_summary.to_csv(OUTPUT_DIR / "route_length_summary.csv", index=False)
    distance_summary.to_csv(OUTPUT_DIR / "original_distance_decile_summary.csv", index=False)

    detail_columns = [
        "row_id",
        "original_route",
        "num_nodes",
        "original_distance_km",
        "mean_improvement_pct",
        "std_improvement_pct",
        "min_improvement_pct",
        "max_improvement_pct",
        "mean_predicted_distance_km",
        "mean_capacity_penalty",
        "mean_time_penalty",
        "operationally_feasible_seed_count",
        "improved_seed_count",
        "worse_seed_count",
    ]
    frame.loc[frame["worse_all"], detail_columns].sort_values(
        "mean_improvement_pct"
    ).to_csv(OUTPUT_DIR / "persistent_worse_routes.csv", index=False)
    frame.loc[frame["high_variability"], detail_columns].sort_values(
        "std_improvement_pct",
        ascending=False,
    ).to_csv(OUTPUT_DIR / "high_variability_routes.csv", index=False)

    worst = frame.loc[frame["worse_all"]]
    high_variability = frame.loc[frame["high_variability"]]
    payload = {
        "num_routes": len(frame),
        "num_persistent_worse_routes": int(frame["worse_all"].sum()),
        "persistent_worse_pct": float(frame["worse_all"].mean() * 100.0),
        "persistent_worse_mean_original_distance_km": float(
            worst["original_distance_km"].mean()
        ),
        "all_routes_mean_original_distance_km": float(
            frame["original_distance_km"].mean()
        ),
        "persistent_worse_mean_improvement_pct": float(
            worst["mean_improvement_pct"].mean()
        ),
        "persistent_worse_mean_operationally_feasible_seed_pct": float(
            worst["operationally_feasible_seed_pct"].mean()
        ),
        "variability_threshold_p95_std_improvement_pct": variability_threshold,
        "num_high_variability_routes": int(frame["high_variability"].sum()),
        "high_variability_mean_original_distance_km": float(
            high_variability["original_distance_km"].mean()
        ),
    }
    (OUTPUT_DIR / "analysis_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(outcome_summary.to_string(index=False))
    print(node_count_summary.to_string(index=False))
    print(distance_summary.to_string(index=False))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
