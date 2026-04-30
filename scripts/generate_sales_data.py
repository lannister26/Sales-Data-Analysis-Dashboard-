from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "sales_transactions_raw.csv"
CLEAN_PATH = ROOT / "data" / "processed" / "sales_transactions_clean.csv"
SUMMARY_PATH = ROOT / "data" / "processed" / "sales_summary.json"
DASHBOARD_DATA_PATH = ROOT / "dashboard" / "data.js"


random.seed(42)


@dataclass(frozen=True)
class Product:
    name: str
    category: str
    unit_cost: float
    unit_price: float
    popularity: float


PRODUCTS = [
    Product("Apex Laptop Pro 14", "Technology", 740, 1199, 0.08),
    Product("Apex Laptop Air 13", "Technology", 560, 899, 0.07),
    Product("Nova Bluetooth Speaker", "Electronics", 32, 79, 0.08),
    Product("Nova Noise-Cancel Headphones", "Electronics", 76, 179, 0.07),
    Product("Pulse Smartwatch", "Electronics", 84, 199, 0.06),
    Product("Ergo Office Chair", "Furniture", 128, 279, 0.06),
    Product("Atlas Standing Desk", "Furniture", 260, 549, 0.04),
    Product("Modular Bookshelf", "Furniture", 90, 209, 0.05),
    Product("Core Cotton Hoodie", "Apparel", 18, 49, 0.08),
    Product("Core Performance Tee", "Apparel", 7, 24, 0.09),
    Product("Urban Running Shoes", "Apparel", 34, 89, 0.07),
    Product("BrewMaster Coffee Maker", "Home", 46, 119, 0.05),
    Product("ChefMate Cookware Set", "Home", 62, 159, 0.04),
    Product("PureAir Mini Purifier", "Home", 52, 139, 0.05),
    Product("TrailPro Backpack", "Outdoor", 22, 64, 0.06),
    Product("HydroSteel Bottle", "Outdoor", 6, 22, 0.10),
]

REGIONS = {
    "North": ["New York", "Boston", "Philadelphia", "Pittsburgh"],
    "South": ["Atlanta", "Dallas", "Austin", "Miami"],
    "West": ["Los Angeles", "San Francisco", "Seattle", "Denver"],
    "Central": ["Chicago", "Minneapolis", "St. Louis", "Detroit"],
}

CHANNELS = ["Online", "Retail", "Partner", "Inside Sales"]
CUSTOMER_SEGMENTS = ["Consumer", "Small Business", "Enterprise"]
PAYMENT_METHODS = ["Credit Card", "UPI", "Net Banking", "Corporate Invoice", "Wallet"]


def daterange(start: date, end: date):
    cursor = start
    while cursor <= end:
        yield cursor
        cursor += timedelta(days=1)


def weighted_choice(items, weights):
    return random.choices(items, weights=weights, k=1)[0]


def seasonality_factor(day: date) -> float:
    holiday_lift = 1.0
    if day.month in (10, 11, 12):
        holiday_lift += 0.42
    if day.month in (6, 7):
        holiday_lift += 0.16
    weekday_lift = 1.18 if day.weekday() in (4, 5) else 0.93 if day.weekday() == 0 else 1.0
    trend = 1 + ((day - date(2023, 1, 1)).days / 1095) * 0.28
    return holiday_lift * weekday_lift * trend


