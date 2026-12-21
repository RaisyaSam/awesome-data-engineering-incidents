"""Export the catalogue and observed evidence for the offline interface."""

from tempfile import TemporaryDirectory
from pathlib import Path
from incident_lab.core.catalog import catalog, INDEX
from incident_lab.core.runner import INIT, DIFF, GUARD, run
import json
import duckdb


def payload():
    data = catalog()
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        for m in data.values():
            m["before"] = run(m, "reproduce", path)
            if m["id"] == "DE-006":
                files = {f.stem: f.stat().st_size for f in sorted((path / m["id"]).glob("*.csv"))}
                source = {
                    f.stem: len(f.read_text().splitlines()) - 1
                    for f in sorted((path / m["id"]).glob("*.csv"))
                }
                header = (path / m["id"] / "West.csv").read_text().strip()
                with duckdb.connect(str(path / m["id"] / "state.db")) as c:
                    history = c.execute("FROM west_history ORDER BY day DESC").fetchall()
            m["after"] = run(m, "recover", path)
    return (
        json.dumps(
            dict(
                cases=data,
                init=INIT,
                diff=DIFF,
                guard=GUARD,
                files=files,
                source=source,
                header=header,
                historyRows=history,
                version=1,
                index=INDEX,
            ),
            indent=2,
            default=str,
            ensure_ascii=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    Path("website/catalog.json").write_text(payload())
