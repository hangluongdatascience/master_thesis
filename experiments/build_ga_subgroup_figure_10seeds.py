"""Build the Chapter 5 subgroup small-multiples figure from ten-seed results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ANALYSIS_DIR = Path("data/processed/analysis/ga_main_subgroups_10seeds")
FAILURE_DIR = Path("data/processed/analysis/ga_main_failure_cases_10seeds")
OUTPUT_PATH = Path(
    "overleaf/HangLT/Figures/Chapter5/5.7_group_small_multiples.png"
)


def plot_panel(ax, labels, improvement, worse, title) -> None:
    positions = np.arange(len(labels))
    width = 0.38
    bars_a = ax.bar(
        positions - width / 2,
        improvement,
        width,
        color="#2F6B9A",
        label="Cải thiện TB (%)",
    )
    bars_b = ax.bar(
        positions + width / 2,
        worse,
        width,
        color="#C84A4A",
        label="Xấu hơn cả 10 seed (%)",
    )
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xticks(positions, labels, fontsize=9)
    ax.set_ylabel("Tỷ lệ (%)")
    ax.grid(axis="y", alpha=0.25, linewidth=0.7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.bar_label(bars_a, fmt="%.1f", padding=2, fontsize=7)
    ax.bar_label(bars_b, fmt="%.1f", padding=2, fontsize=7)
    ax.set_ylim(0, max(max(improvement), max(worse)) * 1.22 + 0.5)


def main() -> None:
    route_length = pd.read_csv(FAILURE_DIR / "route_length_summary.csv")
    scope = pd.read_csv(ANALYSIS_DIR / "group_route_scope_10seeds.csv")
    distance = pd.read_csv(ANALYSIS_DIR / "group_distance_q_10seeds.csv")
    orders = pd.read_csv(ANALYSIS_DIR / "group_order_group_10seeds.csv")

    scope_order = ["inter_region", "intra_north", "intra_middle", "intra_south"]
    scope = scope.set_index("route_scope").loc[scope_order].reset_index()
    scope_labels = ["Liên vùng", "Nội vùng Bắc", "Nội vùng Trung", "Nội vùng Nam"]

    fig, axes = plt.subplots(2, 2, figsize=(13, 8), constrained_layout=True)
    plot_panel(
        axes[0, 0],
        route_length["num_nodes"].astype(str).tolist(),
        route_length["mean_improvement_pct"].tolist(),
        route_length["worse_all_pct"].tolist(),
        "Theo số node",
    )
    plot_panel(
        axes[0, 1],
        scope_labels,
        scope["mean_improvement_pct"].tolist(),
        scope["worse_all_pct"].tolist(),
        "Theo phạm vi địa lý",
    )
    plot_panel(
        axes[1, 0],
        distance["distance_quartile"].astype(str).tolist(),
        distance["mean_improvement_pct"].tolist(),
        distance["worse_all_pct"].tolist(),
        "Theo tứ phân vị khoảng cách",
    )
    plot_panel(
        axes[1, 1],
        ["1–2", "3–7", "8–36", ">36"],
        orders["mean_improvement_pct"].tolist(),
        orders["worse_all_pct"].tolist(),
        "Theo lượng đơn",
    )

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.035),
        ncol=2,
        frameon=False,
    )
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
