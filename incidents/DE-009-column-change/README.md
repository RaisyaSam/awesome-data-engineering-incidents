# DE-009 · The Column That Broke the Pipeline

[Library](../../README.md) · Simulation · Healthcare operations · Intermediate · About 20 minutes

Schema evolution · Data quality · Data ingestion · Data governance

DuckDB · SQL · Parquet

## The report

A facilities team combines non-clinical supply counts from two export versions. No patient data is involved.

**Expected** · Two facilities have 75 cartons between them.

**Observed** · The new export contributes zero cartons despite a populated row.

**P2 High** · Unnecessary replenishment would divert supplies from other sites.

```mermaid
flowchart LR
  N0["Supply exports"] --> N1["Union by name"] --> N2["Stock planner"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-009
incident-lab reproduce DE-009
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**Which input version first reports a zero?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Group non-null values by schema version.

</details>

<details><summary>Hint 2</summary>

Inspect both count fields before applying defaults.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-009
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT site,version_id,cartons,carton_count,qty FROM supply JOIN live USING(site)
WHERE qty IS DISTINCT FROM coalesce(cartons,carton_count);
```

```text
site  |  version_id  |  cartons  |  carton_count  |  qty
B  |  2  |  NULL  |  45  |  0
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Version 2 provides carton_count while version 1 provides cartons.

**Root cause** · A union by name fills missing fields with null. A zero default hides the rename.

**Recovery** · Normalise each recognised version and fail on missing values, conflicting fields or unknown versions.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS SELECT site, CASE
WHEN version_id=1 AND cartons IS NOT NULL AND carton_count IS NULL THEN cartons
WHEN version_id=2 AND carton_count IS NOT NULL AND cartons IS NULL THEN carton_count
ELSE error('Unknown or ambiguous supply contract') END qty FROM supply;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-009
incident-lab verify DE-009
incident-lab recover DE-009
incident-lab verify DE-009
```

[Business assertion](tests/verify.sql)

```sql
SELECT sum(qty)=75 AND min(qty)>0 AND count(*)=2 FROM live;
```

After recovery the live slice contains 2 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Require contract tests across both sides of a rolling migration.

**Trade-off** · Version overlap adds branching but allows a phased producer rollout.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/query_syntax/setops)

```sh
python -m pytest -q incidents/DE-009-column-change tests/test_lifecycle.py -k DE-009
incident-lab reset DE-009
```

Continue with [DE-001](../DE-001-green-pipeline-empty-data/README.md) · [DE-006](../DE-006-header-only-file/README.md)
