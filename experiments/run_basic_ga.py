import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_locations, load_routes
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.core.basic_ga_runner import evaluate_ga, build_summary, save_results


def main():
    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)

    results_df = evaluate_ga(
        route_df,
        location_dict,
        region_lookup,
        population_size=50,
        generations=100,
        crossover_rate=0.9,
        mutation_rate=0.2,
        elitism_size=2,
        tournament_size=3,
        random_seed=42,
    )

    summary_df = build_summary(results_df)

    print("Results shape:")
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

    print("\nSaved files:")
    print("data/processed/ga_results.csv")
    print("data/processed/ga_summary.csv")


if __name__ == "__main__":
    main()