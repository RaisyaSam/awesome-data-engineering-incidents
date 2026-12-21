import pytest
import duckdb
from incident_lab.core.pages import extract, Unavailable
from incident_lab.core.catalog import catalog
from incident_lab.core.runner import run


def test_cursor_failure_modes():
    def down(token):
        raise Unavailable()

    with pytest.raises(ValueError, match="loop"):
        extract(lambda t: ([1], t), True)
    with pytest.raises(Unavailable):
        extract(down, True)
    with pytest.raises(ValueError, match="Partial"):
        extract(lambda t: ([1], None), True)


def test_real_csv(tmp_path):
    case = catalog()["DE-006"]
    run(case, "reproduce", tmp_path)
    folder = tmp_path / case["id"]
    assert len(list(folder.glob("*.csv"))) == 4
    assert (folder / "West.csv").read_text().splitlines() == ["sale_id,region,units"]
    run(case, "recover", tmp_path)
    assert len((folder / "West.csv").read_text().splitlines()) == 251


def test_rollback(tmp_path):
    case = catalog()["DE-004"]
    run(case, "reproduce", tmp_path)
    case["sql"]["recovery"] += " DELETE FROM published;"
    with pytest.raises(ValueError, match="history"):
        run(case, "recover", tmp_path)
    assert run(case, "diagnose", tmp_path)["actual"] == 6


def test_distinct_input_order():
    case = catalog()["DE-012"]
    with duckdb.connect() as c:
        c.execute(case["sql"]["data"])
        c.execute(case["sql"]["solution"])
        for sign in (-1, 1):
            c.execute("UPDATE changes SET file_pos=file_pos*?", [sign])
            assert c.sql("FROM candidate ORDER BY account").fetchall() == [
                ("A", "team"),
                ("B", "basic"),
            ]
