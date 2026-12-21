"""Keep editable imports working when macOS marks .pth files hidden."""

from pathlib import Path
import sysconfig
import sys

root = Path(__file__).resolve().parents[1]
env = root / ".venv"
target = Path(sysconfig.get_path("purelib")) / "incident_lab"
source = root / "incident_lab"
if (
    sys.platform != "darwin"
    or Path(sys.prefix).resolve() != env
    or not target.parent.resolve().is_relative_to(env)
):
    raise RuntimeError("Only run from make setup on macOS")
if target.resolve() != source:
    # Refuse to overwrite any existing package.
    target.symlink_to(source, target_is_directory=True)
