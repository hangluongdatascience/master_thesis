import time

import numpy as np
import pandas as pd

from src.models.basic_ga import GeneticAlgorithm
from src.utils.candidate_utils import (
    build_position_candidate_map,
    build_region_candidate_lookup,
)
from src.utils.operational_penalty import build_operational_context
from src.utils.route_utils import split_route
from src.utils.solution_feasibility import check_solution_feasibility


def candidate_nearest_neighbor_route(
    hub_start,
    hub_end,
    position_candidate_map,
    location_dict,
    node_index=None,
    distance_matrix=None,
    trace=None,
):
    """Build a deterministic route using the nearest allowed node per position."""
    selected = []
    used = set()
    current = hub_start

    for position, candidates in enumerate(position_candidate_map):
        if not candidates:
            raise ValueError(f"No candidates available for position {position}")

        available = [candidate for candidate in candidates if candidate not in used]
        if not available:
            available = list(candidates)

        if node_index is not None and distance_matrix is not None:
            current_index = node_index[current]
            candidate_indices = np.fromiter(
                (node_index[candidate] for candidate in available),
                dtype=np.int64,
                count=len(available),
            )
            distances = distance_matrix[current_index, candidate_indices]
            chosen = available[int(np.argmin(distances))]
        else:
            evaluator = GeneticAlgorithm(location_dict=location_dict)
            chosen = min(
                available,
                key=lambda candidate: evaluator.evaluate([], current, candidate),
            )

        if trace is not None:
            trace(position, current, available, chosen)
        selected.append(chosen)
        used.add(chosen)
        current = chosen

    return [hub_start, *selected, hub_end]


def evaluate_candidate_nearest_neighbor(
    route_df,
    location_dict,
    region_lookup,
    objective_config,
    method_name="candidate_nearest_neighbor_lc25_lt75",
    time_limit_multiplier=1.10,
):
    """Evaluate a same-candidate-space deterministic nearest-neighbor baseline."""
    all_node_ids = list(location_dict)
    region_candidate_lookup = build_region_candidate_lookup(
        all_node_ids,
        region_lookup,
    )
    evaluator = GeneticAlgorithm(location_dict=location_dict, **objective_config)
    results = []

    for idx, row in route_df.iterrows():
        row_start = time.perf_counter()
        position_candidate_map = None
        try:
            original_route = row["route"]
            hub_start, _, hub_end = split_route(original_route)
            position_candidate_map = build_position_candidate_map(
                route_nodes=original_route,
                all_node_ids=all_node_ids,
                region_lookup=region_lookup,
                exclude_nodes={hub_start, hub_end},
                region_candidate_lookup=region_candidate_lookup,
            )
            operational_context = build_operational_context(
                row,
                time_limit_multiplier=time_limit_multiplier,
            )
            original_distance_km = evaluator.evaluate(
                original_route[1:-1],
                hub_start,
                hub_end,
            )
            if len(original_route) == 2:
                predicted_route = list(original_route)
                predicted_metrics = evaluator.evaluate_components(
                    [],
                    hub_start,
                    hub_end,
                    operational_context=operational_context,
                    distance_override=original_distance_km,
                )
            else:
                predicted_route = candidate_nearest_neighbor_route(
                    hub_start=hub_start,
                    hub_end=hub_end,
                    position_candidate_map=position_candidate_map,
                    location_dict=location_dict,
                    node_index=evaluator.node_index,
                    distance_matrix=evaluator.distance_matrix,
                )
                predicted_metrics = evaluator.evaluate_components(
                    predicted_route[1:-1],
                    hub_start,
                    hub_end,
                    operational_context=operational_context,
                )
            predicted_distance_km = predicted_metrics["distance"]
            improvement_km = original_distance_km - predicted_distance_km
            improvement_pct = (
                improvement_km / original_distance_km * 100.0
                if original_distance_km > 0
                else None
            )
            feasibility = check_solution_feasibility(
                original_route=original_route,
                predicted_route=predicted_route,
                position_candidate_map=position_candidate_map,
                location_dict=location_dict,
                predicted_distance_km=predicted_distance_km,
                capacity_penalty=predicted_metrics["capacity_penalty"],
                time_penalty=predicted_metrics["time_penalty"],
                best_fitness=predicted_metrics["fitness"],
                lambda_capacity=evaluator.lambda_capacity,
                lambda_time=evaluator.lambda_time,
            )

            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "experiment_seed": None,
                    "route_seed": None,
                    "original_route": original_route,
                    "predicted_route": predicted_route,
                    "original_distance_km": original_distance_km,
                    "predicted_distance_km": predicted_distance_km,
                    "best_fitness": predicted_metrics["fitness"],
                    "capacity_penalty": predicted_metrics["capacity_penalty"],
                    "time_penalty": predicted_metrics["time_penalty"],
                    "improvement_km": improvement_km,
                    "improvement_pct": improvement_pct,
                    "num_nodes": len(predicted_route),
                    "structurally_feasible": feasibility.structurally_feasible,
                    "operationally_feasible": feasibility.operationally_feasible,
                    "feasible": feasibility.feasible,
                    "structural_violations": ";".join(
                        feasibility.structural_violations
                    ),
                    "operational_violations": ";".join(
                        feasibility.operational_violations
                    ),
                    "recalculated_distance_km": feasibility.recalculated_distance_km,
                    "distance_abs_error_km": feasibility.distance_abs_error_km,
                    "recalculated_fitness": feasibility.recalculated_fitness,
                    "fitness_abs_error": feasibility.fitness_abs_error,
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": True,
                    "error_reason": None,
                }
            )
        except Exception as error:
            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "experiment_seed": None,
                    "route_seed": None,
                    "original_route": row.get("route"),
                    "predicted_route": None,
                    "original_distance_km": None,
                    "predicted_distance_km": None,
                    "best_fitness": None,
                    "capacity_penalty": None,
                    "time_penalty": None,
                    "improvement_km": None,
                    "improvement_pct": None,
                    "num_nodes": None,
                    "structurally_feasible": False,
                    "operationally_feasible": False,
                    "feasible": False,
                    "structural_violations": "evaluation_error",
                    "operational_violations": "evaluation_error",
                    "recalculated_distance_km": None,
                    "distance_abs_error_km": None,
                    "recalculated_fitness": None,
                    "fitness_abs_error": None,
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": False,
                    "error_reason": str(error),
                }
            )

    return pd.DataFrame(results)
