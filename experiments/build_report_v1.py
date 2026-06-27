import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))


OUTPUT_DIR = Path("data/processed/report_v1")


def load_summary(path, method, sample_scope):
    df = pd.read_csv(path)
    df.insert(0, "method", method)
    df.insert(1, "sample_scope", sample_scope)
    return df


def format_pct(value):
    return f"{value:.2f}%"


def format_float(value):
    return f"{value:.2f}"


def to_markdown_table(df):
    headers = list(df.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(row[col]) for col in headers) + " |")
    return "\n".join(lines)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    historical = load_summary(
        "data/processed/historical_summary.csv",
        "Historical baseline",
        "full data",
    )
    nearest_neighbor = load_summary(
        "data/processed/nearest_neighbor_summary.csv",
        "Nearest Neighbor fixed hub",
        "full data",
    )
    ga_variants = pd.read_csv("data/processed/ga_variants_10pct_comparison.csv")
    ga_variants.insert(1, "sample_scope", "10% valid routes")

    report_df = pd.concat([historical, nearest_neighbor, ga_variants], ignore_index=True)
    report_df.to_csv(OUTPUT_DIR / "model_comparison_v1.csv", index=False)

    display_cols = [
        "method",
        "sample_scope",
        "num_success_routes",
        "num_failed_routes",
        "improved_route_pct",
        "avg_original_distance_km",
        "avg_predicted_distance_km",
        "avg_improvement_km",
        "avg_improvement_pct",
        "avg_runtime_sec",
    ]
    optional_cols = [
        "avg_best_fitness",
        "avg_capacity_penalty",
        "avg_time_penalty",
    ]
    display_cols.extend([col for col in optional_cols if col in report_df.columns])
    display_df = report_df[display_cols].copy()

    display_df["num_success_routes"] = display_df["num_success_routes"].map(lambda x: f"{int(x):,}")
    display_df["num_failed_routes"] = display_df["num_failed_routes"].map(lambda x: f"{int(x):,}")
    for col in [
        "avg_original_distance_km",
        "avg_predicted_distance_km",
        "avg_improvement_km",
        "avg_runtime_sec",
    ]:
        display_df[col] = display_df[col].map(format_float)
    for col in ["improved_route_pct", "avg_improvement_pct"]:
        display_df[col] = display_df[col].map(format_pct)
    for col in optional_cols:
        if col in display_df.columns:
            display_df[col] = display_df[col].fillna(0.0).map(format_float)

    display_df.to_csv(OUTPUT_DIR / "model_comparison_v1_display.csv", index=False)

    report_md = [
        "# Model Comparison Report v1",
        "",
        "## Scope",
        "",
        "- Historical baseline and Nearest Neighbor use full data.",
        "- GA variants use a 10% sample of valid routes after filtering routes with fewer than 2 nodes.",
        "- Nearest Neighbor keeps the start hub and end hub fixed.",
        "- GA variants keep start/end hubs fixed and select intermediate nodes from same-region candidates.",
        "",
        "## Comparison Table",
        "",
        to_markdown_table(display_df),
        "",
        "## Reading Notes",
        "",
        "- `ga_distance_only` is the unconstrained evolutionary model and acts as the GA ablation baseline.",
        "- `ga_capacity_only` adds only capacity penalty.",
        "- `ga_time_only` adds only time penalty.",
        "- `ga_capacity_time` is closest to the thesis formulation because it includes both operational penalties.",
        "- Adding penalties slightly reduces distance improvement, which is expected because the objective balances distance with operational feasibility.",
    ]
    (OUTPUT_DIR / "model_comparison_v1.md").write_text("\n".join(report_md), encoding="utf-8")

    print(f"Saved report v1 to {OUTPUT_DIR}")
    print(display_df)


if __name__ == "__main__":
    main()
