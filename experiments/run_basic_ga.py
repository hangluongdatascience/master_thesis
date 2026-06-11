import sys
import time
import os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_locations, load_routes
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.core.basic_ga_runner import evaluate_ga
from src.core.baseline_runner import build_summary, save_results


def split_dataframe(df, n_splits):
    """
    Split DataFrame into n_splits batches.
    """
    chunk_size = len(df) // n_splits + 1
    return [
        df.iloc[i : i + chunk_size]
        for i in range(0, len(df), chunk_size)
    ]


def run_batch(batch_df, location_dict, region_lookup, ga_config):
    """
    Wrapper for one process.
    """
    print(f"Start batch with {len(batch_df)} routes")
    batch_start = time.time()

    results_df = evaluate_ga(
        batch_df,
        location_dict,
        region_lookup,
        ga_config=ga_config,
    )

    batch_end = time.time()
    print(
        f"Done batch with {len(batch_df)} routes in "
        f"{batch_end - batch_start:.2f} seconds"
    )

    return results_df


def main():
    total_start = time.time()

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)

    ga_config = {
        "population_size": 50,
        "generations": 100,
        "crossover_rate": 0.9,
        "mutation_rate": 0.1,
        "elitism_size": 2,
        "tournament_size": 3,
        "random_seed": 42,
    }

    # TEST NHANH
    # route_df = route_df.iloc[:10000].copy()

    print(f"Number of routes to run: {len(route_df)}")

    cpu_count = os.cpu_count() or 4
    max_workers = min(4, cpu_count)
    print(f"CPU count: {cpu_count}")
    print(f"Using max_workers = {max_workers}")

    batches = split_dataframe(route_df, max_workers)
    print(f"Number of batches: {len(batches)}")

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(
                run_batch,
                batch_df,
                location_dict,
                region_lookup,
                ga_config,
            )
            for batch_df in batches
        ]

        results_list = [future.result() for future in futures]

    results_df = pd.concat(results_list, ignore_index=True)

    summary_df = build_summary(results_df)

    print("\nResults shape:")
    print(results_df.shape)

    print("\nResults head:")
    print(results_df.head())

    print("\nSummary:")
    print(summary_df)

    save_results(
        results_df,
        summary_df,
        "data/processed/ga_results.csv",
        "data/processed/ga_summary.csv",
    )

    total_end = time.time()
    print(f"\nTotal runtime: {total_end - total_start:.2f} seconds")

    print("\nSaved files:")
    print("data/processed/ga_results.csv")
    print("data/processed/ga_summary.csv")


if __name__ == "__main__":
    main()