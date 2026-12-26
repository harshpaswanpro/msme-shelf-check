from datetime import date

import pytest

from shelfcheck.diagnose import check, plan
from shelfcheck.sales import Line

CFG = {"days": 10, "fell": 0.2, "one_product": 0.5}


def shop(before: dict, after: dict) -> list[Line]:
    """One order for each sale. The first half is days 1 to 10, the second days 11 to 20."""
    out = []
    for start, half in ((1, before), (11, after)):
        for p, amounts in half.items():
            out += [Line(start + i % 10, f"{start}{p}{i}", p, v) for i, v in enumerate(amounts)]
    return out


def test_one_product_to_blame():
    r = check(shop({"rice": [100] * 8, "dal": [100] * 4}, {"rice": [100] * 2, "dal": [100] * 4}), 21, CFG)
    assert (r["finding"], r["worst"], r["worst_share"], r["change"]) == ("one", "rice", 1.0, -0.5)
    assert r["best_seller_fell_most"]


def test_whole_shelf_because_of_fewer_orders():
    r = check(shop({p: [100] * 4 for p in "abcd"}, {p: [100] * 2 for p in "abcd"}), 21, CFG)
    assert r["finding"] == "shelf" and r["orders"] == [16, 8] and r["orders_share"] == 1.0 and r["worst_share"] == 0.25


def test_whole_shelf_because_orders_are_smaller():
    r = check(shop({p: [100] * 4 for p in "abcd"}, {p: [50] * 4 for p in "abcd"}), 21, CFG)
    assert r["finding"] == "price" and r["orders_share"] == 0


def test_steady_and_stopped():
    assert check(shop({"a": [100] * 5}, {"a": [90] * 5}), 21, CFG)["finding"] == "steady"
    assert check(shop({"a": [100] * 5}, {}), 21, CFG)["finding"] == "stopped"


def test_a_day_belongs_to_one_half_only():
    r = check([Line(10, "x", "a", 10), Line(11, "y", "a", 7), Line(0, "z", "a", 99), Line(21, "w", "a", 99)], 21, CFG)
    assert (r["before"], r["after"]) == (10, 7)


def test_nothing_to_compare_with():
    with pytest.raises(ValueError, match="nothing to compare"):
        check([Line(15, "x", "a", 10)], 21, CFG)


def test_every_finding_has_a_plan(cfg):
    for f in ("one", "shelf", "price", "steady", "stopped"):
        steps = plan({"finding": f, "worst": "rice"}, cfg["plans"], date(2026, 1, 1))
        assert steps and all("{" not in s["step"] + s["measure"] and s["due"] > "2026-01-01" for s in steps)
