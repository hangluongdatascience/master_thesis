"""Hybrid genetic search adapted to position-specific node selection.

This is not a wrapper around HGS-CVRP.  The CVRP representation and its
route-exchange neighbourhoods are not compatible with the thesis problem.
Instead, this implementation transfers three HGS principles to the existing
chromosome: local improvement, diversity-aware survivor selection, and
adaptive search penalties.  Every returned solution is evaluated with the
fixed thesis objective so that comparisons with the basic GA remain valid.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from src.models.basic_ga import GeneticAlgorithm
from src.utils.route_utils import build_full_route


@dataclass
class HGSResult:
    best_chromosome: list
    best_route: list
    best_distance: float
    best_fitness: float
    best_capacity_penalty: float
    best_time_penalty: float
    history_best_distance: list
    history_best_fitness: list
    history_diversity: list
    history_lambda_capacity: list
    history_lambda_time: list
    final_search_lambda_capacity: float
    final_search_lambda_time: float
    num_objective_evaluations: int


class HybridGeneticSearch(GeneticAlgorithm):
    """HGS-style search for a vector with a candidate set at each position."""

    def __init__(
        self,
        *args,
        offspring_size: Optional[int] = None,
        local_search_rate: float = 0.20,
        local_search_passes: int = 2,
        local_search_candidates: int = 6,
        diversity_weight: float = 0.30,
        adaptive_penalty: bool = True,
        penalty_update_interval: int = 5,
        target_feasible_rate: float = 0.50,
        feasible_rate_band: float = 0.05,
        penalty_increase: float = 1.10,
        penalty_decrease: float = 0.90,
        min_penalty_factor: float = 0.25,
        max_penalty_factor: float = 4.00,
        improvement_tolerance: float = 1e-12,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self.offspring_size = offspring_size or self.population_size
        self.local_search_rate = local_search_rate
        self.local_search_passes = local_search_passes
        self.local_search_candidates = local_search_candidates
        self.diversity_weight = diversity_weight
        self.adaptive_penalty = adaptive_penalty
        self.penalty_update_interval = penalty_update_interval
        self.target_feasible_rate = target_feasible_rate
        self.feasible_rate_band = feasible_rate_band
        self.penalty_increase = penalty_increase
        self.penalty_decrease = penalty_decrease
        self.min_penalty_factor = min_penalty_factor
        self.max_penalty_factor = max_penalty_factor
        self.improvement_tolerance = improvement_tolerance
        self._validate_hgs_parameters()

    def _validate_hgs_parameters(self) -> None:
        if self.offspring_size <= 0:
            raise ValueError("offspring_size must be positive")
        if not 0.0 <= self.local_search_rate <= 1.0:
            raise ValueError("local_search_rate must be in [0, 1]")
        if self.local_search_passes < 0:
            raise ValueError("local_search_passes must be non-negative")
        if self.local_search_candidates <= 0:
            raise ValueError("local_search_candidates must be positive")
        if self.diversity_weight < 0.0:
            raise ValueError("diversity_weight must be non-negative")
        if self.penalty_update_interval <= 0:
            raise ValueError("penalty_update_interval must be positive")
        if not 0.0 <= self.target_feasible_rate <= 1.0:
            raise ValueError("target_feasible_rate must be in [0, 1]")
        if self.penalty_increase < 1.0:
            raise ValueError("penalty_increase must be at least 1")
        if not 0.0 < self.penalty_decrease <= 1.0:
            raise ValueError("penalty_decrease must be in (0, 1]")

    def run(
        self,
        hub_start: str,
        hub_end: str,
        position_candidate_map: list,
        operational_context: Optional[dict] = None,
        direct_route_distance: Optional[float] = None,
    ) -> HGSResult:
        self._validate_position_candidate_map(position_candidate_map)

        if not position_candidate_map:
            metrics = self.evaluate_components(
                [],
                hub_start,
                hub_end,
                operational_context=operational_context,
                distance_override=direct_route_distance,
            )
            return HGSResult(
                best_chromosome=[],
                best_route=build_full_route(hub_start, [], hub_end),
                best_distance=metrics["distance"],
                best_fitness=metrics["fitness"],
                best_capacity_penalty=metrics["capacity_penalty"],
                best_time_penalty=metrics["time_penalty"],
                history_best_distance=[metrics["distance"]],
                history_best_fitness=[metrics["fitness"]],
                history_diversity=[0.0],
                history_lambda_capacity=[self.lambda_capacity],
                history_lambda_time=[self.lambda_time],
                final_search_lambda_capacity=self.lambda_capacity,
                final_search_lambda_time=self.lambda_time,
                num_objective_evaluations=1,
            )

        evaluation_cache = {}

        def evaluate_cached(chromosome: list) -> dict:
            key = tuple(chromosome)
            metrics = evaluation_cache.get(key)
            if metrics is None:
                metrics = self.evaluate_components(
                    chromosome,
                    hub_start,
                    hub_end,
                    operational_context=operational_context,
                )
                evaluation_cache[key] = metrics
            return metrics

        population = self._initialize_population(position_candidate_map)
        search_lambda_capacity = float(self.lambda_capacity)
        search_lambda_time = float(self.lambda_time)
        best_chromosome = None
        best_metrics = None
        history_best_distance = []
        history_best_fitness = []
        history_diversity = []
        history_lambda_capacity = []
        history_lambda_time = []

        for generation in range(self.generations):
            scored = self._score_population(
                population,
                evaluate_cached,
                search_lambda_capacity,
                search_lambda_time,
            )
            fixed_best = min(scored, key=lambda entry: entry["metrics"]["fitness"])
            if (
                best_metrics is None
                or fixed_best["metrics"]["fitness"] < best_metrics["fitness"]
            ):
                best_chromosome = fixed_best["chromosome"].copy()
                best_metrics = fixed_best["metrics"].copy()

            history_best_distance.append(best_metrics["distance"])
            history_best_fitness.append(best_metrics["fitness"])
            history_diversity.append(self._population_diversity(population))
            history_lambda_capacity.append(search_lambda_capacity)
            history_lambda_time.append(search_lambda_time)

            if (
                self.adaptive_penalty
                and (generation + 1) % self.penalty_update_interval == 0
            ):
                search_lambda_capacity = self._updated_penalty(
                    search_lambda_capacity,
                    self.lambda_capacity,
                    self._feasible_rate(scored, "capacity_penalty"),
                )
                search_lambda_time = self._updated_penalty(
                    search_lambda_time,
                    self.lambda_time,
                    self._feasible_rate(scored, "time_penalty"),
                )
                scored = self._score_population(
                    population,
                    evaluate_cached,
                    search_lambda_capacity,
                    search_lambda_time,
                )

            ranked = self._rank_by_fitness_and_diversity(scored)
            offspring = []
            while len(offspring) < self.offspring_size:
                parent1 = self._biased_tournament(ranked)
                parent2 = self._biased_tournament(ranked)
                if self._rng.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()

                children = [child1, child2]
                for child in children:
                    if self._rng.random() < self.mutation_rate:
                        child = self._mutate(child, position_candidate_map)
                    child = self._repair(child, position_candidate_map)
                    if self._rng.random() < self.local_search_rate:
                        child = self._local_search(
                            child,
                            position_candidate_map,
                            evaluate_cached,
                            search_lambda_capacity,
                            search_lambda_time,
                        )
                    offspring.append(child)
                    if len(offspring) >= self.offspring_size:
                        break

            combined = population + offspring
            combined_scored = self._score_population(
                combined,
                evaluate_cached,
                search_lambda_capacity,
                search_lambda_time,
            )
            combined_fixed_best = min(
                combined_scored, key=lambda entry: entry["metrics"]["fitness"]
            )
            if combined_fixed_best["metrics"]["fitness"] < best_metrics["fitness"]:
                best_chromosome = combined_fixed_best["chromosome"].copy()
                best_metrics = combined_fixed_best["metrics"].copy()
            population = self._select_survivors(combined_scored)

        final_scored = self._score_population(
            population,
            evaluate_cached,
            search_lambda_capacity,
            search_lambda_time,
        )
        final_best = min(final_scored, key=lambda entry: entry["metrics"]["fitness"])
        if final_best["metrics"]["fitness"] < best_metrics["fitness"]:
            best_chromosome = final_best["chromosome"].copy()
            best_metrics = final_best["metrics"].copy()

        return HGSResult(
            best_chromosome=best_chromosome,
            best_route=build_full_route(hub_start, best_chromosome, hub_end),
            best_distance=best_metrics["distance"],
            best_fitness=best_metrics["fitness"],
            best_capacity_penalty=best_metrics["capacity_penalty"],
            best_time_penalty=best_metrics["time_penalty"],
            history_best_distance=history_best_distance,
            history_best_fitness=history_best_fitness,
            history_diversity=history_diversity,
            history_lambda_capacity=history_lambda_capacity,
            history_lambda_time=history_lambda_time,
            final_search_lambda_capacity=search_lambda_capacity,
            final_search_lambda_time=search_lambda_time,
            num_objective_evaluations=len(evaluation_cache),
        )

    @staticmethod
    def _search_fitness(metrics, lambda_capacity, lambda_time) -> float:
        return (
            metrics["distance"]
            + lambda_capacity * metrics["capacity_penalty"]
            + lambda_time * metrics["time_penalty"]
        )

    def _score_population(
        self,
        population,
        evaluate_cached,
        lambda_capacity,
        lambda_time,
    ) -> list[dict]:
        scored = []
        for chromosome in population:
            metrics = evaluate_cached(chromosome)
            scored.append(
                {
                    "chromosome": chromosome,
                    "metrics": metrics,
                    "search_fitness": self._search_fitness(
                        metrics,
                        lambda_capacity,
                        lambda_time,
                    ),
                }
            )
        return scored

    @staticmethod
    def _hamming_distance(first: list, second: list) -> float:
        if not first:
            return 0.0
        return sum(a != b for a, b in zip(first, second)) / len(first)

    def _diversity_contributions(self, chromosomes: list[list]) -> list[float]:
        if len(chromosomes) <= 1:
            return [0.0] * len(chromosomes)
        chromosome_length = len(chromosomes[0])
        if chromosome_length == 0:
            return [0.0] * len(chromosomes)

        # Mean Hamming distance can be computed from per-position frequencies
        # in O(population * chromosome_length), avoiding an O(population^2)
        # pairwise matrix for every one of the many small route instances.
        frequencies = []
        for position in range(chromosome_length):
            counts = {}
            for chromosome in chromosomes:
                allele = chromosome[position]
                counts[allele] = counts.get(allele, 0) + 1
            frequencies.append(counts)

        denominator = (len(chromosomes) - 1) * chromosome_length
        return [
            sum(
                len(chromosomes) - frequencies[position][allele]
                for position, allele in enumerate(chromosome)
            )
            / denominator
            for chromosome in chromosomes
        ]

    def _population_diversity(self, population: list[list]) -> float:
        values = self._diversity_contributions(population)
        return sum(values) / len(values) if values else 0.0

    def _rank_by_fitness_and_diversity(self, scored: list[dict]) -> list[dict]:
        chromosomes = [entry["chromosome"] for entry in scored]
        diversity = self._diversity_contributions(chromosomes)
        fitness_order = sorted(
            range(len(scored)), key=lambda idx: scored[idx]["search_fitness"]
        )
        diversity_order = sorted(
            range(len(scored)), key=lambda idx: diversity[idx], reverse=True
        )
        fitness_rank = {index: rank for rank, index in enumerate(fitness_order)}
        diversity_rank = {index: rank for rank, index in enumerate(diversity_order)}
        denominator = max(1, len(scored) - 1)

        ranked = []
        for index, entry in enumerate(scored):
            enriched = dict(entry)
            enriched["diversity"] = diversity[index]
            enriched["fitness_rank_normalized"] = fitness_rank[index] / denominator
            enriched["diversity_rank_normalized"] = diversity_rank[index] / denominator
            enriched["biased_fitness"] = (
                enriched["fitness_rank_normalized"]
                + self.diversity_weight * diversity_rank[index] / denominator
            )
            ranked.append(enriched)
        return sorted(ranked, key=lambda entry: entry["biased_fitness"])

    def _biased_tournament(self, ranked: list[dict]) -> list:
        size = min(self.tournament_size, len(ranked))
        competitors = self._rng.sample(ranked, size)
        winner = min(competitors, key=lambda entry: entry["biased_fitness"])
        return winner["chromosome"].copy()

    def _select_survivors(self, scored: list[dict]) -> list[list]:
        unique = {}
        for entry in sorted(scored, key=lambda item: item["search_fitness"]):
            unique.setdefault(tuple(entry["chromosome"]), entry)
        unique_ranked = self._rank_by_fitness_and_diversity(list(unique.values()))
        survivors = [
            entry["chromosome"].copy()
            for entry in unique_ranked[: self.population_size]
        ]
        if len(survivors) < self.population_size:
            ranked_all = self._rank_by_fitness_and_diversity(scored)
            cursor = 0
            while len(survivors) < self.population_size:
                survivors.append(
                    ranked_all[cursor % len(ranked_all)]["chromosome"].copy()
                )
                cursor += 1
        return survivors

    def _local_search(
        self,
        chromosome,
        position_candidate_map,
        evaluate_cached,
        lambda_capacity,
        lambda_time,
    ) -> list:
        current = chromosome.copy()
        current_metrics = evaluate_cached(current)
        current_fitness = self._search_fitness(
            current_metrics, lambda_capacity, lambda_time
        )

        for _ in range(self.local_search_passes):
            best = current
            best_fitness = current_fitness
            used = set(current)
            positions = list(range(len(current)))
            self._rng.shuffle(positions)

            for position in positions:
                candidates = [
                    node
                    for node in position_candidate_map[position]
                    if node != current[position]
                    and (node not in used or node == current[position])
                ]
                if len(candidates) > self.local_search_candidates:
                    candidates = self._rng.sample(
                        candidates, self.local_search_candidates
                    )
                for candidate in candidates:
                    neighbour = current.copy()
                    neighbour[position] = candidate
                    metrics = evaluate_cached(neighbour)
                    fitness = self._search_fitness(
                        metrics, lambda_capacity, lambda_time
                    )
                    if fitness < best_fitness - self.improvement_tolerance:
                        best = neighbour
                        best_fitness = fitness

            swap_pairs = [
                (left, right)
                for left in range(len(current))
                for right in range(left + 1, len(current))
                if current[right] in position_candidate_map[left]
                and current[left] in position_candidate_map[right]
            ]
            self._rng.shuffle(swap_pairs)
            for left, right in swap_pairs:
                neighbour = current.copy()
                neighbour[left], neighbour[right] = neighbour[right], neighbour[left]
                metrics = evaluate_cached(neighbour)
                fitness = self._search_fitness(
                    metrics, lambda_capacity, lambda_time
                )
                if fitness < best_fitness - self.improvement_tolerance:
                    best = neighbour
                    best_fitness = fitness

            if best is current:
                break
            current = best
            current_fitness = best_fitness

        return current

    @staticmethod
    def _feasible_rate(scored: list[dict], penalty_name: str) -> float:
        if not scored:
            return 0.0
        feasible = sum(
            entry["metrics"][penalty_name] <= 1e-12 for entry in scored
        )
        return feasible / len(scored)

    def _updated_penalty(
        self,
        current: float,
        base: float,
        feasible_rate: float,
    ) -> float:
        if base <= 0.0:
            return 0.0
        if feasible_rate < self.target_feasible_rate - self.feasible_rate_band:
            current *= self.penalty_increase
        elif feasible_rate > self.target_feasible_rate + self.feasible_rate_band:
            current *= self.penalty_decrease
        return min(
            base * self.max_penalty_factor,
            max(base * self.min_penalty_factor, current),
        )
