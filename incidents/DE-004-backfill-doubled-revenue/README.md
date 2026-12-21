# DE-004 · The Backfill That Doubled Revenue

[Library](../../README.md) · Simulation · E-commerce · Intermediate · About 15 minutes

Incremental processing · Data recovery and backfills · Data warehousing

DuckDB · SQL · Parquet

## The report

A marketplace reruns a completed sales day after an export timeout.

**Expected** · Three line items contribute 4,200 cents.

**Observed** · The ledger jumps to 8,400 cents with no new orders.

**P1 Critical** · A pending payout would double every merchant credit in the slice.

```mermaid
flowchart LR
  N0["Order lines"] --> N1["Backfill"] --> N2["Sales ledger"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-004
incident-lab reproduce DE-004
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**Can an operator safely retry after losing the acknowledgement?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Compare physical rows and unique line IDs.

</details>

<details><summary>Hint 2</summary>

Two legitimate lines have the same price. Avoid SUM DISTINCT.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-004
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT line_id, count(*) AS copies, sum(cents) AS booked_cents
FROM live GROUP BY line_id HAVING count(*)>1 ORDER BY line_id;
```

```text
line_id  |  copies  |  booked_cents
1  |  2  |  2400
2  |  2  |  2400
3  |  2  |  3600
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · All three IDs occur twice after the retry.

**Root cause** · An append-only job mistakes a retry for a new delivery.

**Recovery** · Stage the complete day and replace exactly its slice in one transaction.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
SELECT line_id, cents FROM orders;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-004
incident-lab verify DE-004
incident-lab recover DE-004
incident-lab verify DE-004
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=3 AND count(DISTINCT line_id)=3 AND sum(cents)=4200 FROM live;
```

After recovery the live slice contains 3 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Replay every fixture twice in CI and reconcile line identities.

**Trade-off** · Replacement is simple for complete slices. Partial feeds need keyed upserts.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/statements/transactions)

```sh
python -m pytest -q incidents/DE-004-backfill-doubled-revenue tests/test_lifecycle.py -k DE-004
incident-lab reset DE-004
```

Continue with [DE-001](../DE-001-green-pipeline-empty-data/README.md) · [DE-011](../DE-011-join-multiplication/README.md)