def generate_raw_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    order_counter = 10000
    customer_ids = [f"CUST-{i:05d}" for i in range(1, 1351)]

    for day in daterange(date(2023, 1, 1), date(2025, 12, 31)):
        base_orders = random.randint(4, 13)
        order_count = max(1, round(base_orders * seasonality_factor(day)))
        for _ in range(order_count):
            product = weighted_choice(PRODUCTS, [p.popularity for p in PRODUCTS])
            region = weighted_choice(list(REGIONS), [0.28, 0.24, 0.31, 0.17])
            city = random.choice(REGIONS[region])
            channel = weighted_choice(CHANNELS, [0.47, 0.31, 0.14, 0.08])
            segment = weighted_choice(CUSTOMER_SEGMENTS, [0.66, 0.24, 0.10])
            quantity = weighted_choice([1, 2, 3, 4, 5, 6, 8, 10], [0.40, 0.26, 0.14, 0.08, 0.05, 0.03, 0.025, 0.015])
            if segment == "Enterprise":
                quantity += random.choice([0, 2, 4, 6])

            discount = weighted_choice([0, 0.05, 0.10, 0.15, 0.20, 0.25], [0.45, 0.19, 0.16, 0.10, 0.07, 0.03])
            if day.month in (11, 12):
                discount = min(0.30, discount + random.choice([0, 0.05, 0.10]))

            return_rate = 0.035
            if product.category == "Apparel":
                return_rate += 0.035
            if channel == "Online":
                return_rate += 0.012
            order_status = "Returned" if random.random() < return_rate else "Completed"

            order_counter += 1
            gross_revenue = quantity * product.unit_price
            net_revenue = gross_revenue * (1 - discount)
            cogs = quantity * product.unit_cost
            profit = net_revenue - cogs
            shipping = max(4.99, round(3.5 + quantity * random.uniform(1.2, 3.2), 2))

            rows.append(
                {
                    "order_id": f"ORD-{order_counter}",
                    "order_date": day.isoformat(),
                    "customer_id": random.choice(customer_ids),
                    "customer_segment": segment,
                    "region": region,
                    "city": city,
                    "channel": channel,
                    "product_name": product.name,
                    "category": product.category,
                    "quantity": str(quantity),
                    "unit_price": f"{product.unit_price:.2f}",
                    "unit_cost": f"{product.unit_cost:.2f}",
                    "discount_pct": f"{discount:.2f}",
                    "shipping_cost": f"{shipping:.2f}",
                    "payment_method": random.choice(PAYMENT_METHODS),
                    "order_status": order_status,
                    "gross_revenue": f"{gross_revenue:.2f}",
                    "net_revenue": f"{net_revenue:.2f}",
                    "profit": f"{profit:.2f}",
                }
            )

    # Inject a small number of realistic data-quality defects for the cleaning story.
    dirty_rows = rows[:]
    for idx in random.sample(range(len(dirty_rows)), 28):
        dirty_rows[idx] = {**dirty_rows[idx], "discount_pct": ""}
    for idx in random.sample(range(len(dirty_rows)), 18):
        dirty_rows[idx] = {**dirty_rows[idx], "city": dirty_rows[idx]["city"].lower()}
    for idx in random.sample(range(len(dirty_rows)), 12):
        dirty_rows.append(dirty_rows[idx].copy())
    return dirty_rows


def parse_float(value: str, fallback: float = 0.0) -> float:
    if value is None or value == "":
        return fallback
    return float(value)


