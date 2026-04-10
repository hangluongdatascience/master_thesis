import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_locations, load_routes
from src.data.build_lookup import build_location_dict
from src.core.baseline_runner import evaluate_baseline, build_summary, save_results


def main():
    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    location_dict = build_location_dict(loc_df)

    method = "nearest_neighbor"

    results_df = evaluate_baseline(route_df, location_dict, method=method)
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
        f"data/processed/{method}_results.csv",
        f"data/processed/{method}_summary.csv",
    )

    print("\nSaved files:")
    print(f"data/processed/{method}_results.csv")
    print(f"data/processed/{method}_summary.csv")


if __name__ == "__main__":
    main()