"""Writes everything the study and the sample review produce."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import yaml

from . import chart, diagnose, sales, study, workbook


def config(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))
    d, v = cfg["diagnosis"], cfg["visits"]
    for name, x in (("diagnosis.fell", d["fell"]), ("diagnosis.one_product", d["one_product"]), ("visits.share", v["share"]), ("visits.bad", v["bad"])):
        if not 0 < x < 1:
            raise ValueError(f"config.yml: {name} must be between 0 and 1")
    for k in ("one", "shelf", "price", "steady"):
        if not cfg["plans"].get(k):
            raise ValueError(f"config.yml: plans.{k} needs at least one step")
    return cfg


def review(lines: list[sales.Line], cfg: dict, end: int | None = None) -> tuple[dict, list[dict]]:
    """One client's finding and the steps that follow from it."""
    end = end or max(x.day for x in lines) + 1
    r = diagnose.check(lines, end, cfg["diagnosis"])
    return r, diagnose.plan(r, cfg["plans"], date.fromordinal(end))


def message(r: dict, steps: list[dict]) -> str:
    """The note for the client meeting."""
    out = [f"Sales are {'down' if r['change'] < 0 else 'up'} {abs(r['change']):.0%}: {r['before']:,.0f} before, {r['after']:,.0f} now.", diagnose.FINDING[r["finding"]] + "."]
    if r["worst_share"] is not None and r["finding"] != "stopped":
        out.append(f"{r['worst']} lost most: {r['worst_share']:.0%} of the drop. Orders went from {r['orders'][0]} to {r['orders'][1]}.")
    return "\n".join(out + ["", "Next steps:"] + [f"{i}. {s['step']} ({s['owner']}, by {s['due']}). Measure: {s['measure']}." for i, s in enumerate(steps, 1)])


def summary(root: Path) -> dict:
    cfg = config(root)
    s = study.run(sales.load_all(root / "data" / "sales.csv.gz"), cfg)
    r, steps = review(sales.load_client(root / "data" / "sample_client.csv"), cfg)
    return s | {"sample": {k: r[k] for k in ("before", "after", "change", "orders", "worst", "worst_share", "orders_share", "finding", "end")} | {"steps": steps}}


def write(root: Path) -> dict:
    cfg, s = config(root), summary(root)
    for d in ("reports", "assets", "docs"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports" / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf8", newline="\n")
    chart.draw(s, root / "assets" / "findings.png")
    lines = sales.load_client(root / "data" / "sample_client.csv")
    workbook.write(lines, *review(lines, cfg), cfg["diagnosis"], root / "reports" / "client_review.xlsx")
    page = (Path(__file__).parent / "site.html").read_text(encoding="utf8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError("site.html must hold /*DATA*/null exactly once")
    (root / "docs" / "index.html").write_text(page.replace("/*DATA*/null", json.dumps(s, separators=(",", ":"))), encoding="utf8", newline="\n")
    return s
