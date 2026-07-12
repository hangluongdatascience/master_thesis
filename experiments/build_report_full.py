import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))


OUTPUT_DIR = Path("data/processed/report_full")


def load_summary(path, method_label, sample_scope):
    df = pd.read_csv(path)
    df.insert(0, "method_label", method_label)
    df.insert(1, "sample_scope_label", sample_scope)
    return df


def format_pct(value):
    return f"{value:.2f}%"


def format_float(value, digits=2):
    return f"{value:.{digits}f}"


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

    summaries = [
        load_summary(
            "data/processed/historical_summary.csv",
            "Historical baseline",
            "full data",
        ),
        load_summary(
            "data/processed/nearest_neighbor_summary.csv",
            "Nearest Neighbor fixed hub",
            "full data",
        ),
        load_summary(
            "data/processed/ga_full/ga_distance_only_full_p50_g50_summary.csv",
            "GA distance-only",
            "full valid routes",
        ),
        load_summary(
            "data/processed/ga_full/ga_capacity_time_lc50_lt50_full_p50_g50_summary.csv",
            "GA capacity+time lc50 lt50",
            "full valid routes",
        ),
    ]

    optional_path = Path(
        "data/processed/ga_full/ga_capacity_time_lc50_lt100_full_p50_g50_summary.csv"
    )
    if optional_path.exists():
        summaries.append(
            load_summary(
                optional_path,
                "GA capacity+time lc50 lt100",
                "full valid routes",
            )
        )

    report_df = pd.concat(summaries, ignore_index=True)
    report_df.to_csv(OUTPUT_DIR / "model_comparison_full.csv", index=False)

    display_cols = [
        "method_label",
        "sample_scope_label",
        "num_total_routes",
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
        "wall_runtime_sec",
    ]
    display_cols.extend([col for col in optional_cols if col in report_df.columns])
    display_df = report_df[display_cols].copy()

    for col in ["num_total_routes", "num_success_routes", "num_failed_routes"]:
        display_df[col] = display_df[col].map(lambda x: f"{int(x):,}")
    for col in [
        "avg_original_distance_km",
        "avg_predicted_distance_km",
        "avg_improvement_km",
        "avg_runtime_sec",
        "avg_best_fitness",
        "avg_capacity_penalty",
        "avg_time_penalty",
        "wall_runtime_sec",
    ]:
        if col in display_df.columns:
            display_df[col] = display_df[col].fillna(0.0).map(lambda x: format_float(x, 4))
    for col in ["improved_route_pct", "avg_improvement_pct"]:
        display_df[col] = display_df[col].map(format_pct)

    display_df.to_csv(OUTPUT_DIR / "model_comparison_full_display.csv", index=False)

    report_md = [
        "# Full Model Comparison",
        "",
        "## Scope",
        "",
        "- Historical baseline and Nearest Neighbor use all routes.",
        "- GA models use valid routes only, after filtering routes with fewer than 2 nodes.",
        "- GA full configuration: population_size=50, generations=50, max_workers=4.",
        "- `GA distance-only` is only the unconstrained ablation / distance upper-bound.",
        "- `GA capacity+time lc50 lt50` is the official proposed model because capacity and time constraints are mandatory in the thesis formulation.",
        "",
        "## Comparison Table",
        "",
        to_markdown_table(display_df),
    ]
    (OUTPUT_DIR / "model_comparison_full.md").write_text(
        "\n".join(report_md),
        encoding="utf-8",
    )

    print(f"Saved full report to {OUTPUT_DIR}")
    print(display_df)


if __name__ == "__main__":
    main()
