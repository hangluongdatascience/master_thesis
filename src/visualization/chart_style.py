"""Reusable thesis chart style, aligned with docs/chart_style_skills.md."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

COLORS = {
    "primary": "#163E64", "secondary": "#2F6F9F", "light_blue": "#4F8FC0",
    "pale_blue": "#DCEAF4", "reference": "#C9D0D6", "danger": "#C94C4C",
    "text": "#20252B", "muted_text": "#5B616A", "axis": "#AAB2BD",
    "grid": "#D9DEE3", "background": "#FFFFFF",
}
SOURCE = "Nguồn: Tác giả tổng hợp từ dữ liệu nghiên cứu đã biến đổi."


def vn_number(value, decimals=0):
    if value is None or not np.isfinite(value):
        return "—"
    return f"{value:,.{decimals}f}".translate(str.maketrans({",": ".", ".": ","}))


def apply_chart_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": 10, "axes.labelcolor": COLORS["text"],
        "text.color": COLORS["text"], "xtick.color": COLORS["text"],
        "ytick.color": COLORS["text"], "axes.edgecolor": COLORS["axis"],
        "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "figure.dpi": 110,
        "savefig.dpi": 300, "svg.fonttype": "none",
        "axes.prop_cycle": plt.cycler(color=[COLORS["primary"], COLORS["secondary"], COLORS["light_blue"]]),
    })


def figure(title, panels=1):
    fig, axes = plt.subplots(1, panels, figsize=(11, 6.5), squeeze=False)
    fig.suptitle(title, x=0.08, y=0.96, ha="left", fontsize=15, fontweight="bold")
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=COLORS["grid"], linestyle="--", linewidth=0.6, alpha=0.6)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: vn_number(x, 1 if abs(x) < 10 and x != int(x) else 0)))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: vn_number(x, 1 if abs(x) < 10 and x != int(x) else 0)))
    return fig, axes.ravel()


def bars(ax, labels, values, horizontal=False, color=None, decimals=0):
    color = color or COLORS["secondary"]
    positions = np.arange(len(labels))
    values = np.asarray(values, dtype=float)
    if horizontal:
        artists = ax.barh(positions, values, color=color, height=0.68)
        ax.set_yticks(positions, labels)
        ax.invert_yaxis()
        ax.grid(False, axis="y")
        ax.grid(axis="x", color=COLORS["grid"], linestyle="--", linewidth=0.6, alpha=0.6)
        ax.set_xlim(0, max(float(np.nanmax(values)) * 1.28, 1))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: vn_number(x)))
    else:
        artists = ax.bar(positions, values, color=color, width=0.66)
        ax.set_xticks(positions, labels)
        ax.set_ylim(0, max(float(np.nanmax(values)) * 1.2, 1))
    ax.bar_label(artists, labels=[vn_number(x, decimals) for x in values], padding=4, fontsize=9)
    return artists


def save_and_show(fig, directory, stem, note="", source=SOURCE):
    """Export publication assets, then display the actual figure in the notebook."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    fig.text(0.08, 0.035, source + ("\n" + note if note else ""), fontsize=8, color=COLORS["muted_text"])
    fig.tight_layout(rect=(0.025, 0.105, 0.98, 0.88), w_pad=3)
    for extension in ("png", "svg"):
        fig.savefig(directory / f"{stem}.{extension}", dpi=300, facecolor="white")
    plt.show()
    plt.close(fig)
