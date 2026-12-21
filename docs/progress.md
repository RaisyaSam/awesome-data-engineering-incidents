# Local release checklist

- [x] 1 · Isolate the repository, define the case contract and test the runner
- [x] 2 · Prove DE-001, DE-004 and DE-011 before expanding
- [x] 3 · Add and replay nine more incidents
- [x] 4 · Exercise the CLI and isolated resets
- [x] 5 · Build the static library, SQL console and on-call drill
- [x] 6 · Generate documentation and check contribution paths
- [x] 7 · Review accessibility, test release paths and record limitations

## Local verification

| Check | Observed result |
|---|---|
| Python 3.12 on macOS and a fresh source copy | `make setup check` passed. 32 Pytest tests, Ruff checks, regenerated guide and data comparison, local links and Markdown structure. |
| DE-001 to DE-012 | Each failure reproduced, the diagnostic matched its expected signature and pre-repair verification failed as intended. Each corrected slice matched the expected rows after two recoveries. The previous slice stayed unchanged. |
| CLI | Search, filters, brief, progressive hints, diagnosis, solution, repair, verification, reset and draft generation exercised. A temporary draft passed a simulated promotion test. |
| `make docker` | The same 32 tests passed using the non-root DuckDB image. |
| `make kafka` | Four messages read back in order. Arrival ordering left product 81 visible. Revision ordering preserved its deletion. |
| `make airflow` | A green run published 750 rows. The stricter gate rejected the same loss. Redelivery allowed all four sets of 250. |
| `make spark` | Largest partition changed from 9,000 to 1,250 rows across eight partitions with the same per-origin totals. This measures distribution, not a speed-up. Spark reported its Java fallback for missing optional native Hadoop libraries. |
| `make build browser` | Chrome executed the 12 diagnostic queries and both replays per case in DuckDB-Wasm. Results matched the CLI evidence. On-call choices, keyboard search, filters, bookmarks, sharing, copy and saved progress passed. |
| Visual and accessibility checks | Inspected desktop light and dark previews, the on-call view and narrow mobile layout. Chrome width checks covered 320 to 1,440 px. No violations reported in the selected axe WCAG A/AA checks across eight page states. |
| Source quality | Prettier passed. Local actionlint 1.7.9 accepted both workflows. Public documentation link checks passed. Reviewed the file list and scanned source for private paths and common secret patterns. |

## Review notes

- **Data platform** · An independent expected relation and a duplicate-sensitive comparison catch the net-zero failure in DE-003. The simplified slice model requires complete inputs.
- **Operations** · DE-006 makes the publication decision explicit. In a real incident, hold publication and confirm business ownership before any replay. The exercise never writes to operational systems.
- **Teaching** · Hints, diagnostic results and recovery steps open separately. Beginners can work through a case without installing a service.
- **Interviews** · Ask what competing explanation the evidence rules out, and which extra test would falsify the proposed fix.
- **Maintenance** · The catalogue feeds Markdown and the browser. Drafts need review and a permanent ID before inclusion.

## Hosted verification

[Core validation](https://github.com/RaisyaSam/awesome-data-engineering-incidents/actions/workflows/validate.yml) runs on pushes and pull requests. The [integration matrix](https://github.com/RaisyaSam/awesome-data-engineering-incidents/actions/workflows/integration.yml) runs on demand and includes Docker, Kafka, Airflow, Spark, Chrome and public link checks. Compare the commit identifiers on both runs before treating a revision as fully tested.

The first hosted run exposed a Java version mismatch and transient low contrast during a theme change. The Spark lab now checks that its JVM is Java 17. The browser test checks the brand colour immediately after each theme switch and runs the accessibility scan in both modes.

The [interactive library](https://raisyasam.github.io/awesome-data-engineering-incidents/) is published through GitHub Pages. Public issue rendering, real multi-host execution, other browsers and manual screen-reader testing remain unverified. Automated accessibility checks do not certify conformance.
