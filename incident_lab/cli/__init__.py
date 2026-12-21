"""Local checkout entry point."""

import argparse
import subprocess
import sys
import uuid
import yaml
from jsonschema import ValidationError
import duckdb
from ..core.catalog import ROOT, INDEX, catalog
from ..core.runner import directory, reset, run


def table(headers, rows):
    cells = [[str(x) for x in row] for row in [headers, *rows]]
    widths = [max(map(len, col)) for col in zip(*cells)]
    for i, row in enumerate(cells):
        print("  ".join(v.ljust(w) for v, w in zip(row, widths)).rstrip())
        if i == 0:
            print("  ".join("─" * w for w in widths))


def new(title, base=None):
    if not title.strip() or len(title) > 100 or not title.isprintable():
        raise ValueError("Provide a short printable title")
    key = "DRAFT-" + uuid.uuid4().hex[:12]
    path = (base or ROOT / "drafts") / key
    if path.parent.is_symlink():
        raise ValueError("Unsafe draft directory")
    path.mkdir(parents=True, exist_ok=False)
    for f in (ROOT / "templates/case").rglob("*"):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        dest = path / f.relative_to(ROOT / "templates/case")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(f.read_text().replace("DRAFT-ID", key))
    meta = path / "incident.yaml"
    obj = yaml.safe_load(meta.read_text())
    obj["title"] = title.strip()
    meta.write_text(yaml.safe_dump(obj, sort_keys=False))
    print(f"Created {path}\nEdit the example before review. See CONTRIBUTING.md.")
    return path


def main(args=None):
    cli = argparse.ArgumentParser(
        prog="incident-lab", description="Reproduce and repair synthetic data incidents."
    )
    subs = cli.add_subparsers(dest="action", required=True)
    for action in ("list", "search"):
        parser = subs.add_parser(action)
        if action == "search":
            parser.add_argument("words")
        for field in ("technology", "difficulty", "severity", "category"):
            parser.add_argument("--" + field, default="")
    for action in (
        "start",
        "reproduce",
        "hint",
        "diagnose",
        "solution",
        "recover",
        "verify",
        "reset",
    ):
        subs.add_parser(action).add_argument("key", type=str.upper)
    subs.add_parser("test").add_argument("--all", action="store_true", required=True)
    subs.add_parser("new").add_argument("--title", required=True)
    opt = cli.parse_args(args)
    try:
        action = opt.action
        if action == "test":
            return subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT).returncode
        if action == "new":
            new(opt.title)
            return 0
        cases = catalog()
        if action in ("list", "search"):
            found = []
            for m in cases.values():
                tech = " ".join(m["technologies"])
                cats = " ".join(INDEX["categories"][x - 1] for x in m["categories"])
                text = " ".join(
                    [m["id"], m["title"], m["context"], m["symptom"], m["industry"], tech, cats]
                ).lower()
                if (
                    opt.technology.lower() in tech.lower()
                    and opt.category.lower() in cats.lower()
                    and opt.difficulty.lower() in m["difficulty"].lower()
                    and opt.severity.upper() in m["severity"]
                    and all(w in text for w in getattr(opt, "words", "").lower().split())
                ):
                    found.append([m["id"], m["severity"], m["difficulty"], m["title"]])
            if found:
                table(["CASE", "SEV", "LEVEL", "INCIDENT"], found)
            else:
                print("No cases match. Try a shorter query.")
            return 0
        if opt.key not in cases:
            cli.error("Unknown ID. Run incident-lab list.")
        m = cases[opt.key]
        print(m["id"], m["severity"], "·", m["title"])
        if action == "reset":
            reset(m)
            print("Generated state cleared.")
        elif action == "start":
            print(
                m["context"],
                " → ".join(m["flow"]),
                m["expected"],
                m["symptom"],
                m["question"],
                f"incident-lab reproduce {opt.key}",
                sep="\n",
            )
        elif action == "solution":
            print(
                m["finding"],
                m["cause"],
                m["repair"],
                m["sql"]["solution"],
                m["sql"]["recovery"],
                m["prevent"],
                sep="\n\n",
            )
        elif action == "hint":
            folder = directory(m)
            if not (folder / ".generated").is_file():
                raise ValueError("Reproduce this case first")
            file = folder / "hint"
            if file.is_symlink():
                raise ValueError("Unsafe hint path")
            n = min(len(m["hints"]), int(file.read_text() if file.exists() else 0) + 1)
            print(f"Hint {n}/{len(m['hints'])}", m["hints"][n - 1])
            file.write_text(str(n))
        else:
            r = run(m, action)
            table(
                ["Expected rows", "Live rows", "Row differences"],
                [[r["expected"], r["actual"], r["differences"]]],
            )
            if action == "reproduce":
                print(m["symptom"], m["question"], directory(m) / "state.db", sep="\n")
            elif action == "diagnose":
                print(m["sql"]["diagnose"])
                table(r["columns"], r["rows"][:25])
                print(m["question"])
            else:
                print("PASS · exact business rows and unaffected history verified")
        return 0
    except (ValueError, OSError, duckdb.Error, yaml.YAMLError, ValidationError) as err:
        print(f"Lab stopped · {err}", file=sys.stderr)
        return 1
