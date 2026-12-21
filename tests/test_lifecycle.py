import pytest
import duckdb
from incident_lab.core.catalog import catalog
from incident_lab.core.runner import run, check, correct, initialise, directory, GUARD, reset

CASES = catalog()


@pytest.mark.parametrize("key", CASES)
def test_complete_lifecycle(key, tmp_path):
    case = CASES[key]
    path = directory(case, tmp_path)
    path.mkdir()
    with duckdb.connect() as c:
        initialise(c, case, path)
        correct(c, case, path)
        check(c, case)
        expected = c.execute("FROM expected ORDER BY ALL").fetchall()
        prior = c.execute("FROM protected").fetchall()
    for csv in path.glob("*.csv"):
        csv.unlink()
    path.rmdir()
    bad = run(case, "reproduce", tmp_path)
    assert bad["differences"] and bad["rows"]
    assert run(case, "diagnose", tmp_path)["rows"] == bad["rows"]
    with pytest.raises(ValueError, match="row-level"):
        run(case, "verify", tmp_path)
    with duckdb.connect(str(path / "state.db")) as c:
        assert not c.execute(GUARD).fetchall()
        assert c.execute(case["sql"]["verify"]).fetchall() == [(False,)]
    for _ in range(2):
        fixed = run(case, "recover", tmp_path)
        assert not fixed["differences"]
        assert run(case, "verify", tmp_path)["actual"] == len(expected)
        with duckdb.connect(str(path / "state.db")) as c:
            assert c.execute("FROM live ORDER BY ALL").fetchall() == expected
            assert c.execute("FROM published WHERE slice='previous'").fetchall() == prior
            assert c.read_parquet(str(path / "live.parquet")).order("ALL").fetchall() == expected
    reset(case, tmp_path)
    assert not path.exists()
