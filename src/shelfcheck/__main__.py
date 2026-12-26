"""shelfcheck review | visits | study | report | prepare"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from . import report, sales, study, workbook


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="shelfcheck", description="Find out why a small business is selling less.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("review", help="one client: what changed, the likely cause and the next steps")
    c.add_argument("file", type=Path, nargs="?", help="CSV with date, order, product, amount (default: the sample client)")
    c.add_argument("--until", type=date.fromisoformat, help="last day to count (default: the last sale). Use today if the client has gone quiet")
    c.add_argument("--excel", type=Path, help="also save the review as an Excel file")
    v = sub.add_parser("visits", help="which clients to visit this week")
    v.add_argument("--on", type=date.fromisoformat, default=date(2018, 7, 2), help="the day you are planning, such as 2018-07-02")
    v.add_argument("--top", type=int, default=10)
    sub.add_parser("study", help="run the two tests on real shops")
    sub.add_parser("report", help="write the results, chart, workbook and page")
    q = sub.add_parser("prepare", help="rebuild data/sales.csv.gz from the original Olist files")
    q.add_argument("items", type=Path)
    q.add_argument("orders", type=Path)
    x = p.parse_args(argv)
    try:
        cfg, data = report.config(x.root), x.root / "data" / "sales.csv.gz"
        if x.cmd == "review":
            lines = sales.load_client(x.file or x.root / "data" / "sample_client.csv")
            r, steps = report.review(lines, cfg, x.until.toordinal() + 1 if x.until else None)
            print(report.message(r, steps))
            if x.excel:
                workbook.write(lines, r, steps, cfg["diagnosis"], x.excel)
                logging.info("saved %s", x.excel)
        elif x.cmd == "visits":
            rows = study.visits(sales.load_all(data), x.on.toordinal(), cfg["visits"])
            if not rows:
                raise ValueError(f"no client has enough sales before {x.on}")
            print(f"{'Client':<10}{'Last 4 weeks':>14}{'Usual':>10}{'Of usual':>10}")
            for r in rows[: x.top]:
                print(f"{r['shop']:<10}{r['total'] * r['usual']:>14,.0f}{r['usual']:>10,.0f}{r['total']:>10.0%}")
        elif x.cmd == "study":
            s = study.run(sales.load_all(data), cfg)
            d, w = s["drops"], s["watch"]
            print(f"{d['shops']} shops compared, {d['fell']} fell, {d['stopped']} of those stopped.\nOf the other {d['judged']}: {d['one']} have one product to blame, {d['shelf']} lost across the shelf.")
            print(f"\n{w['visits']} visits in {w['rounds']} rounds. Any client: {w['any']:.0%} in trouble")
            for k, v in w["rules"].items():
                print(f"{study.RULES[k]:<34}{v['share']:>5.0%}   likely {v['range'][0]:.0%} to {v['range'][1]:.0%}")
        elif x.cmd == "report":
            s = report.write(x.root)
            logging.info("%s sales lines from %s shops", f"{s['lines']:,}", s["all_shops"])
        else:
            logging.info("saved %s sales lines", f"{sales.prepare(x.items, x.orders, data):,}")
    except (ValueError, FileNotFoundError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
