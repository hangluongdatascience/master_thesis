"""Run the adapted HGS on full data for the matched seeds 42--51.

Results are checkpointed by seed and shard.  Re-running the command skips
completed shards, so an interruption never discards a whole seed.
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.core.baseline_runner import build_summary, save_results
from src.core.hgs_runner import evaluate_hgs
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.distance import build_distance_matrix
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes, route_validity_summary


SEEDS = list(range(42, 52))
VARIANT = "hgs_adapted_lc25_lt75"
OUTPUT_DIR = Path("data/processed/hgs_multiseed_full")
BASE_HGS_CONFIG = {
    "population_size": int(os.getenv("HGS_POPULATION_SIZE", "50")),
    "generations": int(os.getenv("HGS_GENERATIONS", "50")),
    "offspring_size": int(os.getenv("HGS_OFFSPRING_SIZE", "50")),
    "crossover_rate": float(os.getenv("HGS_CROSSOVER_RATE", "0.9")),
    "mutation_rate": float(os.getenv("HGS_MUTATION_RATE", "0.1")),
    "elitism_size": 0,
    "tournament_size": int(os.getenv("HGS_TOURNAMENT_SIZE", "3")),
    "local_search_rate": float(os.getenv("HGS_LOCAL_SEARCH_RATE", "0.2")),
    "local_search_passes": int(os.getenv("HGS_LOCAL_SEARCH_PASSES", "2")),
    "local_search_candidates": int(
        os.getenv("HGS_LOCAL_SEARCH_CANDIDATES", "6")
    ),
    "diversity_weight": float(os.getenv("HGS_DIVERSITY_WEIGHT", "0.3")),
    "adaptive_penalty": os.getenv("HGS_ADAPTIVE_PENALTY", "1") == "1",
    "penalty_update_interval": int(
        os.getenv("HGS_PENALTY_UPDATE_INTERVAL", "5")
    ),
    "target_feasible_rate": float(
        os.getenv("HGS_TARGET_FEASIBLE_RATE", "0.5")
    ),
    "lambda_capacity": 25.0,
    "lambda_time": 75.0,
}


def selected_seeds() -> list[int]:
    raw = os.getenv("HGS_SEEDS")
    seeds = SEEDS if not raw else [int(value.strip()) for value in raw.split(",")]
    unsupported = sorted(set(seeds) - set(SEEDS))
    if unsupported:
        raise ValueError(f"Seeds outside the matched 42--51 range: {unsupported}")
    return seeds


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(path)


def split_dataframe(frame: pd.DataFrame, number_of_shards: int) -> list[pd.DataFrame]:
    indexes = np.array_split(np.arange(len(frame)), number_of_shards)
    return [frame.iloc[index] for index in indexes if len(index)]


def seed_paths(output_dir: Path, seed: int) -> tuple[Path, Path, Path, Path]:
    run_dir = output_dir / VARIANT / f"seed_{seed:03d}"
    stem = (
        f"{VARIANT}_full_p{BASE_HGS_CONFIG['population_size']}"
        f"_g{BASE_HGS_CONFIG['generations']}_seed{seed}"
    )
    return (
        run_dir,
        run_dir / f"{stem}_results.csv",
        run_dir / f"{stem}_summary.csv",
        run_dir / "complete.json",
    )


def shard_paths(run_dir: Path, shard_number: int) -> tuple[Path, Path]:
    shard_dir = run_dir / "shards"
    return (
        shard_dir / f"shard_{shard_number:04d}.csv",
        shard_dir / f"shard_{shard_number:04d}.complete.json",
    )


def run_shard(
    shard_number,
    shard_frame,
    location_dict,
    region_lookup,
    hgs_config,
    method_name,
):
    started = time.time()
    results = evaluate_hgs(
        shard_frame,
        location_dict,
        region_lookup,
        hgs_config,
        method_name=method_name,
    ).sort_values("row_id")
    return shard_number, results, time.time() - started


def main() -> None:
    total_start = time.time()
    seeds = selected_seeds()
    max_workers = min(
        int(os.getenv("HGS_MAX_WORKERS", "4")), os.cpu_count() or 4
    )
    number_of_shards = max(
        max_workers, int(os.getenv("HGS_NUM_SHARDS", "64"))
    )
    max_routes = int(os.getenv("HGS_MAX_ROUTES", "0"))
    output_dir = (
        OUTPUT_DIR
        if max_routes == 0
        else Path("data/processed/hgs_smoke") / f"first_{max_routes}"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    raw_routes = load_routes("data/raw/df_raw_encoded.csv")
    valid_routes = filter_valid_routes(raw_routes).sort_index()
    if max_routes > 0:
        valid_routes = valid_routes.iloc[:max_routes]
    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)
    node_index, distance_matrix = build_distance_matrix(location_dict)
    operational_lookups = estimate_operational_lookups(raw_routes, location_dict)
    shards = split_dataframe(valid_routes, min(number_of_shards, len(valid_routes)))

    route_validity_summary(raw_routes).to_csv(
        output_dir / "route_validity_summary.csv", index=False
    )
    write_json(
        output_dir / "run_manifest.json",
        {
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "method": "adapted HGS for position-specific candidate selection",
            "not_equivalent_to": "the original HGS-CVRP solver",
            "variant": VARIANT,
            "seeds": SEEDS,
            "selected_seeds": seeds,
            "base_hgs_config": BASE_HGS_CONFIG,
            "fixed_evaluation_objective": {
                "lambda_capacity": 25.0,
                "lambda_time": 75.0,
            },
            "number_of_routes": len(valid_routes),
            "max_routes_override": max_routes,
            "number_of_shards": len(shards),
            "max_workers": max_workers,
            "python": sys.version,
            "platform": platform.platform(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
        },
    )

    print(f"Routes: {len(valid_routes):,}")
    print(f"Seeds: {seeds}")
    print(f"Workers: {max_workers}; shards per seed: {len(shards)}")

    for seed in seeds:
        seed_start = time.time()
        run_dir, results_path, summary_path, seed_marker = seed_paths(
            output_dir, seed
        )
        if seed_marker.exists():
            print(f"Seed {seed}: complete marker exists; skipping")
            continue
        run_dir.mkdir(parents=True, exist_ok=True)
        method_name = (
            f"{VARIANT}_full_p{BASE_HGS_CONFIG['population_size']}"
            f"_g{BASE_HGS_CONFIG['generations']}_seed{seed}"
        )
        hgs_config = {
            **BASE_HGS_CONFIG,
            **operational_lookups,
            "node_index": node_index,
            "distance_matrix": distance_matrix,
            "random_seed": seed,
        }
        pending = []
        for shard_number, shard_frame in enumerate(shards):
            _, marker_path = shard_paths(run_dir, shard_number)
            if not marker_path.exists():
                pending.append((shard_number, shard_frame))
        print(
            f"Seed {seed}: {len(pending)}/{len(shards)} shards pending"
        )

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(
                    run_shard,
                    shard_number,
                    shard_frame,
                    location_dict,
                    region_lookup,
                    hgs_config,
                    method_name,
                )
                for shard_number, shard_frame in pending
            ]
            for future in as_completed(futures):
                shard_number, result, runtime = future.result()
                csv_path, marker_path = shard_paths(run_dir, shard_number)
                csv_path.parent.mkdir(parents=True, exist_ok=True)
                temporary = csv_path.with_suffix(".csv.tmp")
                result.to_csv(temporary, index=False)
                temporary.replace(csv_path)
                write_json(
                    marker_path,
                    {
                        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                        "seed": seed,
                        "shard_number": shard_number,
                        "num_rows": len(result),
                        "runtime_sec": runtime,
                    },
                )
                print(
                    f"Seed {seed}: shard {shard_number + 1}/{len(shards)} "
                    f"saved ({len(result):,} rows, {runtime:.1f}s)"
                )

        shard_csvs = [
            shard_paths(run_dir, number)[0] for number in range(len(shards))
        ]
        missing = [str(path) for path in shard_csvs if not path.exists()]
        if missing:
            raise RuntimeError(f"Missing completed shard files: {missing}")
        results = pd.concat(
            [pd.read_csv(path) for path in shard_csvs], ignore_index=True
        ).sort_values("row_id")
        if len(results) != len(valid_routes):
            raise RuntimeError(
                f"Seed {seed}: expected {len(valid_routes)} rows, got {len(results)}"
            )

        summary = build_summary(results)
        summary.insert(0, "method", method_name)
        summary.insert(
            1,
            "sample_scope",
            "full valid routes" if not max_routes else "smoke sample",
        )
        summary.insert(2, "variant_name", VARIANT)
        summary.insert(3, "experiment_seed", seed)
        for column in [
            "num_objective_evaluations",
            "final_population_diversity",
            "final_search_lambda_capacity",
            "final_search_lambda_time",
        ]:
            summary[f"avg_{column}"] = pd.to_numeric(
                results[column], errors="coerce"
            ).mean()
        summary["wall_runtime_sec"] = time.time() - seed_start
        save_results(results, summary, results_path, summary_path)
        write_json(
            seed_marker,
            {
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                "seed": seed,
                "num_result_rows": len(results),
                "num_failed_rows": int((~results["success"].astype(bool)).sum()),
                "results_path": str(results_path),
                "summary_path": str(summary_path),
                "wall_runtime_sec": time.time() - seed_start,
            },
        )
        print(f"Seed {seed} complete in {time.time() - seed_start:.1f}s")

    print(f"Requested work finished in {time.time() - total_start:.1f}s")


if __name__ == "__main__":
    main()
