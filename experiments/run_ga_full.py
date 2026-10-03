import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.core.basic_ga_runner import evaluate_ga
from src.core.baseline_runner import build_summary, save_results
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.distance import build_distance_matrix
from src.utils.route_filter import filter_valid_routes, route_validity_summary


OUTPUT_DIR = Path("data/processed/ga_full")

BASE_GA_CONFIG = {
    "population_size": int(os.getenv("GA_POPULATION_SIZE", "50")),
    "generations": int(os.getenv("GA_GENERATIONS", "50")),
    "crossover_rate": float(os.getenv("GA_CROSSOVER_RATE", "0.9")),
    "mutation_rate": float(os.getenv("GA_MUTATION_RATE", "0.1")),
    "elitism_size": int(os.getenv("GA_ELITISM_SIZE", "2")),
    "tournament_size": int(os.getenv("GA_TOURNAMENT_SIZE", "3")),
    "random_seed": int(os.getenv("GA_RANDOM_SEED", "42")),
}

VARIANTS = {
    "ga_distance_only": {
        "lambda_capacity": 0.0,
        "lambda_time": 0.0,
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


def split_dataframe(df, n_splits):
    chunk_size = len(df) // n_splits + 1
    return [df.iloc[i : i + chunk_size] for i in range(0, len(df), chunk_size)]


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

    print(
        f"Done {method_name} batch with {len(batch_df)} routes in "
        f"{time.time() - batch_start:.2f} seconds"
    )
    return results_df


def run_variant(valid_route_df, location_dict, region_lookup, ga_config, method_name):
    cpu_count = os.cpu_count() or 4
    max_workers = min(int(os.getenv("GA_MAX_WORKERS", "4")), cpu_count)
    batches = split_dataframe(valid_route_df, max_workers)
    worker_ga_config = dict(ga_config)
    if "distance_matrix" not in worker_ga_config:
        node_index, distance_matrix = build_distance_matrix(location_dict)
        worker_ga_config["node_index"] = node_index
        worker_ga_config["distance_matrix"] = distance_matrix

    print(f"CPU count: {cpu_count}")
    print(f"Using max_workers = {max_workers}")
    print(f"Number of batches: {len(batches)}")

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(
                run_batch,
                batch_df,
                location_dict,
                region_lookup,
                worker_ga_config,
                method_name,
            )
            for batch_df in batches
        ]
        results_list = [future.result() for future in futures]

    return pd.concat(results_list, ignore_index=True)


def main():
    total_start = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    variant_name = os.getenv("GA_FULL_VARIANT", "ga_distance_only")
    if variant_name not in VARIANTS:
        raise ValueError(f"Unsupported GA_FULL_VARIANT: {variant_name}")

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    valid_route_df = filter_valid_routes(route_df).sort_index()

    route_validity_summary(route_df).to_csv(
        OUTPUT_DIR / "route_validity_summary.csv",
        index=False,
    )

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)
    operational_lookups = estimate_operational_lookups(route_df, location_dict)

    method_name = (
        f"{variant_name}_full_p{BASE_GA_CONFIG['population_size']}"
        f"_g{BASE_GA_CONFIG['generations']}"
    )
    ga_config = {
        **BASE_GA_CONFIG,
        **operational_lookups,
        **VARIANTS[variant_name],
    }

    print(f"Variant: {variant_name}")
    print(f"Method name: {method_name}")
    print(f"Full routes: {len(route_df)}")
    print(f"Valid routes: {len(valid_route_df)}")
    print(f"Skipped routes: {len(route_df) - len(valid_route_df)}")
    print(f"Population size: {BASE_GA_CONFIG['population_size']}")
    print(f"Generations: {BASE_GA_CONFIG['generations']}")
    print(f"Lambda capacity: {ga_config['lambda_capacity']}")
    print(f"Lambda time: {ga_config['lambda_time']}")

    results_df = run_variant(
        valid_route_df,
        location_dict,
        region_lookup,
        ga_config,
        method_name,
    )
    summary_df = build_summary(results_df)
    summary_df.insert(0, "method", method_name)
    summary_df.insert(1, "sample_scope", "full valid routes")
    summary_df.insert(2, "variant_name", variant_name)
    summary_df.insert(3, "population_size", BASE_GA_CONFIG["population_size"])
    summary_df.insert(4, "generations", BASE_GA_CONFIG["generations"])
    summary_df.insert(5, "lambda_capacity", ga_config["lambda_capacity"])
    summary_df.insert(6, "lambda_time", ga_config["lambda_time"])
    summary_df["wall_runtime_sec"] = time.time() - total_start

    save_results(
        results_df,
        summary_df,
        OUTPUT_DIR / f"{method_name}_results.csv",
        OUTPUT_DIR / f"{method_name}_summary.csv",
    )

    print("\nSummary:")
    print(summary_df)
    print(f"\nTotal runtime: {time.time() - total_start:.2f} seconds")


if __name__ == "__main__":
    main()
