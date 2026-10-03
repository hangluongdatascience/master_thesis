import unittest

import pandas as pd

from experiments.run_candidate_greedy_full import split_dataframe
from src.core.candidate_greedy_runner import candidate_nearest_neighbor_route
from src.utils.distance import build_distance_matrix


class CandidateNearestNeighborTests(unittest.TestCase):
    def setUp(self):
        self.locations = {
            "S": (0.0, 0.0),
            "A": (0.0, 0.1),
            "B": (0.0, 1.0),
            "C": (0.0, 0.2),
            "E": (0.0, 2.0),
        }
        self.node_index, self.distance_matrix = build_distance_matrix(self.locations)

    def test_keeps_fixed_hubs_and_uses_position_candidates(self):
        route = candidate_nearest_neighbor_route(
            "S",
            "E",
            [["A", "B"], ["B", "C"]],
            self.locations,
            self.node_index,
            self.distance_matrix,
        )
        self.assertEqual(route, ["S", "A", "C", "E"])

    def test_avoids_duplicate_when_unused_candidate_exists(self):
        route = candidate_nearest_neighbor_route(
            "S",
            "E",
            [["A"], ["A", "C"]],
            self.locations,
            self.node_index,
            self.distance_matrix,
        )
        self.assertEqual(route, ["S", "A", "C", "E"])

    def test_direct_route_is_unchanged(self):
        route = candidate_nearest_neighbor_route(
            "S",
            "E",
            [],
            self.locations,
            self.node_index,
            self.distance_matrix,
        )
        self.assertEqual(route, ["S", "E"])

    def test_dataframe_shards_preserve_dataframe_type_and_rows(self):
        frame = pd.DataFrame({"value": list(range(10))})
        shards = split_dataframe(frame, 3)
        self.assertTrue(all(isinstance(shard, pd.DataFrame) for shard in shards))
        self.assertEqual(sum(len(shard) for shard in shards), len(frame))
        self.assertEqual(pd.concat(shards)["value"].tolist(), list(range(10)))


if __name__ == "__main__":
    unittest.main()
