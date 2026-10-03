"""Summarize the main GA by route groups over the common ten seeds."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd


STABILITY_PATH = Path(
    "data/processed/ga_multiseed_full/"
    "ga_capacity_time_lc25_lt75_analysis_10seeds/route_stability_summary.csv"
)
ROUTE_CONTEXT_PATH = Path("data/processed/candidate_nearest_neighbor_full/results.csv")
RAW_ROUTES_PATH = Path("data/raw/df_raw_encoded.csv")
LOCATIONS_PATH = Path("data/raw/df_location_encoded.csv")
OUTPUT_DIR = Path("data/processed/analysis/ga_main_subgroups_10seeds")
NUM_SEEDS = 10
DISTANCE_TOLERANCE_KM = 1e-9


def parse_route(value: str) -> list[str]:
    route = ast.literal_eval(value)
    return [str(node).strip() for node in route if str(node).strip()]


def route_scope(route: list[str], region_lookup: dict[str, str]) -> str:
    regions = {region_lookup.get(node) for node in route}
    if None in regions or not regions:
        return "unknown"
    if len(regions) > 1:
        return "inter_region"
    return f"intra_{next(iter(regions))}"


def summarize(frame: pd.DataFrame, group_column: str) -> pd.DataFrame:
    grouped = frame.groupby(group_column, observed=True, dropna=False)
    result = grouped.agg(
        num_routes=("row_id", "size"),
        mean_original_distance_km=("original_distance_km", "mean"),
        mean_improvement_km=("mean_improvement_km", "mean"),
        mean_improvement_pct=("mean_improvement_pct", "mean"),
        mean_capacity_penalty=("mean_capacity_penalty", "mean"),
        mean_time_penalty=("mean_time_penalty", "mean"),
        mean_operationally_feasible_seed_pct=(
            "operationally_feasible_seed_pct",
            "mean",
        ),
        improved_all_routes=("improved_all", "sum"),
        worse_all_routes=("worse_all", "sum"),
    ).reset_index()
    result["improved_all_pct"] = (
        result["improved_all_routes"] / result["num_routes"] * 100.0
    )
    result["worse_all_pct"] = (
        result["worse_all_routes"] / result["num_routes"] * 100.0
    )
    return result


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    stability = pd.read_csv(STABILITY_PATH)
    context = pd.read_csv(
        ROUTE_CONTEXT_PATH,
        usecols=["row_id", "original_distance_km"],
    )
    raw = pd.read_csv(RAW_ROUTES_PATH, usecols=["route", "order_amount"])
    raw["row_id"] = raw.index
    raw["parsed_route"] = raw["route"].map(parse_route)
    raw = raw.loc[raw["parsed_route"].map(len) >= 2, [
        "row_id",
        "parsed_route",
        "order_amount",
    ]]

    locations = pd.read_csv(LOCATIONS_PATH, usecols=["logistic_node", "region"])
    region_lookup = dict(zip(locations["logistic_node"], locations["region"]))
    raw["route_scope"] = raw["parsed_route"].map(
        lambda route: route_scope(route, region_lookup)
    )

    frame = stability.merge(context, on="row_id", validate="one_to_one")
    frame = frame.merge(raw, on="row_id", validate="one_to_one")
    if len(frame) != 919_366:
        raise ValueError(f"Expected 919366 routes, found {len(frame)}")

    frame["mean_improvement_km"] = (
        frame["original_distance_km"] - frame["mean_predicted_distance_km"]
    )
    frame["operationally_feasible_seed_pct"] = (
        frame["operationally_feasible_seed_count"] / NUM_SEEDS * 100.0
    )
    frame["improved_all"] = frame["improved_seed_count"] == NUM_SEEDS
    frame["worse_all"] = frame["worse_seed_count"] == NUM_SEEDS
    frame["distance_quartile"] = pd.qcut(
        frame["original_distance_km"],
        4,
        labels=["Q1", "Q2", "Q3", "Q4"],
        duplicates="raise",
    )
    frame["order_group"] = pd.cut(
        frame["order_amount"],
        bins=[0, 2, 7, 36, np.inf],
        labels=["1–2", "3–7", "8–36", ">36"],
        include_lowest=True,
    )
    if frame["order_group"].isna().any():
        raise ValueError("Some valid routes have no order group")

    outputs = {
        "group_route_scope_10seeds.csv": summarize(frame, "route_scope"),
        "group_distance_q_10seeds.csv": summarize(frame, "distance_quartile"),
        "group_order_group_10seeds.csv": summarize(frame, "order_group"),
    }
    for filename, result in outputs.items():
        result.to_csv(OUTPUT_DIR / filename, index=False)
        print(f"\n{filename}\n{result.to_string(index=False)}")

    manifest = {
        "num_routes": len(frame),
        "experiment_seeds": list(range(42, 52)),
        "num_seeds": NUM_SEEDS,
        "distance_tolerance_km": DISTANCE_TOLERANCE_KM,
        "definitions": {
            "improved_all": "improved by more than tolerance in all ten seeds",
            "worse_all": "worse by more than tolerance in all ten seeds",
            "group_means": "mean of per-route statistics aggregated over ten seeds",
        },
        "sources": {
            "stability": str(STABILITY_PATH),
            "route_context": str(ROUTE_CONTEXT_PATH),
            "raw_routes": str(RAW_ROUTES_PATH),
            "locations": str(LOCATIONS_PATH),
        },
    }
    (OUTPUT_DIR / "analysis_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
