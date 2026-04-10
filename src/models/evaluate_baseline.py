from src.models.baseline import historical_replay
from src.utils.distance import route_distance


def evaluate_historical_baseline(route_df, location_dict, limit=5):
    results = []

    for idx, row in route_df.head(limit).iterrows():
        original_route = row["route"]
        predicted_route = historical_replay(original_route)

        distance = route_distance(predicted_route, location_dict)

        results.append(
            {
                "row_id": idx,
                "original_route": original_route,
                "predicted_route": predicted_route,
                "distance_km": distance,
                "num_nodes": len(predicted_route),
            }
        )

    return results