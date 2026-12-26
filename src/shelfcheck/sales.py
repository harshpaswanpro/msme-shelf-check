"""Reads sales lines and refuses files that would give a wrong answer."""
from __future__ import annotations

import csv
import gzip
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

NEED = ("date", "order", "product", "amount")


@dataclass(frozen=True, slots=True)
class Line:
    day: int  # date as a plain number, so windows are simple sums
    order: str
    product: str
    amount: float


def _rows(path: Path):
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def _line(r: dict, n: int) -> Line:
    try:
        x = Line(date.fromisoformat(r["date"].strip()).toordinal(), r["order"].strip(), r["product"].strip(), float(r["amount"]))
    except (ValueError, AttributeError) as err:
        raise ValueError(f"line {n}: {err}") from None
    if not x.order or not x.product:
        raise ValueError(f"line {n}: order and product cannot be empty")
    if not 0 <= x.amount < float("inf"):
        raise ValueError(f"line {n}: amount must be zero or more. Leave returns and cancelled orders out")
    return x


def load_client(path: Path) -> list[Line]:
    """One client's own sales file."""
    rows = _rows(path)
    missing = [c for c in NEED if c not in (rows.fieldnames or [])]
    if missing:
        raise ValueError(f"{path.name} has no column called {', '.join(missing)}. It needs {', '.join(NEED)}")
    out = [_line(r, n) for n, r in enumerate(rows, 2)]
    if not out:
        raise ValueError(f"{path.name} has no sales in it")
    return out


def load_all(path: Path) -> dict[str, list[Line]]:
    """The study data: every shop in one file."""
    out: dict[str, list[Line]] = defaultdict(list)
    for n, r in enumerate(_rows(path), 2):
        out[r["shop"]].append(_line(r, n))
    return dict(out)


def prepare(items: Path, orders: Path, target: Path, min_lines: int = 20) -> int:
    """Cuts the two Olist files down to what the study needs, with new shop, order and product numbers."""
    first, last = "2017-01-02", "2018-08-26"
    when = {r["order_id"]: r["order_purchase_timestamp"][:10] for r in _rows(orders) if r["order_status"] not in ("canceled", "unavailable")}
    rows = [(r["seller_id"], when[r["order_id"]], r["order_id"], r["product_id"], r["price"]) for r in _rows(items) if first <= when.get(r["order_id"], "") <= last]
    size = Counter(r[0] for r in rows)
    shop = {s: f"S{i:04d}" for i, s in enumerate(sorted((s for s in size if size[s] >= min_lines), key=lambda s: (-size[s], s)), 1)}
    rows = sorted((shop[r[0]], *r[1:]) for r in rows if r[0] in shop)
    order, product = {}, {}
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(("shop", *NEED))
    for s, d, o, p, v in rows:
        w.writerow((s, d, order.setdefault(o, f"O{len(order) + 1}"), product.setdefault(p, f"P{len(product) + 1}"), v))
    target.write_bytes(gzip.compress(text.getvalue().encode(), 9, mtime=0))
    return len(rows)
