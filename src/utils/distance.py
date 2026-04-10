import math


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