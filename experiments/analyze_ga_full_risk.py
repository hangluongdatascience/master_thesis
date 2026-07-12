import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))


INPUTS = {
    "ga_distance_only": Path(
        "data/processed/ga_full/ga_distance_only_full_p50_g50_results.csv"
    ),
    "ga_capacity_time_lc50_lt50": Path(
        "data/processed/ga_full/ga_capacity_time_lc50_lt50_full_p50_g50_results.csv"
    ),
    "ga_capacity_time_lc50_lt100": Path(
        "data/processed/ga_full/ga_capacity_time_lc50_lt100_full_p50_g50_results.csv"
    ),
}
OUTPUT_DIR = Path("data/processed/report_full")


def summarize_risk(method_name, path):
    df = pd.read_csv(path)
    success_df = df[df["success"] == True].copy()
    worse_df = success_df[success_df["improvement_km"] < 0].copy()
    no_improve_df = success_df[success_df["improvement_km"] <= 0].copy()

    summary = {
        "method": method_name,
        "num_success_routes": len(success_df),
        "num_worse_routes": len(worse_df),
        "worse_route_pct": len(worse_df) / len(success_df) * 100.0,
        "num_non_improved_routes": len(no_improve_df),
        "non_improved_route_pct": len(no_improve_df) / len(success_df) * 100.0,
        "min_improvement_km": success_df["improvement_km"].min(),
        "p01_improvement_km": success_df["improvement_km"].quantile(0.01),
        "median_improvement_km": success_df["improvement_km"].median(),
        "p99_improvement_km": success_df["improvement_km"].quantile(0.99),
    }

    worst_cols = [
        "row_id",
        "method",
        "original_route",
        "predicted_route",
        "original_distance_km",
        "predicted_distance_km",
        "improvement_km",
        "improvement_pct",
        "capacity_penalty",
        "time_penalty",
    ]
    worst_routes = worse_df.sort_values("improvement_km").head(20)[worst_cols]
    return summary, worst_routes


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

    summaries = []
    for method_name, path in INPUTS.items():
        if not path.exists():
            raise FileNotFoundError(path)
        summary, worst_routes = summarize_risk(method_name, path)
        summaries.append(summary)
        worst_routes.to_csv(
            OUTPUT_DIR / f"{method_name}_worst_routes.csv",
            index=False,
        )

    summary_df = pd.DataFrame(summaries)
    summary_df.to_csv(OUTPUT_DIR / "ga_full_risk_summary.csv", index=False)

    display_df = summary_df.copy()
    for col in ["num_success_routes", "num_worse_routes", "num_non_improved_routes"]:
        display_df[col] = display_df[col].map(lambda x: f"{int(x):,}")
    for col in ["worse_route_pct", "non_improved_route_pct"]:
        display_df[col] = display_df[col].map(format_pct)
    for col in [
        "min_improvement_km",
        "p01_improvement_km",
        "median_improvement_km",
        "p99_improvement_km",
    ]:
        display_df[col] = display_df[col].map(format_float)

    report_md = [
        "# GA Full Risk Analysis",
        "",
        "## Scope",
        "",
        "- Counts routes where GA predicted route is worse than the original route.",
        "- `worse_routes` means `improvement_km < 0`.",
        "- `non_improved_routes` means `improvement_km <= 0`.",
        "",
        "## Summary",
        "",
        to_markdown_table(display_df),
    ]
    (OUTPUT_DIR / "ga_full_risk_summary.md").write_text(
        "\n".join(report_md),
        encoding="utf-8",
    )

    print(f"Saved GA full risk analysis to {OUTPUT_DIR}")
    print(display_df)


if __name__ == "__main__":
    main()
