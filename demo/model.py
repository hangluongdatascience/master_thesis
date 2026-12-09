"""Data and traces for the public demo and the local validation mode."""

import csv
import json
from pathlib import Path
import random
import re

import numpy as np

from src.core.candidate_greedy_runner import candidate_nearest_neighbor_route
from src.models.basic_ga import GeneticAlgorithm
from src.models.hybrid_genetic_search import HybridGeneticSearch
from src.utils.candidate_utils import build_position_candidate_map


ROOT = Path(__file__).resolve().parents[1]
REGIONS = ("north", "middle", "south")
COMMON_WEIGHTS = (25, 75)


def catalog():
    locations, regions = {}, {}
    with (ROOT / "data/raw/df_location_encoded.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            code = row["logistic_node"]
            if not re.fullmatch(r"[HS]\d+", code):
                raise ValueError("Mã node không hợp lệ.")
            pair = re.sub(r"np\.float64\(([^)]+)\)", r"\1", row["latlong"])
            locations[code] = tuple(map(float, pair.strip("()").split(",")))
            regions[code] = row["region"]
    return locations, regions


def load_public_sample():
    source = Path(__file__).with_name("public_distances.json")
    payload = json.loads(source.read_text(encoding="utf-8"))
    regions = {node["code"]: node["region"] for node in payload["nodes"]}
    index = {node: i for i, node in enumerate(regions)}
    samples = {region: [node for node in regions if regions[node] == region] for region in REGIONS}
    haversine = np.asarray(payload["haversine"], dtype=float)
    roads = np.asarray(payload["road_km"], dtype=float)
    return regions, index, haversine, roads, samples


def sample_nodes(regions):
    """Allocate the 10% budget by largest remainder and sample reproducibly."""
    pools = {}
    for node, region in sorted(regions.items()):
        pools.setdefault(region, []).append(node)
    budget = round(len(regions) * 0.10)
    shares = {region: len(pool) * budget / len(regions) for region, pool in pools.items()}
    quotas = {region: int(share) for region, share in shares.items()}
    remaining = budget - sum(quotas.values())
    for region in sorted(shares, key=lambda r: (quotas[r] - shares[r], r))[:remaining]:
        quotas[region] += 1
    rng = random.Random(42)
    samples = {}
    for region, pool in pools.items():
        hubs = [node for node in pool if node.startswith("H")]
        socs = [node for node in pool if node.startswith("S")]
        quota = quotas[region]
        soc_quota = min(len(socs), quota, max(1, round(quota * len(socs) / len(pool))))
        soc_quota = max(soc_quota, quota - len(hubs))
        samples[region] = sorted(
            rng.sample(hubs, quota - soc_quota) + rng.sample(socs, soc_quota)
        )
    return samples


def road_distances(node_index):
    from numpy import full, nan

    matrix = full((len(node_index), len(node_index)), nan)
    with (ROOT / "confidential_real_data/real_data/road_distances_full.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        for row in csv.DictReader(stream):
            origin = node_index.get(row["origin_encoded_name"])
            destination = node_index.get(row["destination_encoded_name"])
            if origin is not None and destination is not None and row["distance_m"]:
                matrix[origin, destination] = float(row["distance_m"]) / 1000
    return matrix


class SearchTrace:
    def __init__(self, **options):
        super().__init__(**options)
        self.events = {}
        self.tournaments = []
        self.details = {}

    def remember(self, stage, before, after):
        if stage not in self.events or (self.events[stage][0] == self.events[stage][1] and before != after):
            self.events[stage] = (before, after)
            return True
        return False

    def replay_rng(self):
        replay = random.Random()
        replay.setstate(self._rng.getstate())
        return replay

    def _crossover(self, parent1, parent2):
        if "Lai ghép" in self.events:
            return super()._crossover(parent1, parent2)
        replay = self.replay_rng()
        draws = [replay.random() for _ in parent1]
        children = super()._crossover(parent1, parent2)
        self.events["Lai ghép"] = ([parent1[:], parent2[:]], [child[:] for child in children])
        self.details["Lai ghép"] = draws
        return children

    def _mutate(self, chromosome, candidates):
        operation = self.replay_rng().choice(["replace", "swap"])
        child = super()._mutate(chromosome, candidates)
        if self.remember("Đột biến", [chromosome[:]], [child[:]]):
            self.details["Đột biến"] = operation
        return child

    def _repair(self, chromosome, candidates):
        child = super()._repair(chromosome, candidates)
        if self.remember("Sửa tính hợp lệ", [chromosome[:]], [child[:]]):
            issues = []
            for i, node in enumerate(chromosome):
                if node not in candidates[i]:
                    issues.append(f"Gen {i + 1} ({node}) nằm ngoài tập C{i + 1}")
                if node in chromosome[:i]:
                    issues.append(f"Gen {i + 1} ({node}) bị trùng")
            self.details["Sửa tính hợp lệ"] = issues
        return child


class TracedGA(SearchTrace, GeneticAlgorithm):
    def _tournament_selection(self, scored_population):
        if "Lai ghép" in self.events:
            return super()._tournament_selection(scored_population)
        competitors = self.replay_rng().sample(scored_population, self.tournament_size)
        parent = super()._tournament_selection(scored_population)
        self.tournaments = [*self.tournaments[-1:], (competitors, parent)]
        if self.remember("Giữ tinh hoa", [], [item[0][:] for item in scored_population[:self.elitism_size]]):
            self.details["Giữ tinh hoa"] = [item[1]["fitness"] for item in scored_population[:self.elitism_size]]
        return parent


class TracedHGS(SearchTrace, HybridGeneticSearch):
    def _biased_tournament(self, ranked):
        if "Lai ghép" in self.events:
            return super()._biased_tournament(ranked)
        competitors = self.replay_rng().sample(ranked, min(self.tournament_size, len(ranked)))
        parent = super()._biased_tournament(ranked)
        self.tournaments = [*self.tournaments[-1:], (competitors, parent)]
        return parent

    def _local_search(self, chromosome, candidates, evaluate_cached, lambda_capacity, lambda_time):
        child = super()._local_search(chromosome, candidates, evaluate_cached, lambda_capacity, lambda_time)
        if self.remember("Tìm kiếm cục bộ", [chromosome[:]], [child[:]]):
            self.details["Tìm kiếm cục bộ"] = (
                lambda_capacity, lambda_time,
                self._search_fitness(evaluate_cached(chromosome), lambda_capacity, lambda_time),
                self._search_fitness(evaluate_cached(child), lambda_capacity, lambda_time),
            )
        return child

    def _select_survivors(self, scored):
        survivors = super()._select_survivors(scored)
        if self.remember("Chọn cá thể sống sót", [], [survivors[0][:]]):
            retained = min(
                (item for item in scored if item["chromosome"] == survivors[0]),
                key=lambda item: item["search_fitness"],
            )
            self.details["Chọn cá thể sống sót"] = retained["search_fitness"]
        return survivors


def compare_routes(route, capacity_weight, time_weight, demand, hours, locations, regions, index, distances, roads, samples):
    start, end = route[0], route[-1]
    sample = [node for nodes in samples.values() for node in nodes]
    candidates = build_position_candidate_map(
        route, sample, regions, exclude_nodes={start, end},
        region_candidate_lookup=samples,
    )
    from time import perf_counter

    rng = random.Random(85)
    options = {
        "location_dict": locations,
        "capacity_lookup": {node: rng.randint(45, 160) for node in locations},
        "node_waiting_lookup": {node: rng.randint(300, 3000) for node in locations},
        "default_sec_per_km": 48.0,
        "node_index": index,
        "distance_matrix": distances,
        "population_size": 50,
        "generations": 50,
        "random_seed": 42,
    }
    context = {"order_amount": demand, "time_limit_sec": hours * 3600}
    ga = TracedGA(**options, lambda_capacity=capacity_weight, lambda_time=time_weight)
    hgs = TracedHGS(**options, lambda_capacity=COMMON_WEIGHTS[0], lambda_time=COMMON_WEIGHTS[1])
    nn_steps = []

    def nn_trace(position, origin, available, chosen):
        ranked = sorted(available, key=lambda node: distances[index[origin], index[node]])
        nn_steps.append((position + 1, origin, chosen, len(ranked), [
            (node, float(distances[index[origin], index[node]])) for node in ranked[:5]
        ]))

    started = perf_counter()
    nn_route = candidate_nearest_neighbor_route(start, end, candidates, locations, index, distances, trace=nn_trace)
    nn_ms = (perf_counter() - started) * 1000
    started = perf_counter()
    ga_result = ga.run(start, end, candidates, context)
    ga_ms = (perf_counter() - started) * 1000
    started = perf_counter()
    hgs_result = hgs.run(start, end, candidates, context)
    hgs_ms = (perf_counter() - started) * 1000
    runtime = {"Ban đầu": "—", "NN": nn_ms, "GA": ga_ms, "HGS": hgs_ms}
    comparison = {}
    for name, solution in {"Ban đầu": route, "NN": nn_route, "GA": ga_result.best_route, "HGS": hgs_result.best_route}.items():
        metrics = hgs.evaluate_components(solution[1:-1], start, end, context)
        initial = comparison.get("Ban đầu", metrics)["distance"]
        metrics["improvement"] = (initial - metrics["distance"]) / initial * 100 if initial > 0 else "—"
        metrics["status"] = "Đạt" if max(metrics["capacity_penalty"], metrics["time_penalty"]) <= 1e-9 else "Chưa đạt"
        metrics["runtime_ms"] = runtime[name]
        metrics["travel_hours"] = hgs._route_time_sec(solution) / 3600
        road_km = float(sum(roads[index[a], index[b]] for a, b in zip(solution, solution[1:]))) if roads is not None else float("nan")
        metrics["road_km"] = road_km if np.isfinite(road_km) else "—"
        initial_road = comparison.get("Ban đầu", metrics)["road_km"]
        metrics["road_improvement"] = (
            (initial_road - road_km) / initial_road * 100
            if isinstance(initial_road, float) and initial_road > 0 and np.isfinite(road_km) else "—"
        )
        metrics["road_ratio"] = (
            road_km / metrics["distance"] if metrics["distance"] > 0 and np.isfinite(road_km) else "—"
        )
        metrics["alignment_gap"] = (
            metrics["road_improvement"] - metrics["improvement"]
            if isinstance(metrics["road_improvement"], float) and isinstance(metrics["improvement"], float) else "—"
        )
        comparison[name] = {"route": solution, **metrics}
    return comparison, nn_steps, (
        (ga.events, ga.tournaments, ga.details, ga_result.history_best_fitness, (capacity_weight, time_weight)),
        (hgs.events, hgs.tournaments, hgs.details, hgs_result.history_best_fitness, COMMON_WEIGHTS),
    )


def operating_distributions(regions, internal):
    """Return percentile curves for each route scope and node count."""
    groups = {(scope, size): ([], []) for scope in (*REGIONS, "inter") for size in range(2, 6)}
    if internal:
        codes = re.compile(r"[HS]\d+")
        route_format = re.compile(r"\[(?:\s*'[HS]\d+'\s*,?)+\]")
        source = ROOT / "data/raw/df_raw_encoded.csv"
        with source.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream)
            next(rows)
            for route, *values in rows:
                if not route_format.fullmatch(route):
                    continue
                nodes = codes.findall(route)
                if not 2 <= len(nodes) <= 5:
                    continue
                route_regions = {regions.get(node) for node in nodes}
                if None in route_regions:
                    continue
                scope = next(iter(route_regions)) if len(route_regions) == 1 else "inter"
                demand, time = groups[(scope, len(nodes))]
                if values[-1]:
                    orders = float(values[-1])
                    if np.isfinite(orders) and orders > 0:
                        demand.append(orders)
                components = [float(value) for value in values[:-1] if value]
                if all(np.isfinite(value) for value in components):
                    hours = sum(components) * 1.10 / 3600
                    if hours > 0:
                        time.append(hours)
    else:
        rng = np.random.default_rng(85)
        for (scope, size), (demand, time) in groups.items():
            demand.extend(rng.lognormal(np.log(80 + 5 * size), 0.52, 2000))
            typical_hours = (8.5 if scope == "inter" else 2.0) + 1.1 * (size - 2)
            time.extend(rng.lognormal(np.log(typical_hours), 0.38, 2000))
    return {
        group: tuple(np.percentile(values, np.arange(101)) for values in pair)
        for group, pair in groups.items() if all(pair)
    }


def noisy_operating_scenario(base_demand, base_hours, demand_noise_pct, time_noise_pct):
    # Keep the draws fixed so changing a slider isolates the effect of sigma.
    rng = random.Random(85)
    demand_factor = 1 + rng.gauss(0, 1) * demand_noise_pct / 100
    time_factor = 1 + rng.gauss(0, 1) * time_noise_pct / 100
    demand = max(1, round(float(base_demand) * demand_factor))
    hours = max(1 / 3600, float(base_hours) * time_factor)
    return demand, hours
