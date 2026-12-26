"""Two questions for real small shops: what does a drop look like, and which clients need a visit first?"""
from __future__ import annotations

import random
from collections import defaultdict
from datetime import date
from statistics import median

from .diagnose import check, totals
from .sales import Line

RULES = {
    "total": "Total sales fell most",
    "alive": "Most products stopped selling",
    "best": "Best seller fell most",
}


def last_day(shops: dict[str, list[Line]]) -> int:
    return max(x.day for lines in shops.values() for x in lines) + 1


def drops(shops: dict[str, list[Line]], cfg: dict, end: int) -> list[dict]:
    out = []
    for s, lines in shops.items():
        a, orders = totals(lines, end - 2 * cfg["days"], end - cfg["days"])
        if orders >= cfg["min_orders"] and len(a) >= cfg["min_products"]:
            out.append({"shop": s, **check(lines, end, cfg)})
    return out


def shape(found: list[dict]) -> dict:
    """How many drops are one product, and how many are the whole shelf."""
    fell = [r for r in found if r["finding"] != "steady"]
    going = [r for r in fell if r["finding"] != "stopped"]
    one = sum(r["finding"] == "one" for r in going)
    return {"shops": len(found), "fell": len(fell), "stopped": len(fell) - len(going), "judged": len(going), "one": one, "shelf": len(going) - one, "one_share": round(one / len(going), 4),
            "typical_worst": round(median(r["worst_share"] for r in going), 4), "typical_orders": round(median(r["orders_share"] for r in going), 4),
            "best_seller": round(sum(r["best_seller_fell_most"] for r in going) / len(going), 4)}


def signs(lines: list[Line], day: int, cfg: dict) -> dict | None:
    """What a consultant could know on this day. Uses nothing from the day itself onwards."""
    r, u = cfg["recent_days"], cfg["usual_days"]
    past = [x for x in lines if day - r - u <= x.day < day - r]
    if len(past) < cfg["min_lines"]:
        return None
    usual, _ = totals(past, day - r - u, day - r)
    now, _ = totals(lines, day - r, day)
    scale, best = r / u, max(usual, key=lambda p: (usual[p], p))
    whole = sum(usual.values())
    return {"usual": whole * scale, "total": sum(now.values()) / (whole * scale), "best": now.get(best, 0) / (usual[best] * scale), "alive": sum(v for p, v in usual.items() if p in now) / whole}


def visits(shops: dict[str, list[Line]], day: int, cfg: dict, rule: str = "total") -> list[dict]:
    """Every client with enough history, the most worrying first."""
    rows = [{"shop": s, **k} for s, lines in shops.items() if (k := signs(lines, day, cfg)) and k["usual"] > 0]
    return sorted(rows, key=lambda r: (r[rule], int(r["shop"][1:]) * 7919 % 1009 if r["shop"][1:].isdigit() else 0, r["shop"]))


def watch(shops: dict[str, list[Line]], cfg: dict, end: int) -> dict:
    """Every four weeks, visit one client in ten. How often was the visit needed?"""
    step, ahead = cfg["recent_days"], cfg["horizon_days"]
    first = min(x.day for lines in shops.values() for x in lines) + step + cfg["usual_days"]
    rounds, picks, seen, bad = [], defaultdict(list), 0, 0
    for day in range(first, end - ahead + 1, step):
        trouble = {}
        for r in visits(shops, day, cfg):
            nxt, _ = totals(shops[r["shop"]], day, day + ahead)
            trouble[r["shop"]] = sum(nxt.values()) * step / ahead <= cfg["bad"] * r["usual"]
        n = max(1, round(cfg["share"] * len(trouble)))
        rounds.append(n)
        seen, bad = seen + len(trouble), bad + sum(trouble.values())
        for rule in RULES:
            picks[rule] += [(r["shop"], trouble[r["shop"]]) for r in visits(shops, day, cfg, rule)[:n]]
    out = {"rounds": len(rounds), "clients_checked": seen, "visits": sum(rounds), "any": round(bad / seen, 4), "rules": {}}
    for rule, p in picks.items():
        out["rules"][rule] = {"needed": sum(t for _, t in p), "share": round(sum(t for _, t in p) / len(p), 4), "range": spread(p)}
    return out


def spread(picks: list[tuple[str, bool]], rounds: int = 1000, seed: int = 7) -> list[float]:
    """Likely range, from redrawing whole shops, because one shop can be picked in several rounds."""
    by = defaultdict(lambda: [0, 0])
    for s, t in picks:
        by[s][0] += t
        by[s][1] += 1
    rows, rng, draws = list(by.values()), random.Random(seed), []
    for _ in range(rounds):
        d = rng.choices(rows, k=len(rows))
        draws.append(sum(r[0] for r in d) / sum(r[1] for r in d))
    draws.sort()
    return [round(draws[int(rounds * 0.025)], 3), round(draws[int(rounds * 0.975) - 1], 3)]


def shelves(shops: dict[str, list[Line]], found: list[dict], cfg: dict, end: int, jars: int = 8, each: int = 2) -> list[dict]:
    """Shops for the page: clear cases where eight jars tell the story, with sales over the last half year at every week."""
    out, n = [], cfg["days"]
    for kind in ("one", "shelf"):
        for r in sorted((r for r in found if r["finding"] == kind and -0.7 <= r["change"] <= -0.25 and r["orders"][0] >= 40), key=lambda r: (-r["before"], r["shop"])):
            top = sorted(r["products"], key=lambda p: (-p["before"], p["product"]))[: jars - 1]
            clear = 0.65 <= r["worst_share"] <= 1 and r["worst"] in {p["product"] for p in top} if kind == "one" else r["worst_share"] <= 0.35
            if not clear or sum(p["before"] for p in top) < 0.7 * r["before"] or len(top) < 5:
                continue
            names = [p["product"] for p in top] + ([None] if len(r["products"]) > len(top) else [])
            weeks = []
            for t in range(end - n, end + 1, 7):
                sold, _ = totals(shops[r["shop"]], t - n, t)
                rest = sum(sold.values()) - sum(sold.get(p, 0) for p in names if p)
                weeks.append([round(round(sold.get(p, 0) if p else rest, 2)) for p in names])  # to 2 places first, so a half rounds the same on every Python
            order = list(range(len(names)))
            random.Random(r["shop"]).shuffle(order)
            out.append({"shop": r["shop"], "finding": kind, "change": r["change"], "worst_share": r["worst_share"], "orders": r["orders"], "worst": [names[i] for i in order].index(r["worst"]) if r["worst"] in names else None,
                        "rest": next((k for k, i in enumerate(order) if names[i] is None), None), "weeks": [[w[i] for i in order] for w in weeks]})
            if sum(x["finding"] == kind for x in out) == each:
                break
    return [x for pair in zip([x for x in out if x["finding"] == "shelf"], [x for x in out if x["finding"] == "one"], strict=True) for x in pair]


def run(shops: dict[str, list[Line]], cfg: dict) -> dict:
    end, d = last_day(shops), cfg["diagnosis"]
    found = drops(shops, d, end)
    also = {f"{100 * k:.0f}%": shape(drops(shops, d | {"one_product": k}, end))["one_share"] for k in (0.4, 0.5, 0.6)}
    quarter = shape(drops(shops, d | {"days": 91, "min_orders": 15}, end))
    return {"lines": sum(map(len, shops.values())), "all_shops": len(shops), "last_day": str(date.fromordinal(end - 1)), "drops": shape(found), "if_blame_starts_at": also, "quarters": quarter,
            "watch": watch(shops, cfg["visits"], end), "rules": RULES, "shelves": shelves(shops, found, d, end)}
