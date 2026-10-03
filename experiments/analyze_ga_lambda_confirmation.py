"""Analyze completed five-seed lambda confirmation runs."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd


INPUT_PATH = Path("data/processed/ga_lambda_confirmation_10pct/run_summaries.csv")
OUTPUT_DIR = Path("data/processed/ga_lambda_confirmation_10pct/analysis")
EXPECTED_SEEDS = {42, 43, 44, 45, 46}
EXPECTED_PAIRS = {(25.0, 50.0), (50.0, 50.0), (25.0, 75.0), (75.0, 75.0)}
REFERENCE_PAIR = (50.0, 50.0)
T_CRITICAL_95_DF4 = 2.7764451051977987

METRICS = [
    "avg_improvement_pct",
    "improved_route_pct",
    "operationally_feasible_pct",
    "avg_capacity_penalty",
    "avg_time_penalty",
    "worse_route_pct",
    "capacity_violation_pct",
    "time_violation_pct",
    "both_violation_pct",
]


def validate_runs(runs: pd.DataFrame) -> None:
    actual_pairs = set(
        zip(runs["lambda_capacity"].astype(float), runs["lambda_time"].astype(float))
    )
    if actual_pairs != EXPECTED_PAIRS:
        raise ValueError(f"Expected pairs {EXPECTED_PAIRS}, found {actual_pairs}")
    for pair in EXPECTED_PAIRS:
        subset = runs[
            (runs["lambda_capacity"] == pair[0])
            & (runs["lambda_time"] == pair[1])
        ]
        seeds = set(subset["experiment_seed"].astype(int))
        if seeds != EXPECTED_SEEDS or len(subset) != len(EXPECTED_SEEDS):
            raise ValueError(f"Incomplete runs for {pair}: seeds={sorted(seeds)}")


def summarize_with_ci(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (lambda_capacity, lambda_time), group in runs.groupby(
        ["lambda_capacity", "lambda_time"]
    ):
        row = {
            "lambda_capacity": lambda_capacity,
            "lambda_time": lambda_time,
            "num_seeds": len(group),
        }
        for metric in METRICS:
            mean = float(group[metric].mean())
            std = float(group[metric].std(ddof=1))
            margin = T_CRITICAL_95_DF4 * std / math.sqrt(len(group))
            row[f"{metric}_mean"] = mean
            row[f"{metric}_std"] = std
            row[f"{metric}_ci95_low"] = mean - margin
            row[f"{metric}_ci95_high"] = mean + margin
        rows.append(row)
    return pd.DataFrame(rows)


def add_pareto_and_knee(summary: pd.DataFrame) -> pd.DataFrame:
    result = summary.copy()
    improvement = "avg_improvement_pct_mean"
    feasibility = "operationally_feasible_pct_mean"
    pareto = []
    for index, row in result.iterrows():
        dominated = False
        for other_index, other in result.iterrows():
            if index == other_index:
                continue
            weakly_better = (
                other[improvement] >= row[improvement]
                and other[feasibility] >= row[feasibility]
            )
            strictly_better = (
                other[improvement] > row[improvement]
                or other[feasibility] > row[feasibility]
            )
            if weakly_better and strictly_better:
                dominated = True
                break
        pareto.append(not dominated)
    result["pareto_distance_feasibility"] = pareto

    def normalize(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
        span = series.max() - series.min()
        normalized = (series - series.min()) / span if span else pd.Series(1.0, index=series.index)
        return normalized if higher_is_better else 1.0 - normalized

    normalized_improvement = normalize(result[improvement])
    normalized_feasibility = normalize(result[feasibility])
    result["distance_to_2d_ideal"] = np.sqrt(
        (1.0 - normalized_improvement) ** 2
        + (1.0 - normalized_feasibility) ** 2
    )

    normalized_capacity = normalize(result["avg_capacity_penalty_mean"], False)
    normalized_time = normalize(result["avg_time_penalty_mean"], False)
    result["distance_to_4d_ideal"] = np.sqrt(
        (1.0 - normalized_improvement) ** 2
        + (1.0 - normalized_feasibility) ** 2
        + (1.0 - normalized_capacity) ** 2
        + (1.0 - normalized_time) ** 2
    )
    return result.sort_values("distance_to_4d_ideal")


def paired_differences(runs: pd.DataFrame) -> pd.DataFrame:
    reference = runs[
        (runs["lambda_capacity"] == REFERENCE_PAIR[0])
        & (runs["lambda_time"] == REFERENCE_PAIR[1])
    ].set_index("experiment_seed")
    rows = []
    for pair in sorted(EXPECTED_PAIRS):
        if pair == REFERENCE_PAIR:
            continue
        candidate = runs[
            (runs["lambda_capacity"] == pair[0])
            & (runs["lambda_time"] == pair[1])
        ].set_index("experiment_seed")
        for metric in METRICS:
            differences = candidate.loc[sorted(EXPECTED_SEEDS), metric] - reference.loc[
                sorted(EXPECTED_SEEDS), metric
            ]
            mean = float(differences.mean())
            std = float(differences.std(ddof=1))
            margin = T_CRITICAL_95_DF4 * std / math.sqrt(len(differences))
            rows.append(
                {
                    "lambda_capacity": pair[0],
                    "lambda_time": pair[1],
                    "reference_lambda_capacity": REFERENCE_PAIR[0],
                    "reference_lambda_time": REFERENCE_PAIR[1],
                    "metric": metric,
                    "mean_paired_difference": mean,
                    "std_paired_difference": std,
                    "ci95_low": mean - margin,
                    "ci95_high": mean + margin,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(INPUT_PATH)
    runs = pd.read_csv(INPUT_PATH)
    validate_runs(runs)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary = add_pareto_and_knee(summarize_with_ci(runs))
    paired = paired_differences(runs)
    summary.to_csv(OUTPUT_DIR / "confirmation_summary_with_ci.csv", index=False)
    paired.to_csv(OUTPUT_DIR / "paired_differences_vs_50_50.csv", index=False)

    display_columns = [
        "lambda_capacity",
        "lambda_time",
        "avg_improvement_pct_mean",
        "operationally_feasible_pct_mean",
        "avg_capacity_penalty_mean",
        "avg_time_penalty_mean",
        "worse_route_pct_mean",
        "pareto_distance_feasibility",
        "distance_to_4d_ideal",
    ]
    print(summary[display_columns].to_string(index=False))


if __name__ == "__main__":
    main()
