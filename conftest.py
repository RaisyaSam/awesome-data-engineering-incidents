from pathlib import Path
import pytest
from incident_lab.core.catalog import catalog
from incident_lab.core.runner import run


@pytest.fixture
def evidence(request, tmp_path):
    key = Path(request.path).parent.parent.name[:6]
    case = catalog()[key]
    run(case, "reproduce", tmp_path)
    return run(case, "diagnose", tmp_path)
