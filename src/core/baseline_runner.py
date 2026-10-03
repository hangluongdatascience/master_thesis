from pathlib import Path
import math
import time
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

    missing_nodes = [node for node in route if node not in location_dict]
    if missing_nodes:
        raise KeyError(f"Nodes not found in location_dict: {missing_nodes}")

    start_node = route[0]
    end_node = route[-1]
    remaining = route[1:-1].copy()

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

    nn_route.append(end_node)

    return nn_route


def evaluate_baseline(route_df, location_dict, method="historical"):
    results = []

    for idx, row in route_df.iterrows():
        if idx % 10000 == 0:
            print(f"Processing row {idx}...")

        row_start = time.perf_counter()
        original_route = row["route"]

        try:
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
                improvement_pct = (improvement_km / original_distance_km) * 100.0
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
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": True,
                    "error_reason": None,
                }
            )
        except Exception as e:
            print(f"ERROR at row {idx}: {e}")
            results.append(
                {
                    "row_id": idx,
                    "method": method,
                    "original_route": original_route,
                    "predicted_route": None,
                    "original_distance_km": None,
                    "predicted_distance_km": None,
                    "improvement_km": None,
                    "improvement_pct": None,
                    "num_nodes": None,
                    "runtime_sec": time.perf_counter() - row_start,
                    "success": False,
                    "error_reason": str(e),
                }
            )

    return pd.DataFrame(results)


def build_summary(results_df):
    if len(results_df) == 0:
        summary = {
            "num_total_routes": 0,
            "num_success_routes": 0,
            "num_failed_routes": 0,
            "num_improved_routes": 0,
            "improved_route_pct": None,
            "avg_original_distance_km": None,
            "avg_predicted_distance_km": None,
            "avg_improvement_km": None,
            "avg_improvement_pct": None,
            "max_improvement_km": None,
            "max_improvement_pct": None,
            "min_improvement_km": None,
            "min_improvement_pct": None,
            "avg_runtime_sec": None,
        }
        return pd.DataFrame([summary])

    if "success" in results_df.columns:
        success_df = results_df[results_df["success"] == True]
        num_failed_routes = int((results_df["success"] == False).sum())
    else:
        success_df = results_df.dropna(
            subset=[
                "original_distance_km",
                "predicted_distance_km",
                "improvement_km",
                "improvement_pct",
            ]
        )
        num_failed_routes = len(results_df) - len(success_df)

    num_success_routes = len(success_df)
    # Treat sub-nanometre Haversine differences as numerical ties.
    improved_df = success_df[success_df["improvement_km"] > 1e-9]
    num_improved_routes = len(improved_df)
    improved_route_pct = (
        (num_improved_routes / num_success_routes) * 100.0
        if num_success_routes > 0
        else None
    )
    avg_runtime_sec = (
        success_df["runtime_sec"].mean()
        if "runtime_sec" in success_df.columns and num_success_routes > 0
        else None
    )

    summary = {
        "num_total_routes": len(results_df),
        "num_success_routes": num_success_routes,
        "num_failed_routes": num_failed_routes,
        "num_improved_routes": num_improved_routes,
        "improved_route_pct": improved_route_pct,
        "avg_original_distance_km": success_df["original_distance_km"].mean(),
        "avg_predicted_distance_km": success_df["predicted_distance_km"].mean(),
        "avg_improvement_km": success_df["improvement_km"].mean(),
        "avg_improvement_pct": success_df["improvement_pct"].mean(),
        "max_improvement_km": success_df["improvement_km"].max(),
        "max_improvement_pct": success_df["improvement_pct"].max(),
        "min_improvement_km": success_df["improvement_km"].min(),
        "min_improvement_pct": success_df["improvement_pct"].min(),
        "avg_runtime_sec": avg_runtime_sec,
    }

    optional_avg_columns = [
        "best_fitness",
        "capacity_penalty",
        "time_penalty",
    ]
    for column in optional_avg_columns:
        if column in success_df.columns:
            summary[f"avg_{column}"] = success_df[column].mean()

    for column in ["structurally_feasible", "operationally_feasible", "feasible"]:
        if column in success_df.columns:
            count = int(success_df[column].fillna(False).astype(bool).sum())
            summary[f"num_{column}_routes"] = count
            summary[f"{column}_pct"] = (
                count / num_success_routes * 100.0
                if num_success_routes > 0
                else None
            )

    return pd.DataFrame([summary])


def save_results(results_df, summary_df, results_path, summary_path):
    results_file = Path(results_path)
    summary_file = Path(summary_path)

    results_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.parent.mkdir(parents=True, exist_ok=True)

    results_df.to_csv(results_file, index=False)
    summary_df.to_csv(summary_file, index=False)
