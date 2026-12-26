from shelfcheck import study
from shelfcheck.sales import Line

DAY = 736800


def test_signs_use_nothing_from_the_future(shops, cfg):
    s = max(shops, key=lambda k: len(shops[k]))
    known = [x for x in shops[s] if x.day < DAY]
    assert len(known) < len(shops[s])
    assert study.signs(shops[s], DAY, cfg["visits"]) == study.signs(known, DAY, cfg["visits"])


def test_a_quiet_shop_goes_first(cfg):
    busy = [Line(DAY - i, f"o{i}", "a", 10.0) for i in range(1, 113)]
    quiet = [x for x in busy if x.day < DAY - 28]
    r = study.visits({"S1": busy, "S2": quiet}, DAY, cfg["visits"])
    assert [x["shop"] for x in r] == ["S2", "S1"] and r[0]["total"] == 0 and round(r[1]["total"], 6) == 1


def test_new_shops_are_not_judged(cfg):
    assert study.signs([Line(DAY - 40, "o", "a", 10.0)] * 5, DAY, cfg["visits"]) is None


def test_the_range_holds_the_result(shops, cfg):
    for r in study.watch(shops, cfg["visits"], study.last_day(shops))["rules"].values():
        assert r["range"][0] <= r["share"] <= r["range"][1]
