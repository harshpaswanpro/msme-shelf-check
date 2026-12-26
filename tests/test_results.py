import json

import openpyxl
import pytest

from shelfcheck import report
from shelfcheck.__main__ import main


@pytest.fixture(scope="module")
def fresh(root):
    return report.summary(root)


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    return a == pytest.approx(b, abs=1e-3) if isinstance(a, float) else a == b


def test_saved_results_are_current(root, fresh):
    saved = json.loads((root / "reports" / "summary.json").read_text(encoding="utf8"))
    assert same(json.loads(json.dumps(fresh)), saved)


def test_the_headline(fresh):
    d, w = fresh["drops"], fresh["watch"]
    assert d["one"] + d["shelf"] == d["judged"] == d["fell"] - d["stopped"]
    assert d["shelf"] > d["one"] and all(v < 0.5 for v in fresh["if_blame_starts_at"].values())
    assert w["rules"]["total"]["range"][0] > w["rules"]["best"]["range"][1] and w["rules"]["total"]["range"][0] > w["any"]


def test_the_shelves_on_the_page_are_clear(fresh):
    kinds = [s["finding"] for s in fresh["shelves"]]
    assert kinds == ["shelf", "one"] * 2
    for s in fresh["shelves"]:
        a, b = s["weeks"][0], s["weeks"][-1]
        assert len(s["weeks"]) == 27 and 5 <= len(a) <= 8 and sum(b) / sum(a) - 1 == pytest.approx(s["change"], abs=0.01)
        if s["finding"] == "one":
            assert (a[s["worst"]] - b[s["worst"]]) / (sum(a) - sum(b)) == pytest.approx(s["worst_share"], abs=0.01)


def test_the_page_carries_its_data(root):
    page = (root / "docs" / "index.html").read_text(encoding="utf8")
    assert "/*DATA*/null" not in page and '"lines":99429' in page
    assert "<script src" not in page and "https://" not in page


def test_the_workbook_has_formulas(root):
    wb = openpyxl.load_workbook(root / "reports" / "client_review.xlsx")
    assert wb.sheetnames == ["Review", "Sales", "Weekly", "Action tracker"]
    assert str(wb["Review"]["B13"].value).startswith("=IF(")


def test_commands(root, capsys, tmp_path):
    for cmd in (["review", "--excel", str(tmp_path / "r.xlsx")], ["visits", "--on", "2018-07-02"], ["study"]):
        assert main(["--root", str(root), *cmd]) == 0
    text = capsys.readouterr().out
    assert "Next steps" in text and "Of usual" in text and "lost across the shelf" in text and (tmp_path / "r.xlsx").exists()
    assert main(["--root", str(root), "review", str(tmp_path / "none.csv")]) == 1
    assert main(["--root", str(root), "visits", "--on", "2016-01-01"]) == 1
