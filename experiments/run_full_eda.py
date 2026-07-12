import sys
from pathlib import Path
from collections import Counter

import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.data.load_data import load_locations, load_routes
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.utils.distance import route_distance
from src.utils.operational_penalty import WAITING_TIME_COLUMNS, TRAVEL_TIME_COLUMNS
from src.utils.route_filter import add_route_validity_columns, route_validity_summary


OUTPUT_DIR = Path("data/processed/eda_full")


def node_type(node):
    text = str(node).strip().upper()
    if text.startswith("S"):
        return "SOC"
    if text.startswith("H"):
        return "HUB"
    return "UNKNOWN"


def route_regions(route, region_lookup):
    return [region_lookup.get(node, "unknown") for node in route]


def route_scope(regions):
    known_regions = [region for region in regions if region != "unknown"]
    if len(known_regions) == 0:
        return "unknown"
    if len(set(known_regions)) == 1:
        return f"intra_{known_regions[0]}"
    return "inter_region"


def route_distance_safe(route, location_dict):
    try:
        return route_distance(route, location_dict)
    except Exception:
        return None


def save_bar(series, title, xlabel, ylabel, path):
    ax = series.plot(kind="bar", color="#93C572", figsize=(8, 4))
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=160)
    plt.close(ax.figure)


