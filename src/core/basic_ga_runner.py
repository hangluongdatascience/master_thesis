import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import pandas as pd

from src.models.basic_ga import GeneticAlgorithm
from src.utils.distance import route_distance
from src.utils.route_utils import split_route
from src.utils.candidate_utils import (
    build_position_candidate_map,
    get_position_region_sequence,
)


def evaluate_ga(route_df, location_dict, region_lookup, ga_config):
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
        try:
            original_route = row["route"]

            hub_start, intermediate_nodes, hub_end = split_route(original_route)

            position_regions = get_position_region_sequence(
                original_route,
                region_lookup,
            )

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
                    "method": "ga",
                    "original_route": original_route,
                    "predicted_route": predicted_route,
                    "original_distance_km": original_distance_km,
                    "predicted_distance_km": predicted_distance_km,
                    "improvement_km": improvement_km,
                    "improvement_pct": improvement_pct,
                    "num_nodes": len(predicted_route) if predicted_route else None,
                }
            )

        except Exception as e:
            print(f"ERROR at row {idx}: {e}")
            results.append(
                {
                    "row_id": idx,
                    "method": "ga",
                    "original_route": row["route"],
                    "predicted_route": None,
                    "original_distance_km": None,
                    "predicted_distance_km": None,
                    "improvement_km": None,
                    "improvement_pct": None,
                    "num_nodes": None,
                }
            )

    return pd.DataFrame(results)