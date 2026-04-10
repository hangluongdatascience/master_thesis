def get_position_region_sequence(route_nodes: list, region_lookup: dict) -> list:
    if len(route_nodes) < 2:
        return []

    intermediate_nodes = route_nodes[1:-1]
    return [region_lookup[node] for node in intermediate_nodes]


def build_position_candidate_map(
    route_nodes: list,
    all_node_ids: list,
    region_lookup: dict,
    exclude_nodes: set | None = None,
) -> list:
    if exclude_nodes is None:
        exclude_nodes = set()

    position_regions = get_position_region_sequence(route_nodes, region_lookup)

    candidate_map = []
    for region in position_regions:
        candidates = [
            node_id
            for node_id in all_node_ids
            if region_lookup.get(node_id) == region
            and node_id not in exclude_nodes
        ]
        candidate_map.append(candidates)

    return candidate_map