import unittest

import pandas as pd

from src.core.basic_ga_runner import evaluate_ga
from src.models.basic_ga import GeneticAlgorithm
from src.utils.candidate_utils import (
    build_position_candidate_map,
    build_region_candidate_lookup,
)
from src.utils.solution_feasibility import check_solution_feasibility
from src.utils.distance import build_distance_matrix


class GeneticAlgorithmReproducibilityTests(unittest.TestCase):
    def setUp(self):
        self.locations = {
            "S": (0.0, 0.0),
            "A": (0.0, 1.0),
            "B": (0.0, 2.0),
            "C": (1.0, 1.0),
            "E": (0.0, 3.0),
        }
        self.candidates = [["A", "C"], ["B", "C"]]

    def test_same_seed_reproduces_result(self):
        ga = GeneticAlgorithm(self.locations, population_size=8, generations=5)
        ga.set_random_seed(42)
        first = ga.run("S", "E", self.candidates)
        ga.set_random_seed(42)
        second = ga.run("S", "E", self.candidates)
        self.assertEqual(first.best_route, second.best_route)
        self.assertEqual(first.best_fitness, second.best_fitness)

    def test_ga_does_not_change_global_random_state(self):
        import random

        random.seed(123)
        expected = random.random()
        random.seed(123)
        GeneticAlgorithm(self.locations, random_seed=42)
        actual = random.random()
        self.assertEqual(actual, expected)

    def test_direct_route_skips_evolution(self):
        ga = GeneticAlgorithm(self.locations, population_size=8, generations=5)
        result = ga.run("S", "E", [], direct_route_distance=123.0)
        self.assertEqual(result.best_route, ["S", "E"])
        self.assertEqual(result.best_distance, 123.0)
        self.assertEqual(result.best_fitness, 123.0)
        self.assertEqual(len(result.history_best_fitness), 1)

    def test_direct_route_runner_reports_exactly_unchanged(self):
        routes = pd.DataFrame(
            [{"route": ["S", "E"], "order_amount": 1.0}],
            index=[7],
        )
        result = evaluate_ga(
            route_df=routes,
            location_dict=self.locations,
            region_lookup={node: "N" for node in self.locations},
            ga_config={
                "population_size": 8,
                "generations": 5,
                "random_seed": 42,
            },
            method_name="direct_route_test",
        ).iloc[0]
        self.assertEqual(result["predicted_route"], result["original_route"])
        self.assertEqual(
            result["predicted_distance_km"],
            result["original_distance_km"],
        )
        self.assertEqual(result["improvement_km"], 0.0)
        self.assertEqual(result["improvement_pct"], 0.0)

    def test_preindexed_candidates_match_original_construction(self):
        regions = {"S": "N", "A": "N", "B": "N", "C": "S", "E": "S"}
        nodes = list(regions)
        route = ["S", "A", "C", "E"]
        original = build_position_candidate_map(
            route, nodes, regions, exclude_nodes={"S", "E"}
        )
        indexed = build_position_candidate_map(
            route,
            nodes,
            regions,
            exclude_nodes={"S", "E"},
            region_candidate_lookup=build_region_candidate_lookup(nodes, regions),
        )
        self.assertEqual(indexed, original)

    def test_distance_matrix_preserves_ga_result(self):
        node_index, distance_matrix = build_distance_matrix(self.locations)
        direct = GeneticAlgorithm(
            self.locations, population_size=8, generations=5, random_seed=42
        ).run("S", "E", self.candidates)
        matrix = GeneticAlgorithm(
            self.locations,
            population_size=8,
            generations=5,
            random_seed=42,
            node_index=node_index,
            distance_matrix=distance_matrix,
        ).run("S", "E", self.candidates)
        self.assertEqual(matrix.best_route, direct.best_route)
        self.assertAlmostEqual(matrix.best_fitness, direct.best_fitness, places=10)


class FeasibilityTests(unittest.TestCase):
    def setUp(self):
        self.locations = {
            "S": (0.0, 0.0),
            "A": (0.0, 1.0),
            "B": (0.0, 2.0),
            "E": (0.0, 3.0),
        }

    def test_valid_solution(self):
        result = check_solution_feasibility(
            original_route=["S", "A", "B", "E"],
            predicted_route=["S", "A", "B", "E"],
            position_candidate_map=[["A"], ["B"]],
            location_dict=self.locations,
            predicted_distance_km=333.5847799336762,
            capacity_penalty=0.0,
            time_penalty=0.0,
            best_fitness=333.5847799336762,
            distance_tolerance_km=1e-6,
        )
        self.assertTrue(result.feasible)
        self.assertEqual(result.structural_violations, ())

    def test_reports_structural_and_operational_violations(self):
        result = check_solution_feasibility(
            original_route=["S", "A", "B", "E"],
            predicted_route=["S", "A", "A", "E"],
            position_candidate_map=[["A"], ["B"]],
            location_dict=self.locations,
            predicted_distance_km=0.0,
            capacity_penalty=0.25,
            time_penalty=0.10,
            best_fitness=0.0,
        )
        self.assertFalse(result.feasible)
        self.assertIn("duplicate_intermediate_node", result.structural_violations)
        self.assertIn("node_outside_candidates_at_1", result.structural_violations)
        self.assertIn("capacity_limit_exceeded", result.operational_violations)
        self.assertIn("time_limit_exceeded", result.operational_violations)


if __name__ == "__main__":
    unittest.main()
