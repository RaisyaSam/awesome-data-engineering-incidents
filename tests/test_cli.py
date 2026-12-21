import pytest
from incident_lab.cli import main, new
from incident_lab.core.runner import reset
from incident_lab.core.catalog import catalog, FILES


def test_drafts(tmp_path):
    a, b = [new("Missing S3 Partition", tmp_path) for _ in range(2)]
    assert a != b and all((a / v).is_file() for v in FILES.values())


def test_safe_reset(tmp_path):
    c = catalog()["DE-001"]
    root = tmp_path / c["id"]
    root.mkdir()
    personal = root / "notes.txt"
    personal.write_text("keep")
    with pytest.raises(ValueError):
        reset(c, tmp_path)
    (root / ".generated").write_text(c["id"])
    reset(c, tmp_path)
    assert personal.read_text() == "keep"


def test_filters(capsys):
    assert main(["list", "--technology", "spark", "--difficulty", "advanced"]) == 0
    out = capsys.readouterr().out
    assert "DE-007" in out and "DE-006" not in out
    main(["search", "missing data"])
    assert "DE-006" in capsys.readouterr().out
