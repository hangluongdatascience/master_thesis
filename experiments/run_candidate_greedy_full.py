"""Run a deterministic same-candidate-space nearest-neighbor baseline."""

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
from src.core.candidate_greedy_runner import evaluate_candidate_nearest_neighbor
from src.data.build_lookup import build_location_dict, build_region_lookup
from src.data.load_data import load_locations, load_routes
from src.utils.distance import build_distance_matrix
from src.utils.operational_penalty import estimate_operational_lookups
from src.utils.route_filter import filter_valid_routes


OUTPUT_DIR = Path("data/processed/candidate_nearest_neighbor_full")
METHOD_NAME = "candidate_nearest_neighbor_full_lc25_lt75"
LAMBDA_CAPACITY = 25.0
LAMBDA_TIME = 75.0
EXPECTED_ROUTES = 919_366


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def shard_paths(shard_number: int) -> tuple[Path, Path, Path]:
    shard_dir = OUTPUT_DIR / "shards" / f"shard_{shard_number:03d}"
    return (
        shard_dir / "results.csv",
        shard_dir / "summary.csv",
        shard_dir / "complete.json",
    )


def run_shard(
    shard_number,
    shard_df,
    location_dict,
    region_lookup,
    objective_config,
):
    started = time.time()
    results = evaluate_candidate_nearest_neighbor(
        route_df=shard_df,
        location_dict=location_dict,
        region_lookup=region_lookup,
        objective_config=objective_config,
        method_name=METHOD_NAME,
    ).sort_values("row_id")
    return shard_number, results, time.time() - started


def valid_completed_shard(shard_number: int, expected_rows: int) -> bool:
    results_path, summary_path, marker_path = shard_paths(shard_number)
    if not (results_path.exists() and summary_path.exists() and marker_path.exists()):
        return False
    marker = json.loads(marker_path.read_text(encoding="utf-8"))
    return marker.get("num_result_rows") == expected_rows


def split_dataframe(frame: pd.DataFrame, num_shards: int) -> list[pd.DataFrame]:
    chunk_size = (len(frame) + num_shards - 1) // num_shards
    return [
        frame.iloc[start : start + chunk_size]
        for start in range(0, len(frame), chunk_size)
    ]


def main() -> None:
    total_start = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    max_workers = min(int(os.getenv("BASELINE_MAX_WORKERS", "16")), os.cpu_count() or 4)

    locations = load_locations("data/raw/df_location_encoded.csv")
    all_routes = load_routes("data/raw/df_raw_encoded.csv")
    valid_routes = filter_valid_routes(all_routes).sort_index()
    if len(valid_routes) != EXPECTED_ROUTES:
        raise ValueError(
            f"Expected {EXPECTED_ROUTES} valid routes, found {len(valid_routes)}"
        )

    location_dict = build_location_dict(locations)
    region_lookup = build_region_lookup(locations)
    node_index, distance_matrix = build_distance_matrix(location_dict)
    operational_lookups = estimate_operational_lookups(all_routes, location_dict)
    objective_config = {
        **operational_lookups,
        "lambda_capacity": LAMBDA_CAPACITY,
        "lambda_time": LAMBDA_TIME,
        "node_index": node_index,
        "distance_matrix": distance_matrix,
    }

    shards = split_dataframe(valid_routes, max_workers)
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": METHOD_NAME,
        "deterministic": True,
        "num_routes": len(valid_routes),
        "num_shards": len(shards),
        "max_workers": max_workers,
        "lambda_capacity": LAMBDA_CAPACITY,
        "lambda_time": LAMBDA_TIME,
        "selection_rule": "nearest allowed candidate from the previously selected node",
        "python": sys.version,
        "platform": platform.platform(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
    }
    write_json(OUTPUT_DIR / "run_manifest.json", manifest)

    pending = [
        shard_number
        for shard_number, shard in enumerate(shards)
        if not valid_completed_shard(shard_number, len(shard))
    ]
    print(
        f"Routes={len(valid_routes)}, shards={len(shards)}, workers={max_workers}, "
        f"pending={len(pending)}"
    )

    if pending:
        shard_errors = []
        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(
                    run_shard,
                    shard_number,
                    shards[shard_number],
                    location_dict,
                    region_lookup,
                    objective_config,
                ): shard_number
                for shard_number in pending
            }
            for future in as_completed(futures):
                requested_shard = futures[future]
                try:
                    shard_number, results, runtime = future.result()
                except Exception as error:
                    shard_errors.append((requested_shard, str(error)))
                    print(f"FAILED shard {requested_shard:03d}: {error}")
                    continue
                results_path, summary_path, marker_path = shard_paths(shard_number)
                summary = build_summary(results)
                summary.insert(0, "method", METHOD_NAME)
                summary.insert(1, "shard", shard_number)
                summary["wall_runtime_sec"] = runtime
                save_results(results, summary, results_path, summary_path)
                write_json(
                    marker_path,
                    {
                        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                        "shard": shard_number,
                        "num_result_rows": len(results),
                        "wall_runtime_sec": runtime,
                    },
                )
                print(
                    f"Completed shard {shard_number:03d}: rows={len(results)}, "
                    f"runtime={runtime:.2f}s"
                )
                del results
        if shard_errors:
            raise RuntimeError(f"Failed shards: {shard_errors}")

    result_frames = []
    for shard_number, shard in enumerate(shards):
        results_path, _, marker_path = shard_paths(shard_number)
        if not valid_completed_shard(shard_number, len(shard)):
            raise RuntimeError(f"Incomplete shard {shard_number}")
        result_frames.append(pd.read_csv(results_path))

    full_results = pd.concat(result_frames, ignore_index=True).sort_values("row_id")
    full_summary = build_summary(full_results)
    full_summary.insert(0, "method", METHOD_NAME)
    full_summary.insert(1, "sample_scope", "full valid routes")
    full_summary.insert(2, "lambda_capacity", LAMBDA_CAPACITY)
    full_summary.insert(3, "lambda_time", LAMBDA_TIME)
    full_summary["wall_runtime_sec"] = time.time() - total_start
    save_results(
        full_results,
        full_summary,
        OUTPUT_DIR / "results.csv",
        OUTPUT_DIR / "summary.csv",
    )
    write_json(
        OUTPUT_DIR / "complete.json",
        {
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "method": METHOD_NAME,
            "num_result_rows": len(full_results),
            "num_shards": len(shards),
            "wall_runtime_sec": time.time() - total_start,
        },
    )
    print(full_summary.to_string(index=False))
    print(f"Completed baseline in {time.time() - total_start:.2f}s")


if __name__ == "__main__":
    main()
