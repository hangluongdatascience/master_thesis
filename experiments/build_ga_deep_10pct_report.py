import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))


INPUT_DIR = Path("data/processed/ga_deep_10pct")
OUTPUT_DIR = Path("data/processed/report_ga_deep_10pct")

SUMMARY_FILES = [
    INPUT_DIR / "ga_distance_only_deep_p50_g50_summary.csv",
    INPUT_DIR / "ga_capacity_time_lc50_lt50_deep_p50_g50_summary.csv",
    INPUT_DIR / "ga_capacity_time_lc50_lt100_deep_p50_g50_summary.csv",
]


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

    missing_files = [path for path in SUMMARY_FILES if not path.exists()]
    if missing_files:
        missing_text = "\n".join(str(path) for path in missing_files)
        raise FileNotFoundError(f"Missing summary files:\n{missing_text}")

    report_df = pd.concat(
        [pd.read_csv(path) for path in SUMMARY_FILES],
        ignore_index=True,
    )
    report_df.to_csv(OUTPUT_DIR / "ga_deep_10pct_comparison.csv", index=False)

    display_cols = [
        "variant_name",
        "population_size",
        "generations",
        "num_success_routes",
        "num_failed_routes",
        "improved_route_pct",
        "avg_predicted_distance_km",
        "avg_improvement_km",
        "avg_improvement_pct",
        "avg_capacity_penalty",
        "avg_time_penalty",
        "avg_runtime_sec",
        "wall_runtime_sec",
    ]
    display_df = report_df[display_cols].copy()
    display_df["num_success_routes"] = display_df["num_success_routes"].map(lambda x: f"{int(x):,}")
    display_df["num_failed_routes"] = display_df["num_failed_routes"].map(lambda x: f"{int(x):,}")
    for col in [
        "improved_route_pct",
        "avg_improvement_pct",
    ]:
        display_df[col] = display_df[col].map(format_pct)
    for col in [
        "avg_predicted_distance_km",
        "avg_improvement_km",
        "avg_capacity_penalty",
        "avg_time_penalty",
        "avg_runtime_sec",
        "wall_runtime_sec",
    ]:
        display_df[col] = display_df[col].map(lambda x: format_float(x, 4))

    display_df.to_csv(OUTPUT_DIR / "ga_deep_10pct_comparison_display.csv", index=False)

    report_md = [
        "# GA Deep 10% Comparison",
        "",
        "## Scope",
        "",
        "- Data: 10% sample of valid routes, filtered to routes with at least 2 nodes.",
        "- GA config: population_size=50, generations=50.",
        "- `ga_distance_only` is the distance-only ablation.",
        "- `ga_capacity_time_lc50_lt50` is the main constrained candidate.",
        "- `ga_capacity_time_lc50_lt100` is a time-penalty sensitivity candidate.",
        "",
        "## Comparison Table",
        "",
        to_markdown_table(display_df),
        "",
        "## Decision",
        "",
        "- Use `ga_distance_only` as the full-data ablation model.",
        "- Use `ga_capacity_time_lc50_lt50` as the main constrained full-data model.",
        "- Keep `ga_capacity_time_lc50_lt100` as optional sensitivity analysis because it lowers time penalty but loses distance improvement.",
    ]
    (OUTPUT_DIR / "ga_deep_10pct_comparison.md").write_text(
        "\n".join(report_md),
        encoding="utf-8",
    )

    print(f"Saved GA deep 10% report to {OUTPUT_DIR}")
    print(display_df)


if __name__ == "__main__":
    main()
