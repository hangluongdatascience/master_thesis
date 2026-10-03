"""Compare full-data GA variants on the matched seeds 42--51."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path("data/processed/ga_multiseed_full")
OUTPUT_DIR = Path("data/processed/comparisons/ga_variants_10seeds")
SEEDS = list(range(42, 52))
T_CRITICAL_95_DF9 = 2.2621571628540993
COMMON_LAMBDA_CAPACITY = 25.0
COMMON_LAMBDA_TIME = 75.0
MAIN_VARIANT = "ga_capacity_time_lc25_lt75"
VARIANTS = {
    "ga_distance_only": {"lambda_capacity": 0.0, "lambda_time": 0.0},
    MAIN_VARIANT: {"lambda_capacity": 25.0, "lambda_time": 75.0},
    "ga_capacity_time_lc50_lt100": {
        "lambda_capacity": 50.0,
        "lambda_time": 100.0,
    },
}
METRICS = {
    "avg_improvement_pct": "higher",
    "improved_route_pct": "higher",
    "operationally_feasible_pct": "higher",
    "avg_predicted_distance_km": "lower",
    "avg_capacity_penalty": "lower",
    "avg_time_penalty": "lower",
    "common_fitness_lc25_lt75": "lower",
    "wall_runtime_sec": "lower",
}


def interval(values: pd.Series) -> dict:
    values = values.astype(float)
    mean = float(values.mean())
    std = float(values.std(ddof=1))
    margin = T_CRITICAL_95_DF9 * std / math.sqrt(len(values))
    return {
        "num_seeds": len(values),
        "mean": mean,
        "std": std,
        "median": float(values.median()),
        "min": float(values.min()),
        "max": float(values.max()),
        "ci95_low": mean - margin,
        "ci95_high": mean + margin,
    }


def load_seed_summaries(variant: str) -> pd.DataFrame:
    analysis_dir = ROOT / f"{variant}_analysis_10seeds"
    path = analysis_dir / "seed_summaries.csv"
    frame = pd.read_csv(path).sort_values("experiment_seed")
    if frame["experiment_seed"].astype(int).tolist() != SEEDS:
        raise ValueError(f"Unexpected seeds for {variant}")
    corrected_outcomes = pd.read_csv(
        analysis_dir / "seed_outcome_rates_with_tolerance.csv"
    ).set_index("experiment_seed")
    frame["improved_route_pct"] = frame["experiment_seed"].map(
        corrected_outcomes["improved_route_pct"]
    )
    frame["common_fitness_lc25_lt75"] = (
        frame["avg_predicted_distance_km"]
        + COMMON_LAMBDA_CAPACITY * frame["avg_capacity_penalty"]
        + COMMON_LAMBDA_TIME * frame["avg_time_penalty"]
    )
    return frame


def load_route_summary(variant: str) -> pd.DataFrame:
    path = ROOT / f"{variant}_analysis_10seeds" / "route_stability_summary.csv"
    frame = pd.read_csv(
        path,
        usecols=[
            "row_id",
            "mean_improvement_pct",
            "mean_predicted_distance_km",
            "mean_capacity_penalty",
            "mean_time_penalty",
        ],
    ).sort_values("row_id")
    frame["common_fitness_lc25_lt75"] = (
        frame["mean_predicted_distance_km"]
        + COMMON_LAMBDA_CAPACITY * frame["mean_capacity_penalty"]
        + COMMON_LAMBDA_TIME * frame["mean_time_penalty"]
    )
    return frame


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    seed_frames = {variant: load_seed_summaries(variant) for variant in VARIANTS}

    summary_rows = []
    for variant, frame in seed_frames.items():
        for metric, direction in METRICS.items():
            summary_rows.append(
                {
                    "variant": variant,
                    "lambda_capacity": VARIANTS[variant]["lambda_capacity"],
                    "lambda_time": VARIANTS[variant]["lambda_time"],
                    "metric": metric,
                    "favorable_direction": direction,
                    **interval(frame[metric]),
                }
            )
    method_summary = pd.DataFrame(summary_rows)
    method_summary.to_csv(OUTPUT_DIR / "method_summary_with_ci.csv", index=False)

    paired_rows = []
    main = seed_frames[MAIN_VARIANT].set_index("experiment_seed")
    for challenger, frame in seed_frames.items():
        if challenger == MAIN_VARIANT:
            continue
        challenger_frame = frame.set_index("experiment_seed")
        for metric, direction in METRICS.items():
            differences = challenger_frame[metric] - main[metric]
            paired_rows.append(
                {
                    "challenger": challenger,
                    "reference": MAIN_VARIANT,
                    "metric": metric,
                    "favorable_direction": direction,
                    "difference_definition": "challenger_minus_reference",
                    **interval(differences),
                }
            )
    paired = pd.DataFrame(paired_rows)
    paired.to_csv(OUTPUT_DIR / "paired_seed_differences_vs_main.csv", index=False)

    main_routes = load_route_summary(MAIN_VARIANT)
    row_ids = main_routes["row_id"].to_numpy()
    route_comparison = {}
    tolerance = 1e-12
    for challenger in VARIANTS:
        if challenger == MAIN_VARIANT:
            continue
        challenger_routes = load_route_summary(challenger)
        if not np.array_equal(row_ids, challenger_routes["row_id"].to_numpy()):
            raise ValueError(f"Route ids do not align for {challenger}")
        route_comparison[challenger] = {}
        for metric, direction in {
            "mean_improvement_pct": "higher",
            "mean_predicted_distance_km": "lower",
            "mean_capacity_penalty": "lower",
            "mean_time_penalty": "lower",
            "common_fitness_lc25_lt75": "lower",
        }.items():
            difference = challenger_routes[metric] - main_routes[metric]
            valid = difference.notna()
            if direction == "lower":
                challenger_better = difference < -tolerance
                main_better = difference > tolerance
            else:
                challenger_better = difference > tolerance
                main_better = difference < -tolerance
            tie = valid & ~(challenger_better | main_better)
            denominator = int(valid.sum())
            route_comparison[challenger][metric] = {
                "num_valid_routes": denominator,
                "challenger_better": int(challenger_better.sum()),
                "main_better": int(main_better.sum()),
                "tie": int(tie.sum()),
                "challenger_better_pct": float(
                    challenger_better.sum() / denominator * 100.0
                ),
                "main_better_pct": float(main_better.sum() / denominator * 100.0),
                "tie_pct": float(tie.sum() / denominator * 100.0),
            }

    payload = {
        "seeds": SEEDS,
        "num_seeds": len(SEEDS),
        "main_variant": MAIN_VARIANT,
        "common_evaluation": {
            "lambda_capacity": COMMON_LAMBDA_CAPACITY,
            "lambda_time": COMMON_LAMBDA_TIME,
        },
        "route_level_winners": route_comparison,
    }
    (OUTPUT_DIR / "comparison_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(method_summary.to_string(index=False))
    print(paired.to_string(index=False))
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
