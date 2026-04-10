def split_route(route: list) -> tuple:
    if not isinstance(route, list):
        raise ValueError("route must be a list")

    if len(route) < 2:
        raise ValueError("route must contain at least 2 nodes")

    hub_start = route[0]
    hub_end = route[-1]
    intermediate_nodes = route[1:-1]

    return hub_start, intermediate_nodes, hub_end


def build_full_route(hub_start: str, intermediate_nodes: list, hub_end: str) -> list:
    return [hub_start] + intermediate_nodes + [hub_end]