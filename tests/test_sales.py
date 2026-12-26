import pytest

from shelfcheck import sales

HEAD = "date,order,product,amount\n"


@pytest.mark.parametrize("text, words", [
    ("date,order,amount\n", "no column called product"),
    (HEAD, "no sales"),
    (HEAD + "2026-13-01,1,rice,10\n", "line 2"),
    (HEAD + "2026-01-01,1,rice,10\n2026-01-02,2,rice,-5\n", "line 3: amount"),
    (HEAD + "2026-01-01,1,,10\n", "line 2: order and product"),
    (HEAD + "2026-01-01,1,rice,nan\n", "line 2: amount"),
])
def test_bad_files_are_refused(tmp_path, text, words):
    f = tmp_path / "x.csv"
    f.write_text(text, encoding="utf8")
    with pytest.raises(ValueError, match=words):
        sales.load_client(f)


def test_excel_style_csv_is_read(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text(HEAD + "2026-01-01,1,rice,10.5\n", encoding="utf-8-sig")
    assert sales.load_client(f)[0].amount == 10.5


def test_prepare_drops_cancelled_orders_and_ids(tmp_path):
    (tmp_path / "o.csv").write_text("order_id,order_status,order_purchase_timestamp\naa,delivered,2018-01-01 10:00:00\nbb,canceled,2018-01-01 10:00:00\n", encoding="utf8")
    (tmp_path / "i.csv").write_text("order_id,product_id,seller_id,price\naa,pp,ss,5\nbb,pp,ss,5\n", encoding="utf8")
    out = tmp_path / "s.csv.gz"
    assert sales.prepare(tmp_path / "i.csv", tmp_path / "o.csv", out, 1) == 1
    assert sales.load_all(out)["S0001"][0].order == "O1"
