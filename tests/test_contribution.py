"""Test promotion without writing to the permanent catalogue."""

import yaml
import pytest
from jsonschema import ValidationError
from incident_lab.cli import new
from incident_lab.core.catalog import SCHEMA, FILES
from incident_lab.core.runner import run


def test_promote_example(tmp_path):
    folder = new("Missing S3 Partition", tmp_path)
    m = yaml.safe_load((folder / "incident.yaml").read_text())
    assert m["id"] == folder.name and m["title"] == "Missing S3 Partition"
    with pytest.raises(ValidationError):
        SCHEMA.validate(m)
    m["id"] = "DE-999"
    SCHEMA.validate(m)
    m["sql"] = {k: (folder / f).read_text() for k, f in FILES.items()}
    assert run(m, "reproduce", tmp_path)["rows"] == [(2,)]
    for _ in range(2):
        assert run(m, "recover", tmp_path)["differences"] == 0
    assert run(m, "verify", tmp_path)["actual"] == 2
