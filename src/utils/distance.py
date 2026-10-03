import math

import numpy as np


def haversine(coord1, coord2):
    lat1, lon1 = coord1
    lat2, lon2 = coord2

    R = 6371  # Earth radius in km

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)

    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )

    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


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


def build_distance_matrix(location_dict: dict) -> tuple[dict, np.ndarray]:
    """Build a dense Haversine matrix for the small, fixed logistics-node set."""
    node_ids = list(location_dict)
    node_index = {node_id: position for position, node_id in enumerate(node_ids)}
    coordinates = np.asarray([location_dict[node_id] for node_id in node_ids], dtype=float)
    latitudes = np.radians(coordinates[:, 0])
    longitudes = np.radians(coordinates[:, 1])

    delta_latitudes = latitudes[:, None] - latitudes[None, :]
    delta_longitudes = longitudes[:, None] - longitudes[None, :]
    haversine_a = (
        np.sin(delta_latitudes / 2.0) ** 2
        + np.cos(latitudes[:, None])
        * np.cos(latitudes[None, :])
        * np.sin(delta_longitudes / 2.0) ** 2
    )
    haversine_a = np.clip(haversine_a, 0.0, 1.0)
    matrix = 2.0 * 6371.0 * np.arctan2(
        np.sqrt(haversine_a),
        np.sqrt(1.0 - haversine_a),
    )
    return node_index, matrix
