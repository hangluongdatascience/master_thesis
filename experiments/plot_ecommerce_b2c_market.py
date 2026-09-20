"""Compatibility entry point for the thesis chart stored under docs/."""

import runpy
from pathlib import Path


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "docs" / "plot_ecommerce_b2c_market.py"
)

runpy.run_path(str(SCRIPT_PATH), run_name="__main__")