def save_hist(series, title, xlabel, ylabel, path, bins=30):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(series.dropna(), bins=bins, color="#93C572")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_line(df, x_col, y_col, title, xlabel, ylabel, path):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df[x_col], df[y_col], marker="o", color="#93C572")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_scatter(df, x_col, y_col, title, xlabel, ylabel, path, alpha=0.25):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(df[x_col], df[y_col], alpha=alpha, color="#93C572", s=8)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_boxplot(df, column, by, title, ylabel, path):
    fig, ax = plt.subplots(figsize=(8, 4))
    df.boxplot(column=column, by=by, ax=ax)
    ax.set_title(title)
    fig.suptitle("")
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def to_markdown_table(df):
    df = df.copy()
    headers = list(df.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        values = [str(row[col]) for col in headers]
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)

    df = route_df.copy()
    df = add_route_validity_columns(df)
    df["intermediate_count"] = df["route_len"].apply(lambda n: max(n - 2, 0))
    df["regions"] = df["route"].apply(lambda route: route_regions(route, region_lookup))
    df["route_scope"] = df["regions"].apply(route_scope)
    df["soc_count"] = df["route"].apply(lambda route: sum(node_type(node) == "SOC" for node in route))
    df["hub_count"] = df["route"].apply(lambda route: sum(node_type(node) == "HUB" for node in route))
    df["has_soc"] = df["soc_count"] > 0

    df["total_processing_time"] = df[WAITING_TIME_COLUMNS].sum(axis=1, skipna=True)
    df["total_travel_time"] = df[TRAVEL_TIME_COLUMNS].sum(axis=1, skipna=True)
    df["total_time"] = df["total_processing_time"] + df["total_travel_time"]
    df["total_time_day"] = df["total_time"] / 3600 / 24

    valid_df = df[df["valid_for_routing"]].copy()
    valid_df["geo_distance_km"] = valid_df["route"].apply(
        lambda route: route_distance_safe(route, location_dict)
    )

    route_len_summary = df["route_len"].value_counts().sort_index().rename_axis("route_len").reset_index(name="num_routes")
    intermediate_summary = (
        df["intermediate_count"]
        .value_counts()
        .sort_index()
        .rename_axis("intermediate_count")
        .reset_index(name="num_routes")
    )
    scope_summary = df["route_scope"].value_counts().rename_axis("route_scope").reset_index(name="num_routes")
    region_summary = loc_df["region"].value_counts().rename_axis("region").reset_index(name="num_nodes")
    validity_summary = route_validity_summary(route_df)
    time_by_route_len = (
        valid_df.groupby("route_len")
        .agg(
            num_routes=("route_len", "size"),
            avg_total_time_day=("total_time_day", "mean"),
            median_total_time_day=("total_time_day", "median"),
            avg_geo_distance_km=("geo_distance_km", "mean"),
            median_geo_distance_km=("geo_distance_km", "median"),
        )
        .reset_index()
    )
    distance_by_soc_count = (
        valid_df.groupby("soc_count")
        .agg(
            num_routes=("soc_count", "size"),
            avg_geo_distance_km=("geo_distance_km", "mean"),
            median_geo_distance_km=("geo_distance_km", "median"),
            avg_total_time_day=("total_time_day", "mean"),
        )
        .reset_index()
    )

    node_counter = Counter()
    for route in valid_df["route"]:
        node_counter.update(route)
    top_nodes = pd.DataFrame(
        node_counter.most_common(20),
        columns=["logistic_node", "frequency"],
    )
    top_nodes["node_type"] = top_nodes["logistic_node"].apply(node_type)
    top_nodes["region"] = top_nodes["logistic_node"].map(region_lookup)

    node_type_rows = []
    for route in valid_df["route"]:
        route_len = len(route)
        for pos, node in enumerate(route):
            node_type_rows.append(
                {
                    "logistic_node": node,
                    "node_type": node_type(node),
                    "relative_pos": pos / (route_len - 1) if route_len > 1 else None,
                    "region": region_lookup.get(node, "unknown"),
                }
            )
    node_position_df = pd.DataFrame(node_type_rows)
    node_position_summary = (
        node_position_df.groupby("node_type")["relative_pos"]
        .describe()
        .reset_index()
    )

    processing_vs_travel = pd.DataFrame(
        {
            "time_component": ["processing_time", "travel_time"],
            "avg_seconds": [
                valid_df["total_processing_time"].mean(),
                valid_df["total_travel_time"].mean(),
            ],
            "median_seconds": [
                valid_df["total_processing_time"].median(),
                valid_df["total_travel_time"].median(),
            ],
        }
    )

    node_type_counts = (
        node_position_df["node_type"]
        .value_counts()
        .rename_axis("node_type")
        .reset_index(name="frequency")
    )

    node_time_rows = []
    for _, row in valid_df.iterrows():
        route = row["route"]
        for pos, node in enumerate(route):
            if pos >= len(WAITING_TIME_COLUMNS):
                continue
            waiting_time = row.get(WAITING_TIME_COLUMNS[pos])
            if pd.isna(waiting_time):
                continue
            node_time_rows.append(
                {
                    "logistic_node": node,
                    "node_type": node_type(node),
                    "processing_time_sec": float(waiting_time),
                }
            )
    node_time_df = pd.DataFrame(node_time_rows)
    node_type_processing_summary = (
        node_time_df.groupby("node_type")["processing_time_sec"]
        .describe()
        .reset_index()
    )

    nn_results_path = Path("data/processed/nearest_neighbor_results.csv")
    nn_gap_summary = pd.DataFrame()
    nn_by_route_len = pd.DataFrame()
    nn_by_route_scope = pd.DataFrame()
    nn_by_soc_count = pd.DataFrame()
    nn_analysis = pd.DataFrame()

    if nn_results_path.exists():
        nn_results = pd.read_csv(nn_results_path)
        route_metadata = (
            df[
                [
                    "route_len",
                    "intermediate_count",
                    "route_scope",
                    "soc_count",
                    "valid_for_routing",
                ]
            ]
            .reset_index()
            .rename(columns={"index": "row_id"})
        )
        nn_analysis = nn_results.merge(route_metadata, on="row_id", how="left")
        nn_analysis = nn_analysis[
            (nn_analysis["success"] == True) & (nn_analysis["valid_for_routing"] == True)
        ].copy()

        nn_gap_summary = pd.DataFrame(
            [
                {
                    "method": "nearest_neighbor_fixed_hub",
                    "num_routes": len(nn_analysis),
                    "num_improved_routes": int((nn_analysis["improvement_km"] > 0).sum()),
                    "improved_route_pct": (nn_analysis["improvement_km"] > 0).mean() * 100,
                    "avg_original_distance_km": nn_analysis["original_distance_km"].mean(),
                    "avg_predicted_distance_km": nn_analysis["predicted_distance_km"].mean(),
                    "avg_improvement_km": nn_analysis["improvement_km"].mean(),
                    "avg_improvement_pct": nn_analysis["improvement_pct"].mean(),
                    "max_improvement_km": nn_analysis["improvement_km"].max(),
                    "min_improvement_km": nn_analysis["improvement_km"].min(),
                }
            ]
        )

        nn_by_route_len = (
            nn_analysis.groupby("route_len")
            .agg(
                num_routes=("route_len", "size"),
                improved_route_pct=("improvement_km", lambda s: (s > 0).mean() * 100),
                avg_improvement_km=("improvement_km", "mean"),
                avg_improvement_pct=("improvement_pct", "mean"),
            )
            .reset_index()
        )
        nn_by_route_scope = (
            nn_analysis.groupby("route_scope")
            .agg(
                num_routes=("route_scope", "size"),
                improved_route_pct=("improvement_km", lambda s: (s > 0).mean() * 100),
                avg_improvement_km=("improvement_km", "mean"),
                avg_improvement_pct=("improvement_pct", "mean"),
            )
            .reset_index()
        )
        nn_by_soc_count = (
            nn_analysis.groupby("soc_count")
            .agg(
                num_routes=("soc_count", "size"),
                improved_route_pct=("improvement_km", lambda s: (s > 0).mean() * 100),
                avg_improvement_km=("improvement_km", "mean"),
                avg_improvement_pct=("improvement_pct", "mean"),
            )
            .reset_index()
        )

    outputs = {
        "route_length_distribution.csv": route_len_summary,
        "intermediate_count_distribution.csv": intermediate_summary,
        "route_scope_distribution.csv": scope_summary,
        "region_node_distribution.csv": region_summary,
        "route_validity_summary.csv": validity_summary,
        "time_distance_by_route_len.csv": time_by_route_len,
        "distance_time_by_soc_count.csv": distance_by_soc_count,
        "top_nodes.csv": top_nodes,
        "node_position_summary.csv": node_position_summary,
        "processing_vs_travel.csv": processing_vs_travel,
        "node_type_counts.csv": node_type_counts,
        "node_type_processing_summary.csv": node_type_processing_summary,
        "nn_optimization_gap_summary.csv": nn_gap_summary,
        "nn_optimization_gap_by_route_len.csv": nn_by_route_len,
        "nn_optimization_gap_by_route_scope.csv": nn_by_route_scope,
        "nn_optimization_gap_by_soc_count.csv": nn_by_soc_count,
        "valid_route_distance_describe.csv": valid_df["geo_distance_km"].describe().to_frame("geo_distance_km"),
        "order_amount_describe.csv": df["order_amount"].describe().to_frame("order_amount"),
        "total_time_day_describe.csv": valid_df["total_time_day"].describe().to_frame("total_time_day"),
    }
    for filename, table in outputs.items():
        table.to_csv(OUTPUT_DIR / filename, index=True)

    save_bar(
        route_len_summary.set_index("route_len")["num_routes"],
        "Route length distribution",
        "Route length (# nodes)",
        "Number of routes",
        OUTPUT_DIR / "route_length_distribution.png",
    )
    save_bar(
        scope_summary.set_index("route_scope")["num_routes"],
        "Route scope distribution",
        "Route scope",
        "Number of routes",
        OUTPUT_DIR / "route_scope_distribution.png",
    )
    save_hist(
        valid_df["geo_distance_km"],
        "Original route geographic distance distribution",
        "Distance (km)",
        "Number of routes",
        OUTPUT_DIR / "geo_distance_distribution.png",
    )
    save_hist(
        valid_df["total_time_day"],
        "Total delivery time distribution",
        "Total time (days)",
        "Number of routes",
        OUTPUT_DIR / "total_time_distribution.png",
    )
    save_line(
        time_by_route_len,
        "route_len",
        "avg_total_time_day",
        "Route length vs average total time",
        "Route length (# nodes)",
        "Average total time (days)",
        OUTPUT_DIR / "route_len_vs_total_time.png",
    )
    save_line(
        distance_by_soc_count,
        "soc_count",
        "avg_geo_distance_km",
        "SOC count vs average geographic distance",
        "Number of SOCs",
        "Average distance (km)",
        OUTPUT_DIR / "soc_count_vs_distance.png",
    )
    save_bar(
        top_nodes.set_index("logistic_node")["frequency"].sort_values(),
        "Top 20 most frequent logistics nodes",
        "Logistics node",
        "Frequency",
        OUTPUT_DIR / "top_nodes.png",
    )
    save_bar(
        processing_vs_travel.set_index("time_component")["avg_seconds"],
        "Average processing time vs travel time",
        "Time component",
        "Average seconds",
        OUTPUT_DIR / "processing_vs_travel.png",
    )
    save_bar(
        node_type_counts.set_index("node_type")["frequency"],
        "SOC vs HUB frequency in routes",
        "Node type",
        "Frequency",
        OUTPUT_DIR / "node_type_counts.png",
    )
    save_boxplot(
        node_position_df[node_position_df["node_type"].isin(["SOC", "HUB"])],
        "relative_pos",
        "node_type",
        "Node position in route: SOC vs HUB",
        "Relative position",
        OUTPUT_DIR / "node_position_boxplot.png",
    )
    save_scatter(
        valid_df.sample(min(100000, len(valid_df)), random_state=42),
        "geo_distance_km",
        "total_travel_time",
        "Geographic distance vs travel time",
        "Geographic distance (km)",
        "Travel time (seconds)",
        OUTPUT_DIR / "distance_vs_travel_time.png",
    )
    if not nn_analysis.empty:
        save_hist(
            nn_analysis["improvement_pct"],
            "Nearest Neighbor fixed-hub improvement distribution",
            "Improvement (%)",
            "Number of routes",
            OUTPUT_DIR / "nn_improvement_distribution.png",
            bins=50,
        )
        save_line(
            nn_by_route_len,
            "route_len",
            "avg_improvement_pct",
            "Nearest Neighbor gap by route length",
            "Route length (# nodes)",
            "Average improvement (%)",
            OUTPUT_DIR / "nn_gap_by_route_len.png",
        )
        save_line(
            nn_by_soc_count,
            "soc_count",
            "avg_improvement_pct",
            "Nearest Neighbor gap by SOC count",
            "Number of SOCs",
            "Average improvement (%)",
            OUTPUT_DIR / "nn_gap_by_soc_count.png",
        )

    report_lines = [
        "# Full Dataset EDA Report",
        "",
        "## Data Scope",
        "",
        f"- Total routes: {len(df):,}",
        f"- Valid routes with at least 2 nodes: {len(valid_df):,}",
        f"- Skipped invalid routes: {len(df) - len(valid_df):,}",
        f"- Logistics nodes: {len(loc_df):,}",
        "",
        "## Route Scope",
        "",
        to_markdown_table(scope_summary),
        "",
        "## Route Validity",
        "",
        to_markdown_table(validity_summary),
        "",
        "## Route Length Distribution",
        "",
        to_markdown_table(route_len_summary),
        "",
        "## Region Node Distribution",
        "",
        to_markdown_table(region_summary),
        "",
        "## Top Logistics Nodes",
        "",
        to_markdown_table(top_nodes.head(10)),
        "",
        "## Initial Optimization Gap - Nearest Neighbor",
        "",
        to_markdown_table(nn_gap_summary.round(4)) if not nn_gap_summary.empty else "Nearest Neighbor results not found.",
        "",
        "## Notes",
        "",
        "- EDA is generalized from the original intra-region south prototype.",
        "- Node type is inferred from encoded node prefix: `S` = SOC, `H` = HUB.",
        "- Distance uses Haversine over encoded coordinates.",
        "- Invalid routes with fewer than 2 nodes are excluded from routing-distance EDA.",
    ]
    (OUTPUT_DIR / "eda_full_report.md").write_text("\n".join(report_lines), encoding="utf-8")

    print(f"Saved EDA outputs to {OUTPUT_DIR}")
    print(scope_summary)
    print(route_len_summary)


if __name__ == "__main__":
    main()
