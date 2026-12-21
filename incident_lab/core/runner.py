"""One database per lab. The active slice is the only repair boundary."""

import csv
import duckdb
from .catalog import ROOT
from .pages import service, extract

BASE = ROOT / ".work"
INIT = """
CREATE TABLE published AS
SELECT 'previous' AS slice, * FROM expected ORDER BY ALL LIMIT 1;
CREATE TABLE protected AS SELECT * FROM published;
CREATE VIEW live AS SELECT * EXCLUDE(slice) FROM published WHERE slice='active';
"""
DIFF = """
SELECT 'missing' AS problem, * FROM (FROM expected EXCEPT ALL FROM live)
UNION ALL
SELECT 'unexpected', * FROM (FROM live EXCEPT ALL FROM expected)
"""
GUARD = """
(FROM protected EXCEPT ALL FROM published WHERE slice <> 'active')
UNION ALL (FROM published WHERE slice <> 'active' EXCEPT ALL FROM protected)
"""


def directory(case, base=BASE):
    path = base / case["id"]
    if base.is_symlink() or path.is_symlink() or path.resolve().parent != base.resolve():
        raise ValueError("Unsafe workspace")
    return path


def reset(case, base=BASE):
    path = directory(case, base)
    if not path.exists():
        return
    if not (path / ".generated").is_file() or (path / ".generated").read_text() != case["id"]:
        raise ValueError("Refusing to reset an unmarked directory")
    for name in ("state.db", "state.db.wal", "live.parquet", "hint", ".generated"):
        (path / name).unlink(missing_ok=True)
    if case["id"] == "DE-006":
        for region in ("North", "East", "South", "West"):
            (path / (region + ".csv")).unlink(missing_ok=True)
    if not any(path.iterdir()):
        path.rmdir()


def files(c, path, broken):
    """Model the actual four-file delivery, including a header-only CSV."""
    for region in ("North", "East", "South", "West"):
        target = path / (region + ".csv")
        if target.is_symlink():
            raise ValueError("Unsafe CSV path")
        if not broken and target.exists() and region != "West":
            continue
        query = "SELECT * FROM orders WHERE region=? ORDER BY sale_id"
        rows = c.execute(query, [region]).fetchall()
        with target.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["sale_id", "region", "units"])
            if not broken or region != "West":
                writer.writerows(rows)
    c.execute("DELETE FROM delivery")
    for region in ("North", "East", "South", "West"):
        file = path / (region + ".csv")
        c.execute(
            "INSERT INTO delivery SELECT * FROM read_csv(?,header=true,auto_detect=false,columns={'sale_id':'INTEGER','region':'VARCHAR','units':'INTEGER'})",
            [str(file)],
        )


def initialise(c, case, path):
    c.execute(case["sql"]["data"])
    c.execute(INIT)


def confirm_pages(c, strict):
    got = extract(service(c), strict)
    if c.execute("FROM live ORDER BY licence").fetchall() != [(i,) for i in got]:
        raise ValueError("API and SQL traces diverged")


def break_lab(c, case, path):
    c.execute(case["sql"]["broken"])
    if case["id"] == "DE-010":
        confirm_pages(c, False)
    if case["id"] == "DE-006":
        files(c, path, True)
        c.execute(
            "DELETE FROM published WHERE slice='active'; INSERT INTO published SELECT 'active',* FROM delivery"
        )


def correct(c, case, path):
    if case["id"] == "DE-006":
        files(c, path, False)
        # Replace the SQL-only exporter with the redelivered physical input.
        c.execute(
            "CREATE OR REPLACE VIEW replacement AS SELECT * FROM delivery WHERE region='West'"
        )

    c.execute(case["sql"]["solution"])
    c.execute(case["sql"]["recovery"])
    if case["id"] == "DE-010":
        confirm_pages(c, True)


def check(c, case):
    if c.execute(GUARD).fetchone():
        raise ValueError("Unrelated history changed")
    delta = c.execute("SELECT count(*) FROM (" + DIFF + ")").fetchone()[0]
    if delta:
        raise ValueError(f"{delta} row-level differences remain")
    if c.execute(case["sql"]["verify"]).fetchall() != [(True,)]:
        raise ValueError("Business validation failed")


def run(case, action, base=BASE):
    path = directory(case, base)
    db = path / "state.db"
    if action == "reproduce":
        reset(case, base)
        path.mkdir(exist_ok=True, parents=True)
        if any(path.iterdir()):
            raise ValueError("Move personal files out of the lab first")
        (path / ".generated").write_text(case["id"])
    elif not db.is_file():
        raise ValueError("Reproduce this case first")
    if any(p.is_symlink() for p in path.iterdir()):
        raise ValueError("Unsafe workspace entry")
    with duckdb.connect(str(db)) as c:
        c.execute("BEGIN")
        if action == "reproduce":
            initialise(c, case, path)
            break_lab(c, case, path)
        elif action == "recover":
            correct(c, case, path)
        elif action not in ("verify", "diagnose"):
            raise ValueError("Unsupported action")
        if action in ("recover", "verify"):
            check(c, case)
        diff = c.execute("SELECT count(*) FROM (" + DIFF + ")").fetchone()[0]
        if action == "reproduce" and not diff:
            raise ValueError("Fault did not reproduce")
        stats = c.execute(
            "SELECT (FROM expected SELECT count(*)),(FROM live SELECT count(*))"
        ).fetchone()
        result = c.execute(case["sql"]["diagnose"])
        cols = [col[0] for col in result.description]
        rows = result.fetchall()
        c.execute("COMMIT")
        if action in ("reproduce", "recover"):
            c.table("live").write_parquet(str(path / "live.parquet"))
        return dict(expected=stats[0], actual=stats[1], differences=diff, columns=cols, rows=rows)
