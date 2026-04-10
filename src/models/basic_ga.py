import random
from dataclasses import dataclass

from src.utils.distance import route_distance
from src.utils.route_utils import build_full_route
from typing import Optional

@dataclass
class GAResult:
    # Kết quả cuối cùng của GA
    best_chromosome: list          # danh sách node trung gian tốt nhất
    best_route: list               # route đầy đủ (có hub start/end)
    best_distance: float           # distance nhỏ nhất
    history_best_distance: list    # log distance tốt nhất qua từng generation


class GeneticAlgorithm:
    """
    Genetic Algorithm cho bài toán route optimization

    Ý tưởng:
    - chromosome = list các node trung gian
    - mỗi vị trí gene có candidate riêng (theo region)
    - fitness = tổng distance (càng nhỏ càng tốt)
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
    ):
        self.location_dict = location_dict
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism_size = elitism_size
        self.tournament_size = tournament_size

        if random_seed is not None:
            random.seed(random_seed)

    def run(self, hub_start: str, hub_end: str, position_candidate_map: list) -> GAResult:
        """
        Hàm chính chạy GA
        """

        # kiểm tra mỗi vị trí có candidate không
        self._validate_position_candidate_map(position_candidate_map)

        # khởi tạo population ban đầu
        population = self._initialize_population(position_candidate_map)

        best_chromosome = None
        best_distance = float("inf")
        history_best_distance = []

        # ===== Vòng lặp tiến hóa =====
        for _ in range(self.generations):

            # tính fitness cho từng chromosome
            scored_population = [
                (chromosome, self.evaluate(chromosome, hub_start, hub_end))
                for chromosome in population
            ]

            # sort từ tốt nhất -> tệ nhất
            scored_population.sort(key=lambda x: x[1])

            # lấy best của generation
            generation_best_chromosome, generation_best_distance = scored_population[0]
            history_best_distance.append(generation_best_distance)

            # update best global
            if generation_best_distance < best_distance:
                best_distance = generation_best_distance
                best_chromosome = generation_best_chromosome.copy()

            # ===== tạo generation mới =====
            next_population = []

            # elitism: giữ lại top cá thể tốt nhất
            elites = [chrom.copy() for chrom, _ in scored_population[: self.elitism_size]]
            next_population.extend(elites)

            # tạo phần còn lại của population
            while len(next_population) < self.population_size:

                # chọn cha mẹ bằng tournament selection
                parent1 = self._tournament_selection(scored_population)
                parent2 = self._tournament_selection(scored_population)

                # crossover
                if random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()

                # mutation
                if random.random() < self.mutation_rate:
                    child1 = self._mutate(child1, position_candidate_map)

                if random.random() < self.mutation_rate:
                    child2 = self._mutate(child2, position_candidate_map)

                # repair: đảm bảo hợp lệ
                child1 = self._repair(child1, position_candidate_map)
                child2 = self._repair(child2, position_candidate_map)

                next_population.append(child1)
                if len(next_population) < self.population_size:
                    next_population.append(child2)

            population = next_population

        # build route cuối
        best_route = build_full_route(hub_start, best_chromosome, hub_end)

        return GAResult(
            best_chromosome=best_chromosome,
            best_route=best_route,
            best_distance=best_distance,
            history_best_distance=history_best_distance,
        )

    def evaluate(self, chromosome: list, hub_start: str, hub_end: str) -> float:
        """
        Fitness function: tổng distance
        """
        route = build_full_route(hub_start, chromosome, hub_end)
        return route_distance(route, self.location_dict)

    # ===========================
    # ===== INTERNAL METHODS ====
    # ===========================

    def _validate_position_candidate_map(self, position_candidate_map: list) -> None:
        """
        Mỗi gene phải có ít nhất 1 candidate
        """
        for idx, candidates in enumerate(position_candidate_map):
            if len(candidates) == 0:
                raise ValueError(f"No candidates available for gene position {idx}")

    def _initialize_population(self, position_candidate_map: list) -> list:
        """
        Sinh population ban đầu (random)
        """
        population = []

        while len(population) < self.population_size:
            chromosome = self._random_valid_chromosome(position_candidate_map)
            population.append(chromosome)

        return population

    def _random_valid_chromosome(self, position_candidate_map: list) -> list:
        """
        Sinh 1 chromosome hợp lệ
        - tránh duplicate node nếu có thể
        """
        chromosome = []
        used = set()

        for candidates in position_candidate_map:
            available = [c for c in candidates if c not in used]

            if available:
                gene = random.choice(available)
            else:
                gene = random.choice(candidates)

            chromosome.append(gene)
            used.add(gene)

        return chromosome

    def _tournament_selection(self, scored_population: list) -> list:
        """
        Chọn cá thể tốt nhất trong một nhóm random
        """
        competitors = random.sample(scored_population, self.tournament_size)
        competitors.sort(key=lambda x: x[1])
        return competitors[0][0].copy()

    def _crossover(self, parent1: list, parent2: list) -> tuple:
        """
        Uniform crossover:
        mỗi gene chọn random từ parent1 hoặc parent2
        """
        child1 = []
        child2 = []

        for i in range(len(parent1)):
            if random.random() < 0.5:
                child1.append(parent1[i])
                child2.append(parent2[i])
            else:
                child1.append(parent2[i])
                child2.append(parent1[i])

        return child1, child2

    def _mutate(self, chromosome: list, position_candidate_map: list) -> list:
        """
        Mutation:
        - replace: thay 1 node
        - swap: đổi vị trí 2 node
        """
        chromosome = chromosome.copy()

        mutation_type = random.choice(["replace", "swap"])

        if mutation_type == "replace":
            pos = random.randrange(len(chromosome))
            allowed = position_candidate_map[pos]
            chromosome[pos] = random.choice(allowed)

        else:
            if len(chromosome) >= 2:
                i, j = random.sample(range(len(chromosome)), 2)
                chromosome[i], chromosome[j] = chromosome[j], chromosome[i]

        return chromosome

    def _repair(self, chromosome: list, position_candidate_map: list) -> list:
        """
        Sửa chromosome nếu:
        - gene không thuộc candidate
        - duplicate node
        """
        chromosome = chromosome.copy()
        used = set()

        for i in range(len(chromosome)):
            gene = chromosome[i]
            allowed = position_candidate_map[i]

            if gene not in allowed or gene in used:
                chromosome[i] = random.choice(allowed)

            used.add(chromosome[i])

        return chromosome