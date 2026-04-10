from pathlib import Path
import math
import pandas as pd


def historical_replay(route):
    if not isinstance(route, list):
        raise ValueError("route must be a list")
    return route.copy()


def haversine(coord1, coord2):
    lat1, lon1 = coord1
    lat2, lon2 = coord2

    r = 6371  # km

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )

    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def route_distance(route, location_dict):
    if not isinstance(route, list):
        raise ValueError("route must be a list")

    if len(route) < 2:
        return 0.0

    total_distance = 0.0

    for i in range(len(route) - 1):
        node_a = route[i]
        node_b = route[i + 1]

        if node_a not in location_dict:
            raise KeyError(f"Node not found in location_dict: {node_a}")
        if node_b not in location_dict:
            raise KeyError(f"Node not found in location_dict: {node_b}")

        coord_a = location_dict[node_a]
        coord_b = location_dict[node_b]

        total_distance += haversine(coord_a, coord_b)

    return total_distance


def nearest_neighbor_route(route, location_dict):
    if not isinstance(route, list):
        raise ValueError("route must be a list")

    if len(route) <= 2:
        return route.copy()

    valid_nodes = [node for node in route if node in location_dict]

    if len(valid_nodes) <= 2:
        return valid_nodes.copy()

    start_node = valid_nodes[0]
    remaining = valid_nodes[1:]
    nn_route = [start_node]
    current_node = start_node

    while remaining:
        next_node = min(
            remaining,
            key=lambda node: haversine(location_dict[current_node], location_dict[node]),
        )
        nn_route.append(next_node)
        remaining.remove(next_node)
        current_node = next_node

    return nn_route


def evaluate_baseline(route_df, location_dict, method="historical"):
    results = []

    for idx, row in route_df.iterrows():
        if idx % 10000 == 0:
            print(f"Processing row {idx}...")

        original_route = row["route"]

        if method == "historical":
            predicted_route = historical_replay(original_route)
        elif method == "nearest_neighbor":
            predicted_route = nearest_neighbor_route(original_route, location_dict)
        else:
            raise ValueError(f"Unsupported method: {method}")

        original_distance_km = route_distance(original_route, location_dict)
        predicted_distance_km = route_distance(predicted_route, location_dict)

        improvement_km = original_distance_km - predicted_distance_km

        if original_distance_km > 0:
            improvement_pct = improvement_km / original_distance_km
        else:
            improvement_pct = 0.0

        results.append(
            {
                "row_id": idx,
                "method": method,
                "original_route": original_route,
                "predicted_route": predicted_route,
                "original_distance_km": original_distance_km,
                "predicted_distance_km": predicted_distance_km,
                "improvement_km": improvement_km,
                "improvement_pct": improvement_pct,
                "num_nodes": len(predicted_route),
            }
        )

    return pd.DataFrame(results)


def build_summary(results_df):
    if len(results_df) == 0:
        return pd.DataFrame(
            [
                {
                    "num_routes": 0,
                    "avg_original_distance_km": None,
                    "avg_predicted_distance_km": None,
                    "avg_improvement_km": None,
                    "avg_improvement_pct": None,
                }
            ]
        )

    return pd.DataFrame(
        [
            {
                "num_routes": len(results_df),
                "avg_original_distance_km": results_df["original_distance_km"].mean(),
                "avg_predicted_distance_km": results_df["predicted_distance_km"].mean(),
                "avg_improvement_km": results_df["improvement_km"].mean(),
                "avg_improvement_pct": results_df["improvement_pct"].mean(),
            }
        ]
    )


def save_results(results_df, summary_df, results_path, summary_path):
    results_file = Path(results_path)
    summary_file = Path(summary_path)

    results_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.parent.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(results_file, index=False)
    summary_df.to_csv(summary_file, index=False)