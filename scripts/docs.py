"""Build reader-facing files exclusively from validated cases and measured replays."""

import argparse
import json
from incident_lab.core.catalog import ROOT, INDEX, catalog
from scripts.site_data import payload


def fold(label, content):
    return f"<details><summary>{label}</summary>\n\n{content}\n\n</details>\n"


def code(text, lang="sql"):
    return f"```{lang}\n{text}\n```"


def guide(m, cases):
    k = m["id"]
    s = m["sql"]

    def commands(*actions):
        return code("\n".join(f"incident-lab {a} {k}" for a in actions), "sh")

    cats = " · ".join(INDEX["categories"][n - 1] for n in m["categories"])
    flow = " --> ".join(f'N{i}["{x}"]' for i, x in enumerate(m["flow"]))
    hints = "\n".join(fold(f"Hint {i}", hint) for i, hint in enumerate(m["hints"], 1))
    related = " · ".join(f"[{i}](../{cases[i]['folder']}/README.md)" for i in m["related"])
    before = m["before"]
    evidence = code(
        "  |  ".join(before["columns"])
        + "\n"
        + "\n".join(
            "  |  ".join(str(x) if x is not None else "NULL" for x in r)
            for r in before["rows"][:12]
        ),
        "text",
    )
    supplement = {
        "DE-005": "See the single-partition [Kafka companion](../../environments/kafka/events.sh) with `make kafka`.",
        "DE-006": "The CLI writes four real CSVs. Compare their sizes in `.work/DE-006`. Try the [Airflow gate](../../environments/airflow/check.sh) with `make airflow`.",
        "DE-007": "Run `make spark` to measure [real local Spark partitions](../../environments/spark/skew.py). The core exercise models partition sizes in SQL.",
        "DE-010": "The CLI cross-checks its SQL trace against a [Python cursor service](../../incident_lab/core/pages.py). No external API is called.",
    }.get(k, "")
    solution = f"""**Finding** · {m["finding"]}

**Root cause** · {m["cause"]}

**Recovery** · {m["repair"]}

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

{code(s["solution"] + chr(10) + s["recovery"])}

{commands("recover", "verify", "recover", "verify")}

[Business assertion](tests/verify.sql)

{code(s["verify"])}

After recovery the live slice contains {m["after"]["actual"]:,} rows with {m["after"]["differences"]} row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · {m["prevent"]}

**Trade-off** · {m["tradeoff"]}"""
    return f"""# {k} · {m["title"]}

[Library](../../README.md) · Simulation · {m["industry"]} · {m["difficulty"]} · About {m["minutes"]} minutes

{cats}

{" · ".join(m["technologies"])}

## The report

{m["context"]}

**Expected** · {m["expected"]}

**Observed** · {m["symptom"]}

**{m["severity"]} {INDEX["severity"][m["severity"]]}** · {m["impact"]}

{code("flowchart LR" + chr(10) + "  " + flow, "mermaid")}

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

{commands("start", "reproduce")}

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).{(" " + supplement) if supplement else ""}

**{m["question"]}** Write down a prediction before opening the evidence.

{hints}
{fold("Inspect the diagnostic and the observed evidence", commands("diagnose") + chr(10) * 2 + "[Diagnostic query](investigation/diagnose.sql)" + chr(10) * 2 + code(s["diagnose"]) + chr(10) * 2 + evidence)}
{fold("Reveal the cause, repair and verification", solution)}
## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference]({m["reference"]})

{code("python -m pytest -q incidents/" + m["folder"] + " tests/test_lifecycle.py -k " + k + chr(10) + "incident-lab reset " + k, "sh")}

Continue with {related}
"""


def directory(cases):
    def link(m, label):
        return f"[{label}](incidents/{m['folder']}/README.md)"

    out = [
        "## Incident directory",
        "",
        'Use browser search here, filter the web library or run `incident-lab search "missing data"`. Times and impact levels are estimates for these fictional scenarios.',
        "",
        "| ID | Incident | Industry | Level | Impact | Minutes |",
        "|---|---|---|---|---|---:|",
    ]
    for k, m in cases.items():
        out.append(
            f"| {k} | {link(m, m['title'])} | {m['industry']} | {m['difficulty']} | {m['severity']} | {m['minutes']} |"
        )
    for name, title in [
        ("difficulty", "Difficulty"),
        ("technologies", "Technology"),
        ("categories", "Category"),
    ]:
        out.extend(["", f"### {title} index", ""])
        for i, label in enumerate(INDEX[name], 1):

            def match(m):
                if name == "categories":
                    return i in m[name]
                if name == "difficulty":
                    return label == m[name]
                return label in m[name] or label == "Docker"

            links = " · ".join(link(m, k) for k, m in cases.items() if match(m))
            if label == "Docker":
                links = "[Container suite](compose.yaml) · All core cases"
            if not links:
                links = "[Future scope](docs/roadmap.md)"
            out.append(f"- **{label}** · {links}")
    return "\n".join(out)


def generate():
    catalog()
    text = payload()
    export = json.loads(text)
    cases = export["cases"]
    yield ROOT / "website/catalog.json", text
    for m in cases.values():
        yield ROOT / "incidents" / m["folder"] / "README.md", guide(m, cases)
    t = (ROOT / "templates/overview.md.in").read_text()
    yield (
        ROOT / "README.md",
        t.replace("@@INDEX@@", directory(cases)).replace(
            "@@SIZES@@", ", ".join(f"{k} {v:,}" for k, v in export["files"].items())
        ),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    stale = []
    for file, content in generate():
        if args.check:
            if not file.is_file() or file.read_text() != content:
                stale.append(file.name)
        else:
            file.write_text(content)
    if stale:
        raise SystemExit(f"Run make docs. Outdated files {stale}")
    print("Catalogue, guides and web evidence agree.")
