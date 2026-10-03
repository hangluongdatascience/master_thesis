def get_position_region_sequence(route_nodes: list, region_lookup: dict) -> list:
    if len(route_nodes) < 2:
        return []

    intermediate_nodes = route_nodes[1:-1]
    return [region_lookup[node] for node in intermediate_nodes]


def build_region_candidate_lookup(all_node_ids: list, region_lookup: dict) -> dict:
    """Index candidates by region once instead of scanning every node per route."""
    candidates_by_region = {}
    for node_id in all_node_ids:
        region = region_lookup.get(node_id)
        candidates_by_region.setdefault(region, []).append(node_id)
    return candidates_by_region


def build_position_candidate_map(
    route_nodes: list,
    all_node_ids: list,
    region_lookup: dict,
    exclude_nodes: set | None = None,
    region_candidate_lookup: dict | None = None,
) -> list:
    if exclude_nodes is None:
        exclude_nodes = set()

    position_regions = get_position_region_sequence(route_nodes, region_lookup)

    if region_candidate_lookup is None:
        region_candidate_lookup = build_region_candidate_lookup(
            all_node_ids,
            region_lookup,
        )

    candidate_map = []
    for region in position_regions:
        candidates = [
            node_id
            for node_id in region_candidate_lookup.get(region, [])
            if node_id not in exclude_nodes
        ]
        candidate_map.append(candidates)

    return candidate_map
