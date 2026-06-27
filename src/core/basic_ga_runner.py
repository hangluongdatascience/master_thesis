import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import pandas as pd

from src.models.basic_ga import GeneticAlgorithm
from src.utils.distance import route_distance
from src.utils.route_utils import split_route
from src.utils.candidate_utils import (
    build_position_candidate_map,
)
from src.utils.operational_penalty import build_operational_context


def evaluate_ga(
    route_df,
    location_dict,
    region_lookup,
    ga_config,
    method_name="ga_distance_only",
    time_limit_multiplier=1.10,
):
    """
    Run Genetic Algorithm for all routes
    """

    all_node_ids = list(location_dict.keys())

    ga = GeneticAlgorithm(
        location_dict=location_dict,
        **ga_config,
    )

    results = []

    for idx, row in route_df.iterrows():
        row_start = time.perf_counter()
        try:
            original_route = row["route"]

            hub_start, _, hub_end = split_route(original_route)

            position_candidate_map = build_position_candidate_map(
                route_nodes=original_route,
                all_node_ids=all_node_ids,
                region_lookup=region_lookup,
                exclude_nodes={hub_start, hub_end},
            )

            result = ga.run(
                hub_start=hub_start,
                hub_end=hub_end,
                position_candidate_map=position_candidate_map,
                operational_context=build_operational_context(
                    row,
                    time_limit_multiplier=time_limit_multiplier,
                ),
            )

            predicted_route = result.best_route

            # distance
            original_distance_km = route_distance(original_route, location_dict)
            predicted_distance_km = result.best_distance

            # improvement
            improvement_km = None
            improvement_pct = None

            if original_distance_km is not None and predicted_distance_km is not None:
                improvement_km = original_distance_km - predicted_distance_km

                if original_distance_km > 0:
                    improvement_pct = (
                        improvement_km / original_distance_km
                    ) * 100.0

            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "original_route": original_route,
                    "predicted_route": predicted_route,
                    "original_distance_km": original_distance_km,
                    "predicted_distance_km": predicted_distance_km,
                    "best_fitness": result.best_fitness,
                    "capacity_penalty": result.best_capacity_penalty,
                    "time_penalty": result.best_time_penalty,
                    "improvement_km": improvement_km,
                    "improvement_pct": improvement_pct,
                    "num_nodes": len(predicted_route) if predicted_route else None,
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": True,
                    "error_reason": None,
                }
            )

        except Exception as e:
            error_reason = str(e)
            print(f"ERROR at row {idx}: {e}")
            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "original_route": row["route"],
                    "predicted_route": None,
                    "original_distance_km": None,
                    "predicted_distance_km": None,
                    "best_fitness": None,
                    "capacity_penalty": None,
                    "time_penalty": None,
                    "improvement_km": None,
                    "improvement_pct": None,
                    "num_nodes": None,
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": False,
                    "error_reason": error_reason,
                }
            )

    return pd.DataFrame(results)
