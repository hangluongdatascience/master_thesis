"""Ve bieu do quy mo thi truong B2C va san luong giao dich, 2020-2025."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
B2C_REVENUE_USD_BILLION = [11.8, 13.7, 16.4, 20.5, 25.0, 31.0]
TRANSACTION_VOLUME_BILLION = [1.2, 1.5, 1.3, 2.2, 3.4, 3.9416]

OUTPUT_DIR = Path(__file__).resolve().parent / "figures"


def vi_decimal(value: float, _position: int | None = None) -> str:
    """Dinh dang so thap phan theo quy uoc tieng Viet."""
    return f"{value:.1f}".replace(".", ",")


def vi_data_label(value: float) -> str:
    """Giu hai chu so thap phan neu gia tri can do chinh xac cao hon."""
    decimals = 2 if abs(value - round(value, 1)) > 1e-9 else 1
    return f"{value:.{decimals}f}".replace(".", ",")


def add_value_labels(ax: plt.Axes, bars, suffix: str) -> None:
    """Them nhan gia tri tren dau moi cot."""
    for bar in bars:
        value = bar.get_height()
        ax.annotate(
            f"{vi_data_label(value)} {suffix}",
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="semibold",
        )


def add_growth_labels(ax: plt.Axes, bars, values: list[float]) -> None:
    """Them toc do tang truong nam sau so voi nam truoc tren cac cot."""
    for index, bar in enumerate(bars):
        if index == 0:
            continue
        growth_pct = (values[index] / values[index - 1] - 1) * 100
        ax.annotate(
            f"+{vi_decimal(growth_pct)}% YoY",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 24),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            color="#2F6F9F",
        )


def main() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titleweight": "bold",
            "axes.labelcolor": "#30343B",
            "xtick.color": "#30343B",
            "ytick.color": "#30343B",
        }
    )

    fig, (ax_revenue, ax_volume) = plt.subplots(
        2,
        1,
        figsize=(11, 8),
        sharex=True,
        gridspec_kw={"height_ratios": [1, 1], "hspace": 0.22},
    )

    revenue_bars = ax_revenue.bar(
        YEARS,
        B2C_REVENUE_USD_BILLION,
        width=0.62,
        color="#163E64",
        edgecolor="white",
        linewidth=0.8,
    )
    ax_revenue.set_ylabel("Tỷ USD")
    ax_revenue.set_ylim(0, 35.5)
    ax_revenue.yaxis.set_major_formatter(FuncFormatter(vi_decimal))
    ax_revenue.set_title("Quy mô thị trường thương mại điện tử B2C")
    add_value_labels(ax_revenue, revenue_bars, "tỷ USD")
    add_growth_labels(ax_revenue, revenue_bars, B2C_REVENUE_USD_BILLION)

    volume_bars = ax_volume.bar(
        YEARS,
        TRANSACTION_VOLUME_BILLION,
        width=0.62,
        color="#4F8FC0",
        edgecolor="white",
        linewidth=0.8,
    )
    ax_volume.set_ylabel("Tỷ đơn vị giao dịch")
    ax_volume.set_xlabel("Năm")
    ax_volume.set_ylim(0, 4.6)
    ax_volume.yaxis.set_major_formatter(FuncFormatter(vi_decimal))
    ax_volume.set_title("Số lượng đơn hàng/sản phẩm giao dịch")
    ax_volume.set_xticks(YEARS)
    ax_volume.set_xticklabels([str(year) for year in YEARS])
    add_value_labels(ax_volume, volume_bars, "tỷ")

    for ax in (ax_revenue, ax_volume):
        ax.grid(axis="y", linestyle="--", linewidth=0.7, alpha=0.35)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#AAB2BD")
        ax.spines["bottom"].set_color("#AAB2BD")

    fig.suptitle(
        "Quy mô B2C Việt Nam tăng hơn 2,6 lần trong giai đoạn 2020–2025",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.015,
        "Nguồn: Tổng hợp của tác giả từ các nguồn được trích dẫn trong luận văn.",
        ha="center",
        fontsize=9,
        color="#5B616A",
        style="italic",
    )
    fig.subplots_adjust(top=0.90, bottom=0.10, left=0.11, right=0.97)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    png_path = OUTPUT_DIR / "ecommerce_b2c_market_2020_2025.png"
    svg_path = OUTPUT_DIR / "ecommerce_b2c_market_2020_2025.svg"
    fig.savefig(png_path, dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(svg_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    print(f"Da tao: {png_path}")
    print(f"Da tao: {svg_path}")


if __name__ == "__main__":
    main()
