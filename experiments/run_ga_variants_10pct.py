import sys
import time
import os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_locations, load_routes
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.core.basic_ga_runner import evaluate_ga
from src.core.baseline_runner import build_summary, save_results
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes


SAMPLE_FRAC = 0.10
SAMPLE_RANDOM_STATE = 42


BASE_GA_CONFIG = {
    "population_size": int(os.getenv("GA_POPULATION_SIZE", "20")),
    "generations": int(os.getenv("GA_GENERATIONS", "10")),
    "crossover_rate": 0.9,
    "mutation_rate": 0.1,
    "elitism_size": 2,
    "tournament_size": 3,
    "random_seed": 42,
}


GA_VARIANTS = {
    "ga_distance_only": {
        "lambda_capacity": 0.0,
        "lambda_time": 0.0,
    },
    "ga_capacity_only": {
        "lambda_capacity": 100.0,
        "lambda_time": 0.0,
    },
    "ga_time_only": {
        "lambda_capacity": 0.0,
        "lambda_time": 100.0,
    },
    "ga_capacity_time": {
        "lambda_capacity": 100.0,
        "lambda_time": 100.0,
    },
}


def split_dataframe(df, n_splits):
    chunk_size = len(df) // n_splits + 1
    return [
        df.iloc[i : i + chunk_size]
        for i in range(0, len(df), chunk_size)
    ]


def run_batch(batch_df, location_dict, region_lookup, ga_config, method_name):
    print(f"Start {method_name} batch with {len(batch_df)} routes")
    batch_start = time.time()

    results_df = evaluate_ga(
        batch_df,
        location_dict,
        region_lookup,
        ga_config=ga_config,
        method_name=method_name,
    )

    batch_end = time.time()
    print(
        f"Done {method_name} batch with {len(batch_df)} routes in "
        f"{batch_end - batch_start:.2f} seconds"
    )

    return results_df


def run_variant(sample_df, location_dict, region_lookup, ga_config, method_name):
    cpu_count = os.cpu_count() or 4
    max_workers = min(4, cpu_count)
    batches = split_dataframe(sample_df, max_workers)

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(
                run_batch,
                batch_df,
                location_dict,
                region_lookup,
                ga_config,
                method_name,
            )
            for batch_df in batches
        ]
        results_list = [future.result() for future in futures]

    return pd.concat(results_list, ignore_index=True)


def main():
    total_start = time.time()

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    valid_route_df = filter_valid_routes(route_df)

    sample_df = valid_route_df.sample(
        frac=SAMPLE_FRAC,
        random_state=SAMPLE_RANDOM_STATE,
    ).sort_index()

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)

    print(f"Full routes: {len(route_df)}")
    print(f"Valid routes with at least 2 nodes: {len(valid_route_df)}")
    print(f"Skipped invalid routes: {len(route_df) - len(valid_route_df)}")
    print(f"Sample routes: {len(sample_df)} ({SAMPLE_FRAC:.0%})")
    print("Estimating operational lookups from full historical data...")
    operational_lookups = estimate_operational_lookups(route_df, location_dict)

    summaries = []

    for method_name, variant_config in GA_VARIANTS.items():
        variant_start = time.time()
        print(f"\nRunning {method_name}")

        ga_config = {
            **BASE_GA_CONFIG,
            **operational_lookups,
            **variant_config,
        }

        results_df = run_variant(
            sample_df,
            location_dict,
            region_lookup,
            ga_config,
            method_name,
        )
        summary_df = build_summary(results_df)
        summary_df.insert(0, "method", method_name)
        summary_df.insert(1, "sample_frac", SAMPLE_FRAC)
        summaries.append(summary_df)

        save_results(
            results_df,
            summary_df,
            f"data/processed/{method_name}_10pct_results.csv",
            f"data/processed/{method_name}_10pct_summary.csv",
        )

        print(summary_df)
        print(f"{method_name} runtime: {time.time() - variant_start:.2f} seconds")

    comparison_df = pd.concat(summaries, ignore_index=True)
    comparison_path = Path("data/processed/ga_variants_10pct_comparison.csv")
    comparison_df.to_csv(comparison_path, index=False)

    print("\nGA variants comparison:")
    print(comparison_df)
    print(f"\nSaved comparison: {comparison_path}")
    print(f"Total runtime: {time.time() - total_start:.2f} seconds")


if __name__ == "__main__":
    main()
