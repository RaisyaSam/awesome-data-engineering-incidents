# DE-002 · The Missing Nine Days

[Library](../../README.md) · Simulation · Transportation · Intermediate · About 20 minutes

Incremental processing · Workflow orchestration · Data recovery and backfills · Data observability

DuckDB · SQL · Parquet

## The report

A transit operator loads daily boarding totals in pages.

**Expected** · All eleven service dates are present before the checkpoint reaches day eleven.

**Observed** · Only the first and last dates appear and retries return no work.

**P2 High** · Nine days of staffing data vanish before the next timetable review.

```mermaid
flowchart LR
  N0["Daily trips"] --> N1["Cursor"] --> N2["Ridership mart"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-002
incident-lab reproduce DE-002
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**What does the cursor actually certify?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Find missing dates with a calendar spine.

</details>

<details><summary>Hint 2</summary>

Compare the highest date observed with the contiguous dates committed.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-002
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT d::DATE AS missing_day, last_day FROM checkpoint,
generate_series(DATE '2026-01-01',DATE '2026-01-11',INTERVAL 1 DAY) s(d)
WHERE d<=last_day AND d NOT IN (SELECT service_day FROM live) ORDER BY d;
```

```text
missing_day  |  last_day
2026-01-02  |  2026-01-11
2026-01-03  |  2026-01-11
2026-01-04  |  2026-01-11
2026-01-05  |  2026-01-11
2026-01-06  |  2026-01-11
2026-01-07  |  2026-01-11
2026-01-08  |  2026-01-11
2026-01-09  |  2026-01-11
2026-01-10  |  2026-01-11
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Days 2 through 10 are absent even though the cursor reads 11 January.

**Root cause** · The worker uses the newest source date as the checkpoint after processing only the boundary pages.

**Recovery** · Fill the missing interval, validate all dates and advance the cursor within the publication transaction.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
SELECT * FROM trips WHERE service_day BETWEEN DATE '2026-01-01' AND DATE '2026-01-11';
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
UPDATE checkpoint SET last_day=(SELECT max(service_day) FROM live)
WHERE (SELECT count(DISTINCT service_day) FROM live)=11;
```

```sh
incident-lab recover DE-002
incident-lab verify DE-002
incident-lab recover DE-002
incident-lab verify DE-002
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(DISTINCT service_day)=11 AND sum(riders)=1155
AND (SELECT last_day FROM checkpoint)=DATE '2026-01-11' FROM live;
```

After recovery the live slice contains 11 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Track committed contiguous coverage and alarm on gaps even when max dates agree.

**Trade-off** · A calendar spine requires an explicit service calendar for non-operating days.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/statements/transactions)

```sh
python -m pytest -q incidents/DE-002-missing-nine-days tests/test_lifecycle.py -k DE-002
incident-lab reset DE-002
```

Continue with [DE-004](../DE-004-backfill-doubled-revenue/README.md) · [DE-010](../DE-010-partial-api/README.md)
