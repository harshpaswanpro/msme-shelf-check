"""One client: what changed, and is it one product or the whole shelf?"""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from math import log

from .sales import Line

FINDING = {
    "one": "One product explains most of the drop",
    "shelf": "The whole shelf fell, because fewer orders came in",
    "price": "The whole shelf fell, because each order is worth less",
    "stopped": "The shop stopped selling",
    "steady": "Sales did not fall",
}


def totals(lines: list[Line], start: int, end: int) -> tuple[dict[str, float], int]:
    """Sales by product and number of orders, from start up to but not including end."""
    sales, orders = defaultdict(float), set()
    for x in lines:
        if start <= x.day < end:
            sales[x.product] += x.amount
            orders.add(x.order)
    return dict(sales), len(orders)


def check(lines: list[Line], end: int, cfg: dict) -> dict:
    """Compares the last half with the one before it."""
    n = cfg["days"]
    a, oa = totals(lines, end - 2 * n, end - n)
    b, ob = totals(lines, end - n, end)
    before, after = sum(a.values()), sum(b.values())
    if not before:
        raise ValueError(f"no sales between {date.fromordinal(end - 2 * n)} and {date.fromordinal(end - n - 1)}, so there is nothing to compare with")
    products = [{"product": p, "before": round(a.get(p, 0), 2), "after": round(b.get(p, 0), 2)} for p in a.keys() | b.keys()]
    products.sort(key=lambda r: (r["after"] - r["before"], r["product"]))
    drop, worst = before - after, products[0]
    r = {"before": round(before, 2), "after": round(after, 2), "change": round(after / before - 1, 4), "orders": [oa, ob], "products": products, "end": str(date.fromordinal(end - 1)),
         "worst": worst["product"], "worst_share": None, "orders_share": None, "best_seller_fell_most": False}
    if after > (1 - cfg["fell"]) * before:
        return r | {"finding": "steady"}
    r["worst_share"] = round((worst["before"] - worst["after"]) / drop, 4)
    r["best_seller_fell_most"] = worst["before"] == max(p["before"] for p in products)
    if not after:
        return r | {"finding": "stopped"}
    # sales = orders x sales per order, so the logs add up and the drop splits cleanly in two
    r["orders_share"] = round(log(ob / oa) / log(after / before), 4)
    return r | {"finding": "one" if r["worst_share"] >= cfg["one_product"] else "shelf" if r["orders_share"] >= 0.5 else "price"}


def plan(result: dict, plans: dict, start: date) -> list[dict]:
    """The standard steps for this finding, with dates."""
    steps = plans["shelf" if result["finding"] == "stopped" else result["finding"]]
    return [{**{k: str(s[k]).format(product=result["worst"]) for k in ("step", "owner", "measure")}, "due": str(date.fromordinal(start.toordinal() + s["days"]))} for s in steps]
