"""Run the three thesis GA configurations on full data for seeds 42--61.

The script checkpoints at seed/configuration granularity. A run is skipped only
when its completion marker exists, so an interrupted CSV write is safely rerun.
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from experiments.run_ga_full import run_variant
from src.core.baseline_runner import build_summary, save_results
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes, route_validity_summary


SEEDS = list(range(42, 62))
OUTPUT_DIR = Path("data/processed/ga_multiseed_full")

BASE_GA_CONFIG = {
    "population_size": int(os.getenv("GA_POPULATION_SIZE", "50")),
    "generations": int(os.getenv("GA_GENERATIONS", "50")),
    "crossover_rate": float(os.getenv("GA_CROSSOVER_RATE", "0.9")),
    "mutation_rate": float(os.getenv("GA_MUTATION_RATE", "0.1")),
    "elitism_size": int(os.getenv("GA_ELITISM_SIZE", "2")),
    "tournament_size": int(os.getenv("GA_TOURNAMENT_SIZE", "3")),
}

VARIANTS = {
    "ga_distance_only": {"lambda_capacity": 0.0, "lambda_time": 0.0},
    "ga_capacity_time_lc25_lt75": {
        "lambda_capacity": 25.0,
        "lambda_time": 75.0,
    },
    "ga_capacity_time_lc50_lt50": {
        "lambda_capacity": 50.0,
        "lambda_time": 50.0,
    },
    "ga_capacity_time_lc50_lt100": {
        "lambda_capacity": 50.0,
        "lambda_time": 100.0,
    },
}


def selected_seeds() -> list[int]:
    raw = os.getenv("GA_SEEDS")
    seeds = SEEDS if not raw else [int(value.strip()) for value in raw.split(",")]
    unsupported = sorted(set(seeds) - set(SEEDS))
    if unsupported:
        raise ValueError(f"Seeds outside the preregistered 42--61 range: {unsupported}")
    return seeds


def selected_variants() -> list[str]:
    raw = os.getenv("GA_VARIANTS")
    variants = list(VARIANTS) if not raw else [value.strip() for value in raw.split(",")]
    unsupported = sorted(set(variants) - set(VARIANTS))
    if unsupported:
        raise ValueError(f"Unsupported variants: {unsupported}")
    return variants


def completion_paths(variant: str, seed: int) -> tuple[Path, Path, Path]:
    run_dir = OUTPUT_DIR / variant / f"seed_{seed:03d}"
    stem = (
        f"{variant}_full_p{BASE_GA_CONFIG['population_size']}"
        f"_g{BASE_GA_CONFIG['generations']}_seed{seed}"
    )
    return (
        run_dir / f"{stem}_results.csv",
        run_dir / f"{stem}_summary.csv",
        run_dir / "complete.json",
    )


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def main() -> None:
    total_start = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    seeds = selected_seeds()
    variants = selected_variants()
    pending = [
        (variant, seed)
        for variant in variants
        for seed in seeds
        if not completion_paths(variant, seed)[2].exists()
    ]

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seeds": SEEDS,
        "selected_seeds": seeds,
        "selected_variants": variants,
        "base_ga_config": BASE_GA_CONFIG,
        "variants": VARIANTS,
        "python": sys.version,
        "platform": platform.platform(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "logical_cpu_count": os.cpu_count(),
        "max_workers": int(os.getenv("GA_MAX_WORKERS", "4")),
    }
    write_json(OUTPUT_DIR / "run_manifest.json", manifest)

    print(f"Preregistered seeds: {SEEDS}")
    print(f"Selected seeds: {seeds}")
    print(f"Selected variants: {variants}")
    print(f"Pending runs: {len(pending)} / {len(seeds) * len(variants)}")
    if not pending:
        print("All selected runs already have completion markers.")
        return

    loc_df = load_locations("data/raw/df_location_encoded.csv")
    route_df = load_routes("data/raw/df_raw_encoded.csv")
    valid_route_df = filter_valid_routes(route_df).sort_index()
    route_validity_summary(route_df).to_csv(
        OUTPUT_DIR / "route_validity_summary.csv", index=False
    )

    location_dict = build_location_dict(loc_df)
    region_lookup = build_region_lookup(loc_df)
    print("Estimating operational proxy lookups once for all pending runs...")
    operational_lookups = estimate_operational_lookups(route_df, location_dict)

    for run_number, (variant, seed) in enumerate(pending, start=1):
        run_start = time.time()
        results_path, summary_path, marker_path = completion_paths(variant, seed)
        method_name = (
            f"{variant}_full_p{BASE_GA_CONFIG['population_size']}"
            f"_g{BASE_GA_CONFIG['generations']}_seed{seed}"
        )
        ga_config = {
            **BASE_GA_CONFIG,
            **operational_lookups,
            **VARIANTS[variant],
            "random_seed": seed,
        }

        print(
            f"[{run_number}/{len(pending)}] Starting {variant}, seed={seed}, "
            f"routes={len(valid_route_df)}"
        )
        results_df = run_variant(
            valid_route_df,
            location_dict,
            region_lookup,
            ga_config,
            method_name,
        ).sort_values("row_id")

        summary_df = build_summary(results_df)
        summary_df.insert(0, "method", method_name)
        summary_df.insert(1, "sample_scope", "full valid routes")
        summary_df.insert(2, "variant_name", variant)
        summary_df.insert(3, "experiment_seed", seed)
        summary_df.insert(4, "population_size", BASE_GA_CONFIG["population_size"])
        summary_df.insert(5, "generations", BASE_GA_CONFIG["generations"])
        summary_df.insert(6, "lambda_capacity", VARIANTS[variant]["lambda_capacity"])
        summary_df.insert(7, "lambda_time", VARIANTS[variant]["lambda_time"])
        summary_df["wall_runtime_sec"] = time.time() - run_start

        save_results(results_df, summary_df, results_path, summary_path)
        write_json(
            marker_path,
            {
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                "variant": variant,
                "seed": seed,
                "num_result_rows": len(results_df),
                "results_path": str(results_path),
                "summary_path": str(summary_path),
                "wall_runtime_sec": time.time() - run_start,
            },
        )
        print(f"Completed {variant}, seed={seed} in {time.time() - run_start:.2f}s")

    print(f"All requested runs completed in {time.time() - total_start:.2f}s")


if __name__ == "__main__":
    main()
