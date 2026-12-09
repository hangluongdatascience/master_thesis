"""Compare route-specific time limits and a shared P95 limit on paired GA runs."""

import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.core.basic_ga_runner import evaluate_ga
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.models.basic_ga import GeneticAlgorithm
from src.utils.operational_penalty import (
    TRAVEL_TIME_COLUMNS,
    WAITING_TIME_COLUMNS,
    build_operational_context,
    estimate_operational_lookups,
)
from src.utils.route_filter import filter_valid_routes


def main():
    routes = load_routes("data/raw/df_raw_encoded.csv")
    locations = load_locations("data/raw/df_location_encoded.csv")
    location_dict = build_location_dict(locations)
    region_lookup = build_region_lookup(locations)
    valid = filter_valid_routes(routes)
    historical = valid[WAITING_TIME_COLUMNS + TRAVEL_TIME_COLUMNS].sum(axis=1, min_count=1)
    positive = historical[historical > 0]
    shared_limit = positive.quantile(.95)
    sample = valid.loc[positive.index].sample(n=400, random_state=42).sort_index()
    print(f"Shared P95: {shared_limit / 86400:.4f} days, sample: {len(sample)}", flush=True)
    lookups = estimate_operational_lookups(routes, location_dict)
    print("Full-data operational lookups ready", flush=True)
    base_ga = dict(
        population_size=20, generations=10, crossover_rate=.9, mutation_rate=.1,
        elitism_size=2, tournament_size=3, lambda_capacity=25, lambda_time=75,
        **lookups,
    )
    time_model = GeneticAlgorithm(location_dict=location_dict, **base_ga)
    rows = []

    def shared_context(row, time_limit_multiplier):
        context = build_operational_context(row, time_limit_multiplier)
        context["time_limit_sec"] = shared_limit
        return context

    for seed in (42, 43, 44):
        config = {**base_ga, "random_seed": seed}
        for tolerance in (0, 5, 10, 15, 20, None):
            name = "shared_p95" if tolerance is None else f"historical_{tolerance:02}"
            context_builder = shared_context if tolerance is None else build_operational_context
            multiplier = 1 if tolerance is None else 1 + tolerance / 100
            with patch("src.core.basic_ga_runner.build_operational_context", context_builder):
                result = evaluate_ga(sample, location_dict, region_lookup, config, name, multiplier)
            if len(result) != len(sample) or not result.success.all():
                raise RuntimeError(f"Incomplete run for {name}, seed {seed}")
            result["historical_sec"] = result.row_id.map(historical)
            result["estimated_sec"] = result.predicted_route.map(time_model._route_time_sec)
            result["time_change_pct"] = 100 * (result.estimated_sec / result.historical_sec - 1)
            rows.append(result)
            print(f"Finished {name}, seed {seed}", flush=True)

    detail = pd.concat(rows, ignore_index=True)
    detail.to_csv("logs/time_tolerance_pilot_routes.csv", index=False)
    summary = detail.groupby("method").agg(
        evaluations=("row_id", "size"),
        distance_gain_pct=("improvement_pct", "mean"),
        median_time_change_pct=("time_change_pct", "median"),
        p90_time_change_pct=("time_change_pct", lambda x: x.quantile(.90)),
        slower_over_10_pct=("time_change_pct", lambda x: 100 * x.gt(10 + 1e-9).mean()),
        slower_over_20_pct=("time_change_pct", lambda x: 100 * x.gt(20 + 1e-9).mean()),
        penalized_time_pct=("time_penalty", lambda x: 100 * x.gt(0).mean()),
    )
    summary.to_csv("logs/time_tolerance_pilot_summary.csv")
    print(summary.round(3).to_string())
    shared = detail.loc[detail.method.eq("shared_p95")]
    print("Shared-threshold cases:", {
        "acceptable_by_shared_but_over_10pct_slower": int(
            (shared.estimated_sec.le(shared_limit) & shared.time_change_pct.gt(10 + 1e-9)).sum()
        ),
        "faster_but_above_shared_limit": int(
            (shared.estimated_sec.gt(shared_limit) & shared.time_change_pct.lt(0)).sum()
        ),
    })


if __name__ == "__main__":
    main()
