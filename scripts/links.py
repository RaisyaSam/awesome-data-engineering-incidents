"""Check tracked documentation paths, heading anchors and opt-in public references."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def anchors(path):
    source = path.read_text()
    names = set(re.findall(r'<a id="([^"]+)"', source))
    for title in re.findall(r"^#+ (.*)$", source, re.M):
        names.add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))
    return names


def check(url):
    r = subprocess.run(
        [
            "curl",
            "--retry",
            "2",
            "--max-time",
            "25",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "-LfSs",
            "-o",
            "/dev/null",
            url,
        ],
        capture_output=True,
        text=True,
    )
    print("FAIL" if r.returncode else "OK", url, r.stderr.strip())
    return r.returncode


def validate():
    external = set()
    failures = []
    files = [
        *ROOT.glob("*.md"),
        *(ROOT / "docs").rglob("*.md"),
        *(ROOT / "incidents").rglob("*.md"),
        *(ROOT / ".github").rglob("*.md"),
    ]
    for path in files:
        body = path.read_text()
        if (
            body.count("```") % 2
            or body.count("<details>") != body.count("</details>")
            or "@@" in body
        ):
            failures.append(str(path))
        for url in re.findall(r"\]\(([^)\s]+)\)", body):
            target = urlsplit(url)
            if target.scheme == "https":
                external.add(url)
                continue
            if target.hostname == "127.0.0.1":
                continue
            p = (path.parent / unquote(target.path)).resolve() if target.path else path
            if (
                not p.is_relative_to(ROOT)
                or not p.is_file()
                or (target.fragment and unquote(target.fragment) not in anchors(p))
            ):
                failures.append(f"{path.name} -> {url}")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Checked local links and structure in {len(files)} Markdown files.")
    if "--external" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            if sum(pool.map(check, sorted(external))):
                raise SystemExit(1)


if __name__ == "__main__":
    validate()
