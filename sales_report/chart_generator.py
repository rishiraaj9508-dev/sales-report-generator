"""Generates and saves 4 sales charts using matplotlib."""

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

# Color theme
COLORS = {
    "dark_navy": "#1a1a2e",
    "navy": "#16213e",
    "blue": "#0f3460",
    "accent": "#e94560",
}
PALETTE = ["#0f3460", "#e94560", "#16213e", "#533483", "#e8a838", "#1a8fe3"]

plt.rcParams.update({
    "figure.facecolor": COLORS["dark_navy"],
    "axes.facecolor": COLORS["navy"],
    "axes.edgecolor": "#ffffff44",
    "axes.labelcolor": "white",
    "xtick.color": "white",
    "ytick.color": "white",
    "text.color": "white",
    "grid.color": "#ffffff22",
    "grid.linestyle": "--",
    "font.family": "DejaVu Sans",
})


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def monthly_revenue_bar(monthly: dict[str, dict], out_dir: str = "charts") -> str:
    """Bar chart of monthly revenue."""
    months = list(monthly.keys())
    revenues = [monthly[m]["revenue"] / 1000 for m in months]  # in $K

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(months, revenues, color=COLORS["blue"], edgecolor=COLORS["accent"], linewidth=0.8)

    # Highlight max bar
    max_idx = revenues.index(max(revenues))
    bars[max_idx].set_color(COLORS["accent"])

    ax.set_title("Monthly Revenue", fontsize=16, fontweight="bold", pad=15, color="white")
    ax.set_xlabel("Month", fontsize=12)
    ax.set_ylabel("Revenue ($K)", fontsize=12)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)

    legend_patches = [
        mpatches.Patch(color=COLORS["blue"], label="Revenue"),
        mpatches.Patch(color=COLORS["accent"], label="Peak Month"),
    ]
    ax.legend(handles=legend_patches, loc="upper left", framealpha=0.3,
              facecolor=COLORS["dark_navy"], edgecolor="white")

    # Value labels on bars
    for bar, val in zip(bars, revenues):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"${val:.0f}K", ha="center", va="bottom", fontsize=8, color="white")

    path = Path(out_dir) / "monthly_revenue.png"
    _save(fig, path)
    return str(path)


def category_pie(categories: dict[str, float], out_dir: str = "charts") -> str:
    """Pie chart of revenue by category."""
    labels = list(categories.keys())
    values = list(categories.values())
    colors = PALETTE[: len(labels)]

    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        values,
        labels=None,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        wedgeprops={"edgecolor": COLORS["dark_navy"], "linewidth": 2},
        pctdistance=0.82,
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(10)

    ax.legend(wedges, labels, title="Category", loc="lower center",
              bbox_to_anchor=(0.5, -0.08), ncol=len(labels),
              framealpha=0.3, facecolor=COLORS["dark_navy"], edgecolor="white",
              fontsize=10)
    ax.set_title("Revenue by Category", fontsize=16, fontweight="bold", pad=15, color="white")

    path = Path(out_dir) / "category_pie.png"
    _save(fig, path)
    return str(path)


def mom_trend_line(monthly: dict[str, dict], out_dir: str = "charts") -> str:
    """Month-over-month revenue trend line chart."""
    months = list(monthly.keys())
    revenues = [monthly[m]["revenue"] / 1000 for m in months]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(months, revenues, color=COLORS["accent"], linewidth=2.5,
            marker="o", markersize=7, markerfacecolor="white", markeredgecolor=COLORS["accent"],
            label="Revenue ($K)")
    ax.fill_between(months, revenues, alpha=0.15, color=COLORS["accent"])

    # Annotate each point
    for i, (m, v) in enumerate(zip(months, revenues)):
        ax.annotate(f"${v:.0f}K", (m, v), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=8, color="white")

    ax.set_title("Month-over-Month Revenue Trend", fontsize=16, fontweight="bold", pad=15, color="white")
    ax.set_xlabel("Month", fontsize=12)
    ax.set_ylabel("Revenue ($K)", fontsize=12)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    ax.legend(framealpha=0.3, facecolor=COLORS["dark_navy"], edgecolor="white")

    path = Path(out_dir) / "mom_trend.png"
    _save(fig, path)
    return str(path)


def top_products_hbar(top_prods: list[dict], out_dir: str = "charts") -> str:
    """Horizontal bar chart of top 5 products by revenue."""
    products = [p["product"] for p in reversed(top_prods)]
    revenues = [p["revenue"] / 1000 for p in reversed(top_prods)]
    bar_colors = [COLORS["accent"] if i == len(products) - 1 else COLORS["blue"]
                  for i in range(len(products))]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(products, revenues, color=bar_colors,
                   edgecolor="#ffffff33", linewidth=0.8, height=0.55)

    for bar, val in zip(bars, revenues):
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2,
                f"${val:.0f}K", va="center", fontsize=9, color="white")

    ax.set_title("Top 5 Products by Revenue", fontsize=16, fontweight="bold", pad=15, color="white")
    ax.set_xlabel("Total Revenue ($K)", fontsize=12)
    ax.set_ylabel("Product", fontsize=12)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)

    legend_patches = [
        mpatches.Patch(color=COLORS["accent"], label="#1 Product"),
        mpatches.Patch(color=COLORS["blue"], label="Other Top Products"),
    ]
    ax.legend(handles=legend_patches, framealpha=0.3,
              facecolor=COLORS["dark_navy"], edgecolor="white")

    path = Path(out_dir) / "top_products.png"
    _save(fig, path)
    return str(path)


def generate_all_charts(data: dict, out_dir: str = "charts") -> dict[str, str]:
    """Generate all 4 charts and return paths."""
    return {
        "monthly_revenue": monthly_revenue_bar(data["monthly"], out_dir),
        "category_pie": category_pie(data["categories"], out_dir),
        "mom_trend": mom_trend_line(data["monthly"], out_dir),
        "top_products": top_products_hbar(data["top_products"], out_dir),
    }
