from __future__ import annotations

import math
from dataclasses import dataclass

from src.utils.distance import route_distance


@dataclass(frozen=True)
class FeasibilityResult:
    structurally_feasible: bool
    operationally_feasible: bool
    feasible: bool
    structural_violations: tuple[str, ...]
    operational_violations: tuple[str, ...]
    recalculated_distance_km: float | None
    distance_abs_error_km: float | None
    recalculated_fitness: float | None
    fitness_abs_error: float | None


def check_solution_feasibility(
    original_route: list,
    predicted_route: list,
    position_candidate_map: list,
    location_dict: dict,
    predicted_distance_km: float | None,
    capacity_penalty: float | None,
    time_penalty: float | None,
    best_fitness: float | None = None,
    lambda_capacity: float = 0.0,
    lambda_time: float = 0.0,
    distance_tolerance_km: float = 1e-8,
    penalty_tolerance: float = 1e-12,
) -> FeasibilityResult:
    """Independently audit structural validity and soft operational violations."""
    structural = []
    operational = []
    recalculated_distance = None
    distance_abs_error = None
    recalculated_fitness = None
    fitness_abs_error = None

    if not isinstance(original_route, list) or len(original_route) < 2:
        structural.append("invalid_original_route")

    if not isinstance(predicted_route, list) or len(predicted_route) < 2:
        structural.append("invalid_predicted_route")
    else:
        if isinstance(original_route, list) and len(original_route) >= 2:
            if predicted_route[0] != original_route[0]:
                structural.append("start_hub_changed")
            if predicted_route[-1] != original_route[-1]:
                structural.append("end_hub_changed")
            if len(predicted_route) != len(original_route):
                structural.append("route_length_changed")

        intermediate = predicted_route[1:-1]
        if len(intermediate) != len(position_candidate_map):
            structural.append("candidate_map_length_mismatch")
        else:
            for position, (node, candidates) in enumerate(
                zip(intermediate, position_candidate_map)
            ):
                if node not in candidates:
                    structural.append(f"node_outside_candidates_at_{position}")

        missing_nodes = [node for node in predicted_route if node not in location_dict]
        if missing_nodes:
            structural.append("unknown_node")

        if len(intermediate) != len(set(intermediate)):
            structural.append("duplicate_intermediate_node")

        numeric_values = [predicted_distance_km, capacity_penalty, time_penalty]
        if any(value is None or not math.isfinite(float(value)) for value in numeric_values):
            structural.append("non_finite_metric")

        if not missing_nodes:
            recalculated_distance = route_distance(predicted_route, location_dict)
            if predicted_distance_km is not None and math.isfinite(float(predicted_distance_km)):
                distance_abs_error = abs(
                    recalculated_distance - float(predicted_distance_km)
                )
                if distance_abs_error > distance_tolerance_km:
                    structural.append("distance_mismatch")

        if all(
            value is not None and math.isfinite(float(value))
            for value in [predicted_distance_km, capacity_penalty, time_penalty]
        ):
            recalculated_fitness = (
                float(predicted_distance_km)
                + lambda_capacity * float(capacity_penalty)
                + lambda_time * float(time_penalty)
            )
            if best_fitness is None or not math.isfinite(float(best_fitness)):
                structural.append("non_finite_fitness")
            else:
                fitness_abs_error = abs(recalculated_fitness - float(best_fitness))
                if fitness_abs_error > distance_tolerance_km:
                    structural.append("fitness_mismatch")

    if capacity_penalty is None or not math.isfinite(float(capacity_penalty)):
        operational.append("capacity_penalty_unavailable")
    elif float(capacity_penalty) > penalty_tolerance:
        operational.append("capacity_limit_exceeded")

    if time_penalty is None or not math.isfinite(float(time_penalty)):
        operational.append("time_penalty_unavailable")
    elif float(time_penalty) > penalty_tolerance:
        operational.append("time_limit_exceeded")

    structural_tuple = tuple(dict.fromkeys(structural))
    operational_tuple = tuple(dict.fromkeys(operational))
    structurally_feasible = not structural_tuple
    operationally_feasible = not operational_tuple

    return FeasibilityResult(
        structurally_feasible=structurally_feasible,
        operationally_feasible=operationally_feasible,
        feasible=structurally_feasible and operationally_feasible,
        structural_violations=structural_tuple,
        operational_violations=operational_tuple,
        recalculated_distance_km=recalculated_distance,
        distance_abs_error_km=distance_abs_error,
        recalculated_fitness=recalculated_fitness,
        fitness_abs_error=fitness_abs_error,
    )
