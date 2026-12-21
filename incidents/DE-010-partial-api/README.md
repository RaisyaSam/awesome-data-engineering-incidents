# DE-010 · The API That Stopped Halfway

[Library](../../README.md) · Simulation · Subscription platforms · Intermediate · About 20 minutes

API integration · Data ingestion · Data observability · Incremental processing

DuckDB · SQL · Parquet · Python

## The report

A subscription platform synchronises licence assignments over a paginated interface.

**Expected** · All six assignments must be visible and the last cursor must be terminal.

**Observed** · The extractor reports success after three rows.

**P2 High** · Support staff would revoke access for half the accounts.

```mermaid
flowchart LR
  N0["Cursor API"] --> N1["Page buffer"] --> N2["Licence register"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-010
incident-lab reproduce DE-010
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql). The CLI cross-checks its SQL trace against a [Python cursor service](../../incident_lab/core/pages.py). No external API is called.

**How does the extractor know it has reached the end?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Compare the page journal with the provider control total.

</details>

<details><summary>Hint 2</summary>

Inspect the cursor returned by the last successful response.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-010
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT p.next_token AS outstanding,max(a.status) AS response,
6-(SELECT count(*) FROM live) AS shortfall FROM pages p
JOIN attempts a ON a.token=p.next_token
WHERE (SELECT count(*) FROM live)<6 GROUP BY 1;
```

```text
outstanding  |  response  |  shortfall
c7  |  503  |  3
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · The first response has a continuation token. A transient 503 interrupts the second request.

**Root cause** · A failed fetch is treated as end of input and a partial buffer is published.

**Recovery** · Retry the outstanding cursor, require a terminal response and validate the manifest before swapping the buffer.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
WITH RECURSIVE chain AS (
 SELECT * FROM pages WHERE token='start'
 UNION SELECT p.* FROM pages p JOIN chain c ON c.next_token=p.token
)
SELECT i AS licence FROM chain,range(lo,hi+1) r(i)
WHERE EXISTS (SELECT 1 FROM chain WHERE next_token IS NULL);
INSERT INTO attempts SELECT 'c7',200 WHERE NOT EXISTS
(SELECT 1 FROM attempts WHERE token='c7' AND status=200);
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active',* FROM candidate
WHERE (SELECT count(DISTINCT licence) FROM candidate)=6;
```

```sh
incident-lab recover DE-010
incident-lab verify DE-010
incident-lab recover DE-010
incident-lab verify DE-010
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=6 AND count(DISTINCT licence)=6 AND max(licence)=6 FROM live;
```

After recovery the live slice contains 6 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Reject cursor loops and enforce a bounded retry budget. Preserve the previous snapshot on exhaustion.

**Trade-off** · Holding a complete snapshot requires staging space but prevents partial visibility.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/query_syntax/with)

```sh
python -m pytest -q incidents/DE-010-partial-api tests/test_lifecycle.py -k DE-010
incident-lab reset DE-010
```

Continue with [DE-002](../DE-002-missing-nine-days/README.md) · [DE-006](../DE-006-header-only-file/README.md)
