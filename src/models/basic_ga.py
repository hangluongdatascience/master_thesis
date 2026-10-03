import random
from dataclasses import dataclass
from typing import Optional

from src.utils.distance import route_distance
from src.utils.route_utils import build_full_route


@dataclass
class GAResult:
    best_chromosome: list
    best_route: list
    best_distance: float
    best_fitness: float
    best_capacity_penalty: float
    best_time_penalty: float
    history_best_distance: list
    history_best_fitness: list


class GeneticAlgorithm:
    """
    Genetic Algorithm for route optimization.

    Fitness:
        distance + lambda_capacity * capacity_penalty + lambda_time * time_penalty
    """

    def __init__(
        self,
        location_dict: dict,
        population_size: int = 50,
        generations: int = 100,
        crossover_rate: float = 0.9,
        mutation_rate: float = 0.2,
        elitism_size: int = 2,
        tournament_size: int = 3,
        random_seed: Optional[int] = 42,
        capacity_lookup: Optional[dict] = None,
        edge_time_lookup: Optional[dict] = None,
        node_waiting_lookup: Optional[dict] = None,
        default_sec_per_km: float = 180.0,
        default_waiting_sec: float = 0.0,
        lambda_capacity: float = 0.0,
        lambda_time: float = 0.0,
        node_index: Optional[dict] = None,
        distance_matrix=None,
    ):
        self.location_dict = location_dict
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism_size = elitism_size
        self.tournament_size = tournament_size
        self.capacity_lookup = capacity_lookup or {}
        self.edge_time_lookup = edge_time_lookup or {}
        self.node_waiting_lookup = node_waiting_lookup or {}
        self.default_sec_per_km = default_sec_per_km
        self.default_waiting_sec = default_waiting_sec
        self.lambda_capacity = lambda_capacity
        self.lambda_time = lambda_time
        self.node_index = node_index
        self.distance_matrix = distance_matrix

        self.random_seed = random_seed
        self._rng = random.Random(random_seed)

    def set_random_seed(self, random_seed: Optional[int]) -> None:
        """Reset this GA instance without changing process-global RNG state."""
        self.random_seed = random_seed
        self._rng.seed(random_seed)

    def run(
        self,
        hub_start: str,
        hub_end: str,
        position_candidate_map: list,
        operational_context: Optional[dict] = None,
        direct_route_distance: Optional[float] = None,
    ) -> GAResult:
        self._validate_position_candidate_map(position_candidate_map)

        if not position_candidate_map:
            chromosome = []
            metrics = self.evaluate_components(
                chromosome,
                hub_start,
                hub_end,
                operational_context=operational_context,
                distance_override=direct_route_distance,
            )
            return GAResult(
                best_chromosome=chromosome,
                best_route=build_full_route(hub_start, chromosome, hub_end),
                best_distance=metrics["distance"],
                best_fitness=metrics["fitness"],
                best_capacity_penalty=metrics["capacity_penalty"],
                best_time_penalty=metrics["time_penalty"],
                history_best_distance=[metrics["distance"]],
                history_best_fitness=[metrics["fitness"]],
            )

        population = self._initialize_population(position_candidate_map)

        best_chromosome = None
        best_fitness = float("inf")
        best_distance = float("inf")
        best_capacity_penalty = 0.0
        best_time_penalty = 0.0
        history_best_distance = []
        history_best_fitness = []

        for _ in range(self.generations):
            if _ == 0:
                evaluation_cache = {}
            scored_population = []
            for chromosome in population:
                chromosome_key = tuple(chromosome)
                metrics = evaluation_cache.get(chromosome_key)
                if metrics is None:
                    metrics = self.evaluate_components(
                        chromosome,
                        hub_start,
                        hub_end,
                        operational_context=operational_context,
                    )
                    evaluation_cache[chromosome_key] = metrics
                scored_population.append((chromosome, metrics))

            scored_population.sort(key=lambda x: x[1]["fitness"])

            generation_best_chromosome, generation_best_metrics = scored_population[0]
            history_best_distance.append(generation_best_metrics["distance"])
            history_best_fitness.append(generation_best_metrics["fitness"])

            if generation_best_metrics["fitness"] < best_fitness:
                best_fitness = generation_best_metrics["fitness"]
                best_distance = generation_best_metrics["distance"]
                best_capacity_penalty = generation_best_metrics["capacity_penalty"]
                best_time_penalty = generation_best_metrics["time_penalty"]
                best_chromosome = generation_best_chromosome.copy()

            next_population = []

            elites = [chrom.copy() for chrom, _ in scored_population[: self.elitism_size]]
            next_population.extend(elites)

            while len(next_population) < self.population_size:
                parent1 = self._tournament_selection(scored_population)
                parent2 = self._tournament_selection(scored_population)

                if self._rng.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()

                if self._rng.random() < self.mutation_rate:
                    child1 = self._mutate(child1, position_candidate_map)

                if self._rng.random() < self.mutation_rate:
                    child2 = self._mutate(child2, position_candidate_map)

                child1 = self._repair(child1, position_candidate_map)
                child2 = self._repair(child2, position_candidate_map)

                next_population.append(child1)
                if len(next_population) < self.population_size:
                    next_population.append(child2)

            population = next_population

        best_route = build_full_route(hub_start, best_chromosome, hub_end)

        return GAResult(
            best_chromosome=best_chromosome,
            best_route=best_route,
            best_distance=best_distance,
            best_fitness=best_fitness,
            best_capacity_penalty=best_capacity_penalty,
            best_time_penalty=best_time_penalty,
            history_best_distance=history_best_distance,
            history_best_fitness=history_best_fitness,
        )

    def evaluate(self, chromosome: list, hub_start: str, hub_end: str) -> float:
        route = build_full_route(hub_start, chromosome, hub_end)
        return self._route_distance(route)

    def evaluate_components(
        self,
        chromosome: list,
        hub_start: str,
        hub_end: str,
        operational_context: Optional[dict] = None,
        distance_override: Optional[float] = None,
    ) -> dict:
        route = build_full_route(hub_start, chromosome, hub_end)
        distance = (
            self._route_distance(route)
            if distance_override is None
            else float(distance_override)
        )
        capacity_penalty = self._capacity_penalty(route, operational_context)
        time_penalty = self._time_penalty(route, operational_context)
        fitness = (
            distance
            + self.lambda_capacity * capacity_penalty
            + self.lambda_time * time_penalty
        )

        return {
            "fitness": fitness,
            "distance": distance,
            "capacity_penalty": capacity_penalty,
            "time_penalty": time_penalty,
        }

    def _validate_position_candidate_map(self, position_candidate_map: list) -> None:
        for idx, candidates in enumerate(position_candidate_map):
            if len(candidates) == 0:
                raise ValueError(f"No candidates available for gene position {idx}")

    def _initialize_population(self, position_candidate_map: list) -> list:
        population = []

        while len(population) < self.population_size:
            chromosome = self._random_valid_chromosome(position_candidate_map)
            population.append(chromosome)

        return population

    def _random_valid_chromosome(self, position_candidate_map: list) -> list:
        chromosome = []
        used = set()

        for candidates in position_candidate_map:
            available = [c for c in candidates if c not in used]

            if available:
                gene = self._rng.choice(available)
            else:
                gene = self._rng.choice(candidates)

            chromosome.append(gene)
            used.add(gene)

        return chromosome

    def _tournament_selection(self, scored_population: list) -> list:
        competitors = self._rng.sample(scored_population, self.tournament_size)
        competitors.sort(key=lambda x: x[1]["fitness"])
        return competitors[0][0].copy()

    def _crossover(self, parent1: list, parent2: list) -> tuple:
        child1 = []
        child2 = []

        for i in range(len(parent1)):
            if self._rng.random() < 0.5:
                child1.append(parent1[i])
                child2.append(parent2[i])
            else:
                child1.append(parent2[i])
                child2.append(parent1[i])

        return child1, child2

    def _mutate(self, chromosome: list, position_candidate_map: list) -> list:
        chromosome = chromosome.copy()

        if len(chromosome) == 0:
            return chromosome

        mutation_type = self._rng.choice(["replace", "swap"])

        if mutation_type == "replace":
            pos = self._rng.randrange(len(chromosome))
            allowed = position_candidate_map[pos]
            chromosome[pos] = self._rng.choice(allowed)
        elif len(chromosome) >= 2:
            i, j = self._rng.sample(range(len(chromosome)), 2)
            chromosome[i], chromosome[j] = chromosome[j], chromosome[i]

        return chromosome

    def _repair(self, chromosome: list, position_candidate_map: list) -> list:
        chromosome = chromosome.copy()
        used = set()

        for i in range(len(chromosome)):
            gene = chromosome[i]
            allowed = position_candidate_map[i]

            if gene not in allowed or gene in used:
                unused_allowed = [candidate for candidate in allowed if candidate not in used]
                chromosome[i] = self._rng.choice(unused_allowed or allowed)

            used.add(chromosome[i])

        return chromosome

    def _capacity_penalty(self, route: list, operational_context: Optional[dict]) -> float:
        if not operational_context:
            return 0.0

        order_amount = operational_context.get("order_amount")
        if order_amount is None:
            return 0.0

        penalty = 0.0
        for node in route:
            capacity = self.capacity_lookup.get(node)
            if capacity is None or capacity <= 0:
                continue

            overload = max(0.0, order_amount - capacity)
            if overload > 0:
                penalty += overload / capacity

        return penalty

    def _route_time_sec(self, route: list) -> float:
        total_time = 0.0

        for node in route:
            total_time += self.node_waiting_lookup.get(node, self.default_waiting_sec)

        for i in range(len(route) - 1):
            edge = (route[i], route[i + 1])
            edge_time = self.edge_time_lookup.get(edge)

            if edge_time is None:
                edge_distance = self._route_distance(list(edge))
                edge_time = edge_distance * self.default_sec_per_km

            total_time += edge_time

        return total_time

    def _route_distance(self, route: list) -> float:
        if self.node_index is None or self.distance_matrix is None:
            return route_distance(route, self.location_dict)

        total_distance = 0.0
        for start, end in zip(route, route[1:]):
            total_distance += float(
                self.distance_matrix[
                    self.node_index[start],
                    self.node_index[end],
                ]
            )
        return total_distance

    def _time_penalty(self, route: list, operational_context: Optional[dict]) -> float:
        if not operational_context:
            return 0.0

        time_limit_sec = operational_context.get("time_limit_sec")
        if time_limit_sec is None or time_limit_sec <= 0:
            return 0.0

        route_time_sec = self._route_time_sec(route)
        overtime = max(0.0, route_time_sec - time_limit_sec)

        return overtime / time_limit_sec
