"""Measure how Gaussian perturbation changes the original numeric fields."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    frame = pd.read_parquet(args.input)
    rows = []
    for column in frame:
        if column.startswith("avg_waiting_time"):
            group = "waiting"
        elif column.startswith("avg_travel_time"):
            group = "travel"
        elif column == "order_amount":
            group = "orders"
        else:
            continue

        before = frame[column].dropna().to_numpy(dtype=float)
        nonzero = before != 0
        baseline_ranks = pd.Series(rankdata(before))
        sorted_before = np.sort(before)
        mean_absolute_before = np.mean(np.abs(before))
        for seed in range(42, 47):
            # Reuse a standard-normal draw across levels for a paired comparison.
            rng = np.random.default_rng([seed, frame.columns.get_loc(column)])
            noise = rng.standard_normal(before.size)
            for percent in range(1, 11):
                after = before * (1 + noise * percent / 100)
                if group == "orders":
                    after = np.maximum(1, np.rint(after))
                else:
                    after = np.maximum(0, after)
                relative_change = np.abs(after[nonzero] - before[nonzero])
                relative_change /= np.abs(before[nonzero])
                distribution_shift = np.mean(np.abs(np.sort(after) - sorted_before))
                rows.append({
                    "sigma_pct": percent,
                    "seed": seed,
                    "group": group,
                    "column": column,
                    "n": before.size,
                    "spearman": baseline_ranks.corr(pd.Series(rankdata(after))),
                    "mean_abs_relative_change_pct": 100 * relative_change.mean(),
                    "p95_abs_relative_change_pct": 100 * np.quantile(relative_change, .95),
                    "normalized_wasserstein_pct": 100 * distribution_shift / mean_absolute_before,
                })

    results = pd.DataFrame(rows)
    results.to_csv(args.output, index=False)
    metrics = list(results.columns[5:])
    summary = results.groupby(["sigma_pct", "group"])[metrics].mean().unstack()
    print(f"{len(frame):,} input rows, {len(results)} evaluations")
    print(results.groupby("group")["n"].agg(["min", "max"]).to_string())
    print(summary.round(4).to_string())


if __name__ == "__main__":
    main()