def clean_rows(raw_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    seen: set[str] = set()
    cleaned: list[dict[str, object]] = []
    city_lookup = {city.lower(): city for cities in REGIONS.values() for city in cities}

    for row in raw_rows:
        if row["order_id"] in seen:
            continue
        seen.add(row["order_id"])

        quantity = int(row["quantity"])
        unit_price = parse_float(row["unit_price"])
        unit_cost = parse_float(row["unit_cost"])
        discount_pct = parse_float(row["discount_pct"], fallback=0.0)
        shipping_cost = parse_float(row["shipping_cost"])
        gross_revenue = round(quantity * unit_price, 2)
        net_revenue = round(gross_revenue * (1 - discount_pct), 2)
        cogs = round(quantity * unit_cost, 2)
        profit = round(net_revenue - cogs - shipping_cost, 2)
        returned = row["order_status"] == "Returned"
        order_day = date.fromisoformat(row["order_date"])

        cleaned.append(
            {
                "order_id": row["order_id"],
                "order_date": row["order_date"],
                "year": order_day.year,
                "month": order_day.strftime("%Y-%m"),
                "quarter": f"{order_day.year}-Q{math.ceil(order_day.month / 3)}",
                "customer_id": row["customer_id"],
                "customer_segment": row["customer_segment"],
                "region": row["region"],
                "city": city_lookup.get(row["city"].lower(), row["city"].title()),
                "channel": row["channel"],
                "product_name": row["product_name"],
                "category": row["category"],
                "quantity": quantity,
                "unit_price": unit_price,
                "unit_cost": unit_cost,
                "discount_pct": discount_pct,
                "shipping_cost": shipping_cost,
                "payment_method": row["payment_method"],
                "order_status": row["order_status"],
                "gross_revenue": gross_revenue,
                "net_revenue": 0 if returned else net_revenue,
                "profit": round(-shipping_cost, 2) if returned else profit,
                "returned_flag": int(returned),
            }
        )
    return cleaned


def group_sum(rows: list[dict[str, object]], key: str) -> list[dict[str, object]]:
    result = defaultdict(lambda: {"revenue": 0.0, "profit": 0.0, "orders": 0, "units": 0, "returns": 0})
    for row in rows:
        bucket = result[row[key]]
        bucket["revenue"] += float(row["net_revenue"])
        bucket["profit"] += float(row["profit"])
        bucket["orders"] += 1
        bucket["units"] += int(row["quantity"])
        bucket["returns"] += int(row["returned_flag"])
    output = []
    for name, metrics in result.items():
        revenue = round(metrics["revenue"], 2)
        profit = round(metrics["profit"], 2)
        orders = metrics["orders"]
        output.append(
            {
                "name": name,
                "revenue": revenue,
                "profit": profit,
                "orders": orders,
                "units": metrics["units"],
                "margin_pct": round((profit / revenue) * 100, 1) if revenue else 0,
                "return_rate_pct": round((metrics["returns"] / orders) * 100, 1) if orders else 0,
            }
        )
    return sorted(output, key=lambda item: item["revenue"], reverse=True)


def build_summary(rows: list[dict[str, object]]) -> dict[str, object]:
    revenue = sum(float(r["net_revenue"]) for r in rows)
    profit = sum(float(r["profit"]) for r in rows)
    units = sum(int(r["quantity"]) for r in rows)
    returns = sum(int(r["returned_flag"]) for r in rows)
    customers = len({r["customer_id"] for r in rows})
    completed_orders = len(rows) - returns

    monthly = []
    for month, metrics in defaultdict(lambda: {"revenue": 0.0, "profit": 0.0, "orders": 0, "returns": 0}).items():
        monthly.append({"month": month, **metrics})

    by_month = defaultdict(lambda: {"revenue": 0.0, "profit": 0.0, "orders": 0, "returns": 0})
    for row in rows:
        bucket = by_month[row["month"]]
        bucket["revenue"] += float(row["net_revenue"])
        bucket["profit"] += float(row["profit"])
        bucket["orders"] += 1
        bucket["returns"] += int(row["returned_flag"])

    monthly = [
        {
            "month": month,
            "revenue": round(metrics["revenue"], 2),
            "profit": round(metrics["profit"], 2),
            "orders": metrics["orders"],
            "return_rate_pct": round(metrics["returns"] / metrics["orders"] * 100, 1),
        }
        for month, metrics in sorted(by_month.items())
    ]

    monthly_growth = []
    for idx, point in enumerate(monthly):
        previous_revenue = monthly[idx - 1]["revenue"] if idx else None
        growth = None if previous_revenue in (None, 0) else round(((point["revenue"] - previous_revenue) / previous_revenue) * 100, 1)
        monthly_growth.append({**point, "growth_pct": growth})

    top_products = group_sum(rows, "product_name")[:8]
    weak_products = sorted(group_sum(rows, "product_name"), key=lambda item: item["margin_pct"])[:5]
    customer_mix = group_sum(rows, "customer_segment")
    region_mix = group_sum(rows, "region")
    channel_mix = group_sum(rows, "channel")
    category_mix = group_sum(rows, "category")
    payment_mix = [{"name": k, "orders": v} for k, v in Counter(r["payment_method"] for r in rows).most_common()]

    insights = [
        "Online is the highest-revenue channel, but Retail delivers stronger margin stability because of lower return exposure.",
        "Technology and Electronics drive premium revenue, while Apparel needs tighter returns management because its return rate is above portfolio average.",
        "Q4 discounting increases order volume; the dashboard highlights where discount depth begins to dilute profit margin.",
        "Enterprise orders produce larger baskets, making them a strong target for account-based retention campaigns.",
    ]

    return {
        "kpis": {
            "revenue": round(revenue, 2),
            "profit": round(profit, 2),
            "orders": len(rows),
            "completed_orders": completed_orders,
            "units": units,
            "customers": customers,
            "average_order_value": round(revenue / completed_orders, 2),
            "profit_margin_pct": round(profit / revenue * 100, 1),
            "return_rate_pct": round(returns / len(rows) * 100, 1),
        },
        "monthly": monthly_growth,
        "top_products": top_products,
        "weak_products": weak_products,
        "category_mix": category_mix,
        "region_mix": region_mix,
        "channel_mix": channel_mix,
        "customer_mix": customer_mix,
        "payment_mix": payment_mix,
        "insights": insights,
    }


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    raw_rows = generate_raw_rows()
    cleaned = clean_rows(raw_rows)
    summary = build_summary(cleaned)

    write_csv(RAW_PATH, raw_rows)
    write_csv(CLEAN_PATH, cleaned)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    DASHBOARD_DATA_PATH.write_text(
        "window.SALES_DASHBOARD_DATA = "
        + json.dumps({"transactions": cleaned, "summary": summary}, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )

    print(f"Generated {len(raw_rows):,} raw rows")
    print(f"Generated {len(cleaned):,} cleaned rows")
    print(f"Dashboard data: {DASHBOARD_DATA_PATH}")


if __name__ == "__main__":
    main()
