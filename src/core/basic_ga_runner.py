import pandas as pd

from src.models.basic_ga import GeneticAlgorithm
from src.utils.distance import route_distance
from src.utils.route_utils import split_route
from src.utils.candidate_utils import (
    build_position_candidate_map,
    get_position_region_sequence,
)


def evaluate_ga(route_df, location_dict, region_lookup):
    """
    Chạy GA cho toàn bộ dataset
    """

    all_node_ids = list(location_dict.keys())

    # khởi tạo model
    ga = GeneticAlgorithm(location_dict)

    results = []

    for idx, row in route_df.iterrows():
        try:
            # route đã là list (do load_data parse)
            original_route = row["route"]

            # tách thành start / intermediate / end
            hub_start, intermediate_nodes, hub_end = split_route(original_route)

            # lấy pattern region theo vị trí
            position_regions = get_position_region_sequence(
                original_route,
                region_lookup,
            )

            # build candidate cho từng vị trí
            position_candidate_map = build_position_candidate_map(
                route_nodes=original_route,
                all_node_ids=all_node_ids,
                region_lookup=region_lookup,
                exclude_nodes={hub_start, hub_end},
            )

            # chạy GA
            result = ga.run(
                hub_start=hub_start,
                hub_end=hub_end,
                position_candidate_map=position_candidate_map,
            )

            # tính distance
            original_distance = route_distance(original_route, location_dict)
            ga_distance = result.best_distance

            # tính improvement
            improvement_percent = 0.0
            if original_distance > 0:
                improvement_percent = (
                    (original_distance - ga_distance) / original_distance
                ) * 100.0

            # lưu kết quả
            results.append(
                {
                    "row_id": idx,
                    "original_route": original_route,
                    "ga_route": result.best_route,
                    "num_intermediate_nodes": len(intermediate_nodes),
                    "position_regions": position_regions,
                    "original_distance": original_distance,
                    "ga_distance": ga_distance,
                    "improvement_percent": improvement_percent,
                    "status": "success",
                    "error": None,
                }
            )

        except Exception as e:
            # nếu lỗi thì vẫn lưu để debug
            results.append(
                {
                    "row_id": idx,
                    "original_route": row["route"],
                    "ga_route": None,
                    "num_intermediate_nodes": None,
                    "position_regions": None,
                    "original_distance": None,
                    "ga_distance": None,
                    "improvement_percent": None,
                    "status": "failed",
                    "error": str(e),
                }
            )

    return pd.DataFrame(results)