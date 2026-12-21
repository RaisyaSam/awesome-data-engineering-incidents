import json
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
INDEX = yaml.safe_load((ROOT / "incident_lab/catalog.yml").read_text())
SCHEMA = Draft202012Validator(json.loads((ROOT / "incident_lab/schema.json").read_text()))
FILES = {
    "data": "data/setup.sql",
    "broken": "broken/run.sql",
    "diagnose": "investigation/diagnose.sql",
    "solution": "solution/fix.sql",
    "recovery": "recovery/replay.sql",
    "verify": "tests/verify.sql",
}


def catalog():
    cases = {}
    for path in sorted((ROOT / "incidents").glob("DE-*/incident.yaml")):
        meta = yaml.safe_load(path.read_text())
        SCHEMA.validate(meta)
        key = meta["id"]
        if (
            key in cases
            or not path.parent.name.startswith(key + "-")
            or set(meta["technologies"]) - set(INDEX["technologies"])
        ):
            raise ValueError(f"Invalid identity or technology in {path}")
        cases[key] = {
            **meta,
            "folder": path.parent.name,
            "sql": {k: (path.parent / v).read_text().strip() for k, v in FILES.items()},
        }
    for key, m in cases.items():
        if key in m["related"] or set(m["related"]) - cases.keys():
            raise ValueError(f"Invalid related incident in {key}")
    return cases
