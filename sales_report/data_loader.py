"""Loads sales data from JSON and computes aggregated metrics."""

import json
from pathlib import Path
from collections import defaultdict


def load_data(filepath: str = "data/sales_data.json") -> list[dict]:
    path = Path(filepath)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def monthly_totals(records: list[dict]) -> dict[str, dict]:
    """Returns dict keyed by month with total revenue and units_sold."""
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    totals: dict[str, dict] = defaultdict(lambda: {"revenue": 0.0, "units_sold": 0})
    for rec in records:
        totals[rec["month"]]["revenue"] += rec["revenue"]
        totals[rec["month"]]["units_sold"] += rec["units_sold"]
    # Return sorted by calendar order
    return {m: totals[m] for m in month_order if m in totals}


def category_breakdown(records: list[dict]) -> dict[str, float]:
    """Returns dict keyed by category with total revenue."""
    breakdown: dict[str, float] = defaultdict(float)
    for rec in records:
        breakdown[rec["category"]] += rec["revenue"]
    return dict(sorted(breakdown.items(), key=lambda x: x[1], reverse=True))


def top_products(records: list[dict], n: int = 5) -> list[dict]:
    """Returns top N products by total revenue as list of {product, revenue}."""
    product_revenue: dict[str, float] = defaultdict(float)
    for rec in records:
        product_revenue[rec["product"]] += rec["revenue"]
    sorted_products = sorted(product_revenue.items(), key=lambda x: x[1], reverse=True)
    return [{"product": p, "revenue": r} for p, r in sorted_products[:n]]


def region_split(records: list[dict]) -> dict[str, float]:
    """Returns dict keyed by region with total revenue."""
    split: dict[str, float] = defaultdict(float)
    for rec in records:
        split[rec["region"]] += rec["revenue"]
    return dict(sorted(split.items(), key=lambda x: x[1], reverse=True))


def compute_kpis(records: list[dict]) -> dict:
    """Returns high-level KPIs: total revenue, total units, best month."""
    total_revenue = sum(r["revenue"] for r in records)
    total_units = sum(r["units_sold"] for r in records)
    monthly = monthly_totals(records)
    best_month = max(monthly, key=lambda m: monthly[m]["revenue"])
    return {
        "total_revenue": total_revenue,
        "total_units": total_units,
        "best_month": best_month,
        "best_month_revenue": monthly[best_month]["revenue"],
    }


def load_all(filepath: str = "data/sales_data.json") -> dict:
    """Convenience function: load data and return all computed metrics."""
    records = load_data(filepath)
    return {
        "records": records,
        "monthly": monthly_totals(records),
        "categories": category_breakdown(records),
        "top_products": top_products(records),
        "regions": region_split(records),
        "kpis": compute_kpis(records),
    }
