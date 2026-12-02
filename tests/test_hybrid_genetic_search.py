import unittest

import pandas as pd

from src.core.hgs_runner import evaluate_hgs
from src.models.hybrid_genetic_search import HybridGeneticSearch


class HybridGeneticSearchTests(unittest.TestCase):
    def setUp(self):
        self.locations = {
            "S": (0.0, 0.0),
            "A": (0.0, 1.0),
            "B": (0.0, 2.0),
            "C": (1.0, 1.0),
            "D": (1.0, 2.0),
            "E": (0.0, 3.0),
        }
        self.candidates = [["A", "C"], ["B", "D"]]

    def build_hgs(self, seed=42):
        return HybridGeneticSearch(
            self.locations,
            population_size=10,
            generations=8,
            offspring_size=10,
            random_seed=seed,
            lambda_capacity=25.0,
            lambda_time=75.0,
            local_search_rate=0.5,
            local_search_passes=2,
            local_search_candidates=3,
        )

    def test_same_seed_reproduces_result(self):
        first = self.build_hgs(42).run("S", "E", self.candidates)
        second = self.build_hgs(42).run("S", "E", self.candidates)
        self.assertEqual(first.best_route, second.best_route)
        self.assertEqual(first.best_fitness, second.best_fitness)
        self.assertEqual(
            first.num_objective_evaluations,
            second.num_objective_evaluations,
        )

    def test_solution_respects_position_candidates_and_uniqueness(self):
        result = self.build_hgs().run("S", "E", self.candidates)
        intermediate = result.best_route[1:-1]
        self.assertIn(intermediate[0], self.candidates[0])
        self.assertIn(intermediate[1], self.candidates[1])
        self.assertEqual(len(intermediate), len(set(intermediate)))

    def test_direct_route_is_copied_without_search(self):
        result = self.build_hgs().run(
            "S", "E", [], direct_route_distance=123.0
        )
        self.assertEqual(result.best_route, ["S", "E"])
        self.assertEqual(result.best_distance, 123.0)
        self.assertEqual(result.num_objective_evaluations, 1)

    def test_runner_outputs_audited_fixed_objective(self):
        frame = pd.DataFrame(
            [{"route": ["S", "A", "B", "E"], "order_amount": 1.0}],
            index=[7],
        )
        config = {
            "population_size": 10,
            "generations": 5,
            "offspring_size": 10,
            "random_seed": 42,
            "lambda_capacity": 25.0,
            "lambda_time": 75.0,
            "local_search_rate": 0.5,
            "local_search_passes": 1,
            "local_search_candidates": 3,
        }
        regions = {node: "N" for node in self.locations}
        result = evaluate_hgs(frame, self.locations, regions, config).iloc[0]
        self.assertTrue(result["success"])
        self.assertTrue(result["structurally_feasible"])
        self.assertAlmostEqual(
            result["best_fitness"], result["recalculated_fitness"]
        )
        self.assertGreater(result["num_objective_evaluations"], 0)

    def test_diversity_contribution_rewards_rare_alleles(self):
        hgs = self.build_hgs()
        chromosomes = [["A", "B"], ["A", "B"], ["C", "D"]]
        diversity = hgs._diversity_contributions(chromosomes)
        self.assertGreater(diversity[2], diversity[0])
        self.assertEqual(diversity[0], diversity[1])


if __name__ == "__main__":
    unittest.main()
