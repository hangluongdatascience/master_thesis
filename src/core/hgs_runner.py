"""Evaluation pipeline for the HGS adaptation."""

from __future__ import annotations

import time

import pandas as pd

from src.core.basic_ga_runner import derive_route_seed
from src.models.hybrid_genetic_search import HybridGeneticSearch
from src.utils.candidate_utils import (
    build_position_candidate_map,
    build_region_candidate_lookup,
)
from src.utils.distance import route_distance
from src.utils.operational_penalty import build_operational_context
from src.utils.route_utils import split_route
from src.utils.solution_feasibility import check_solution_feasibility


def evaluate_hgs(
    route_df,
    location_dict,
    region_lookup,
    hgs_config,
    method_name="hgs_adapted_lc25_lt75",
    time_limit_multiplier=1.10,
):
    all_node_ids = list(location_dict.keys())
    region_candidate_lookup = build_region_candidate_lookup(
        all_node_ids, region_lookup
    )
    hgs = HybridGeneticSearch(location_dict=location_dict, **hgs_config)
    experiment_seed = hgs_config.get("random_seed")
    results = []

    for idx, row in route_df.iterrows():
        row_start = time.perf_counter()
        route_seed = None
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
            route_seed = derive_route_seed(experiment_seed, idx)
            hgs.set_random_seed(route_seed)
            original_distance_km = route_distance(original_route, location_dict)
            result = hgs.run(
                hub_start=hub_start,
                hub_end=hub_end,
                position_candidate_map=position_candidate_map,
                operational_context=build_operational_context(
                    row, time_limit_multiplier=time_limit_multiplier
                ),
                direct_route_distance=(
                    original_distance_km if len(original_route) == 2 else None
                ),
            )
            feasibility = check_solution_feasibility(
                original_route=original_route,
                predicted_route=result.best_route,
                position_candidate_map=position_candidate_map,
                location_dict=location_dict,
                predicted_distance_km=result.best_distance,
                capacity_penalty=result.best_capacity_penalty,
                time_penalty=result.best_time_penalty,
                best_fitness=result.best_fitness,
                lambda_capacity=hgs.lambda_capacity,
                lambda_time=hgs.lambda_time,
            )
            improvement_km = original_distance_km - result.best_distance
            improvement_pct = (
                improvement_km / original_distance_km * 100.0
                if original_distance_km > 0
                else None
            )
            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "experiment_seed": experiment_seed,
                    "route_seed": route_seed,
                    "original_route": original_route,
                    "predicted_route": result.best_route,
                    "original_distance_km": original_distance_km,
                    "predicted_distance_km": result.best_distance,
                    "best_fitness": result.best_fitness,
                    "capacity_penalty": result.best_capacity_penalty,
                    "time_penalty": result.best_time_penalty,
                    "improvement_km": improvement_km,
                    "improvement_pct": improvement_pct,
                    "num_nodes": len(result.best_route),
                    "num_objective_evaluations": result.num_objective_evaluations,
                    "final_search_lambda_capacity": (
                        result.final_search_lambda_capacity
                    ),
                    "final_search_lambda_time": result.final_search_lambda_time,
                    "final_population_diversity": result.history_diversity[-1],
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
        except Exception as exc:
            results.append(
                {
                    "row_id": idx,
                    "method": method_name,
                    "experiment_seed": experiment_seed,
                    "route_seed": route_seed,
                    "original_route": row["route"],
                    "predicted_route": None,
                    "success": False,
                    "structurally_feasible": False,
                    "operationally_feasible": False,
                    "feasible": False,
                    "structural_violations": "evaluation_error",
                    "operational_violations": "evaluation_error",
                    "runtime_sec": time.perf_counter() - row_start,
                    "error_reason": str(exc),
                }
            )
    return pd.DataFrame(results)
