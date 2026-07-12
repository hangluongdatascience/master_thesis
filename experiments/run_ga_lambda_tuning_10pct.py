import os
import sys
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.core.basic_ga_runner import evaluate_ga
from src.core.baseline_runner import build_summary
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes


SAMPLE_FRAC = float(os.getenv("GA_TUNING_SAMPLE_FRAC", "0.10"))
SAMPLE_RANDOM_STATE = int(os.getenv("GA_TUNING_RANDOM_STATE", "42"))
LAMBDA_VALUES = [50.0, 100.0, 200.0]

BASE_GA_CONFIG = {
    "population_size": int(os.getenv("GA_POPULATION_SIZE", "20")),
    "generations": int(os.getenv("GA_GENERATIONS", "10")),
    "crossover_rate": 0.9,
    "mutation_rate": 0.1,
    "elitism_size": 2,
    "tournament_size": 3,
    "random_seed": 42,
}

OUTPUT_DIR = Path("data/processed/ga_lambda_tuning_10pct")


def split_dataframe(df, n_splits):
    chunk_size = len(df) // n_splits + 1
    return [df.iloc[i : i + chunk_size] for i in range(0, len(df), chunk_size)]


def run_batch(batch_df, location_dict, region_lookup, ga_config, method_name):
    return evaluate_ga(
        batch_df,
        location_dict,
        region_lookup,
        ga_config=ga_config,
        method_name=method_name,
    )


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
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    valid_route_df = filter_valid_routes(route_df)
    sample_df = valid_route_df.sample(
        frac=SAMPLE_FRAC,
        random_state=SAMPLE_RANDOM_STATE,
    ).sort_index()

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)
    operational_lookups = estimate_operational_lookups(route_df, location_dict)

    print(f"Full routes: {len(route_df)}")
    print(f"Valid routes: {len(valid_route_df)}")
    print(f"Sample routes: {len(sample_df)} ({SAMPLE_FRAC:.0%})")
    print(f"Population size: {BASE_GA_CONFIG['population_size']}")
    print(f"Generations: {BASE_GA_CONFIG['generations']}")

    summaries = []

    for lambda_capacity in LAMBDA_VALUES:
        for lambda_time in LAMBDA_VALUES:
            method_name = (
                f"ga_capacity_time_lc{int(lambda_capacity)}_lt{int(lambda_time)}"
            )
            variant_start = time.time()
            print(f"\nRunning {method_name}")

            ga_config = {
                **BASE_GA_CONFIG,
                **operational_lookups,
                "lambda_capacity": lambda_capacity,
                "lambda_time": lambda_time,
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
            summary_df.insert(2, "lambda_capacity", lambda_capacity)
            summary_df.insert(3, "lambda_time", lambda_time)
            summary_df.insert(4, "population_size", BASE_GA_CONFIG["population_size"])
            summary_df.insert(5, "generations", BASE_GA_CONFIG["generations"])
            summary_df["wall_runtime_sec"] = time.time() - variant_start
            summaries.append(summary_df)

            summary_path = OUTPUT_DIR / f"{method_name}_summary.csv"
            summary_df.to_csv(summary_path, index=False)
            print(summary_df)
            print(f"{method_name} runtime: {time.time() - variant_start:.2f} seconds")

    comparison_df = pd.concat(summaries, ignore_index=True)
    comparison_df = comparison_df.sort_values(
        by=["avg_improvement_pct", "improved_route_pct"],
        ascending=False,
    )
    comparison_path = OUTPUT_DIR / "lambda_tuning_comparison.csv"
    comparison_df.to_csv(comparison_path, index=False)

    print("\nLambda tuning comparison:")
    print(
        comparison_df[
            [
                "method",
                "lambda_capacity",
                "lambda_time",
                "avg_improvement_pct",
                "improved_route_pct",
                "avg_capacity_penalty",
                "avg_time_penalty",
                "avg_runtime_sec",
            ]
        ].to_string(index=False)
    )
    print(f"\nSaved comparison: {comparison_path}")
    print(f"Total runtime: {time.time() - total_start:.2f} seconds")


if __name__ == "__main__":
    main()
