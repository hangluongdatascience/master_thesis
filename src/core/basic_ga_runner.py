import sys
import time
import hashlib
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

import pandas as pd

from src.models.basic_ga import GeneticAlgorithm
from src.utils.distance import route_distance
from src.utils.route_utils import split_route
from src.utils.candidate_utils import (
    build_region_candidate_lookup,
    build_position_candidate_map,
)
from src.utils.operational_penalty import build_operational_context
from src.utils.solution_feasibility import check_solution_feasibility


def derive_route_seed(experiment_seed, row_id):
    """Derive a stable per-route seed, independent of worker/chunk assignment."""
    payload = f"{experiment_seed}:{row_id}".encode("utf-8")
    return int.from_bytes(hashlib.blake2s(payload, digest_size=4).digest(), "big")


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
    region_candidate_lookup = build_region_candidate_lookup(
        all_node_ids,
        region_lookup,
    )

    ga = GeneticAlgorithm(
        location_dict=location_dict,
        **ga_config,
    )
    experiment_seed = ga_config.get("random_seed")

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
                region_candidate_lookup=region_candidate_lookup,
            )

            route_seed = derive_route_seed(experiment_seed, idx)
            ga.set_random_seed(route_seed)

            original_distance_km = route_distance(original_route, location_dict)

            result = ga.run(
                hub_start=hub_start,
                hub_end=hub_end,
                position_candidate_map=position_candidate_map,
                operational_context=build_operational_context(
                    row,
                    time_limit_multiplier=time_limit_multiplier,
                ),
                direct_route_distance=(
                    original_distance_km
                    if len(original_route) == 2
                    else None
                ),
            )

            predicted_route = result.best_route

            feasibility = check_solution_feasibility(
                original_route=original_route,
                predicted_route=predicted_route,
                position_candidate_map=position_candidate_map,
                location_dict=location_dict,
                predicted_distance_km=result.best_distance,
                capacity_penalty=result.best_capacity_penalty,
                time_penalty=result.best_time_penalty,
                best_fitness=result.best_fitness,
                lambda_capacity=ga.lambda_capacity,
                lambda_time=ga.lambda_time,
            )

            # Direct two-node routes have no decision variable. Their predicted
            # distance is the historical distance by construction; the
            # independent validator below still recalculates it for auditing.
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
                    "experiment_seed": experiment_seed,
                    "route_seed": route_seed,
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
                    "structurally_feasible": feasibility.structurally_feasible,
                    "operationally_feasible": feasibility.operationally_feasible,
                    "feasible": feasibility.feasible,
                    "structural_violations": ";".join(feasibility.structural_violations),
                    "operational_violations": ";".join(feasibility.operational_violations),
                    "recalculated_distance_km": feasibility.recalculated_distance_km,
                    "distance_abs_error_km": feasibility.distance_abs_error_km,
                    "recalculated_fitness": feasibility.recalculated_fitness,
                    "fitness_abs_error": feasibility.fitness_abs_error,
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
                    "experiment_seed": experiment_seed,
                    "route_seed": locals().get("route_seed"),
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
                    "error_reason": error_reason,
                }
            )

    return pd.DataFrame(results)
