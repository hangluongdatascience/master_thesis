"""Matched-seed comparison between adapted HGS and the thesis GA (25, 75)."""

from __future__ import annotations

import math
import os
from pathlib import Path

import pandas as pd


DEFAULT_SEEDS = list(range(42, 52))
SEEDS = [
    int(value.strip())
    for value in os.getenv(
        "HGS_COMPARISON_SEEDS", ",".join(map(str, DEFAULT_SEEDS))
    ).split(",")
]
HGS_ROOT = Path("data/processed/hgs_multiseed_full/hgs_adapted_lc25_lt75")
GA_ROOT = Path(
    "data/processed/ga_multiseed_full/ga_capacity_time_lc25_lt75"
)
GA_ANALYSIS_ROOT = Path(
    "data/processed/ga_multiseed_full/"
    "ga_capacity_time_lc25_lt75_analysis_10seeds"
)
OUTPUT_DIR = Path(
    f"data/processed/comparisons/hgs_vs_ga_{len(SEEDS)}seeds"
)
HGS_STEM = "hgs_adapted_lc25_lt75_full_p50_g50"
GA_STEM = "ga_capacity_time_lc25_lt75_full_p50_g50"
METRICS = {
    "avg_improvement_pct": "higher",
    "improved_route_pct": "higher",
    "operationally_feasible_pct": "higher",
    "avg_predicted_distance_km": "lower",
    "avg_capacity_penalty": "lower",
    "avg_time_penalty": "lower",
    "avg_best_fitness": "lower",
    "avg_runtime_sec": "lower",
    "wall_runtime_sec": "lower",
}


def interval(values: pd.Series) -> dict:
    values = values.astype(float)
    mean = float(values.mean())
    std = float(values.std(ddof=1))
    # Two-sided 95% Student-t critical values for the seed counts used here.
    critical_by_df = {
        1: 12.7062047364,
        2: 4.3026527297,
        3: 3.1824463053,
        4: 2.7764451052,
        5: 2.5705818356,
        6: 2.4469118511,
        7: 2.3646242510,
        8: 2.3060041350,
        9: 2.2621571629,
        10: 2.2281388520,
        11: 2.2009851601,
        12: 2.1788128297,
        13: 2.1603686565,
        14: 2.1447866879,
        15: 2.1314495456,
        16: 2.1199052992,
        17: 2.1098155778,
        18: 2.1009220402,
        19: 2.0930240544,
    }
    degrees_of_freedom = len(values) - 1
    if degrees_of_freedom not in critical_by_df:
        raise ValueError(
            f"Unsupported seed count for t interval: {len(values)}"
        )
    margin = critical_by_df[degrees_of_freedom] * std / math.sqrt(len(values))
    return {
        "num_seeds": len(values),
        "mean": mean,
        "std": std,
        "ci95_low": mean - margin,
        "ci95_high": mean + margin,
    }


def paths(seed: int, method: str) -> tuple[Path, Path]:
    if method == "hgs":
        root, stem = HGS_ROOT, HGS_STEM
    else:
        root, stem = GA_ROOT, GA_STEM
    run_dir = root / f"seed_{seed:03d}"
    return (
        run_dir / f"{stem}_seed{seed}_results.csv",
        run_dir / f"{stem}_seed{seed}_summary.csv",
    )


def load_summaries(method: str) -> pd.DataFrame:
    frames = []
    for seed in SEEDS:
        _, summary_path = paths(seed, method)
        if not summary_path.exists():
            raise FileNotFoundError(summary_path)
        frame = pd.read_csv(summary_path)
        frame["experiment_seed"] = seed
        frames.append(frame)
    combined = pd.concat(frames, ignore_index=True).sort_values("experiment_seed")
    if method == "ga":
        corrected = pd.read_csv(
            GA_ANALYSIS_ROOT / "seed_outcome_rates_with_tolerance.csv"
        ).set_index("experiment_seed")
        combined["improved_route_pct"] = combined["experiment_seed"].map(
            corrected["improved_route_pct"]
        )
    return combined


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summaries = {
        "adapted_hgs": load_summaries("hgs"),
        "basic_ga_25_75": load_summaries("ga"),
    }
    rows = []
    for method, frame in summaries.items():
        for metric, direction in METRICS.items():
            rows.append(
                {
                    "method": method,
                    "metric": metric,
                    "favorable_direction": direction,
                    **interval(frame[metric]),
                }
            )
    pd.DataFrame(rows).to_csv(
        OUTPUT_DIR / "method_summary_with_ci.csv", index=False
    )

    hgs = summaries["adapted_hgs"].set_index("experiment_seed")
    ga = summaries["basic_ga_25_75"].set_index("experiment_seed")
    paired_rows = []
    for metric, direction in METRICS.items():
        paired_rows.append(
            {
                "metric": metric,
                "favorable_direction": direction,
                "difference_definition": "adapted_hgs_minus_basic_ga",
                **interval(hgs[metric] - ga[metric]),
            }
        )
    pd.DataFrame(paired_rows).to_csv(
        OUTPUT_DIR / "paired_seed_differences.csv", index=False
    )

    outcome_rows = []
    usecols = [
        "row_id",
        "best_fitness",
        "predicted_distance_km",
        "capacity_penalty",
        "time_penalty",
    ]
    tolerance = 1e-9
    for seed in SEEDS:
        hgs_results_path, _ = paths(seed, "hgs")
        ga_results_path, _ = paths(seed, "ga")
        hgs_results = pd.read_csv(hgs_results_path, usecols=usecols).set_index("row_id")
        ga_results = pd.read_csv(ga_results_path, usecols=usecols).set_index("row_id")
        if not hgs_results.index.equals(ga_results.index):
            raise ValueError(f"Route IDs do not align for seed {seed}")
        difference = hgs_results["best_fitness"] - ga_results["best_fitness"]
        valid = difference.notna()
        hgs_better = valid & (difference < -tolerance)
        ga_better = valid & (difference > tolerance)
        ties = valid & ~(hgs_better | ga_better)
        count = int(valid.sum())
        outcome_rows.append(
            {
                "experiment_seed": seed,
                "num_valid_routes": count,
                "hgs_better": int(hgs_better.sum()),
                "ga_better": int(ga_better.sum()),
                "tie": int(ties.sum()),
                "hgs_better_pct": hgs_better.sum() / count * 100.0,
                "ga_better_pct": ga_better.sum() / count * 100.0,
                "tie_pct": ties.sum() / count * 100.0,
                "mean_fitness_difference": float(difference[valid].mean()),
            }
        )
    pd.DataFrame(outcome_rows).to_csv(
        OUTPUT_DIR / "route_outcomes_by_seed.csv", index=False
    )

    print(pd.DataFrame(rows).to_string(index=False))
    print(pd.DataFrame(paired_rows).to_string(index=False))
    print(pd.DataFrame(outcome_rows).to_string(index=False))


if __name__ == "__main__":
    main()
