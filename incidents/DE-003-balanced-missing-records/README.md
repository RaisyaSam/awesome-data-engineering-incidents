# DE-003 · Everything Balances, but Records Are Missing

[Library](../../README.md) · Simulation · Financial services · Intermediate · About 20 minutes

Data reconciliation · Data quality · Data observability

DuckDB · SQL · Parquet

## The report

A fictional clearing desk checks four transfer instructions in integer cents.

**Expected** · Every instruction has one payout and the total is 8,600 cents.

**Observed** · Four entries and 8,600 cents pass the summary check. One recipient reports a missing payout.

**P1 Critical** · Release would leave one transfer unpaid and another paid twice.

```mermaid
flowchart LR
  N0["Transfer book"] --> N1["Clearing file"] --> N2["Settlement control"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-003
incident-lab reproduce DE-003
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**Which identities disappear when you group everything together?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Check distinct transfer IDs, not just file references.

</details>

<details><summary>Hint 2</summary>

Pre-aggregate the clearing side before joining the book.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-003
```

[Diagnostic query](investigation/diagnose.sql)

```sql
WITH paid AS (SELECT transfer_id,count(*) n,sum(cents) amount FROM live GROUP BY transfer_id)
SELECT transfer_id,coalesce(n,0) payouts,coalesce(amount,0)-coalesce(cents,0) delta_cents
FROM instructions FULL JOIN paid USING(transfer_id)
WHERE n IS DISTINCT FROM 1 OR amount IS DISTINCT FROM cents ORDER BY transfer_id;
```

```text
transfer_id  |  payouts  |  delta_cents
12  |  0  |  -2100
13  |  2  |  2100
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Transfer 12 is absent. Two references pay transfer 13. Each error is 2,100 cents in magnitude.

**Root cause** · The control checks net totals without enforcing one payout per transfer.

**Recovery** · Hold publication and request a confirmed replacement file. Reconcile both directions before release.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
SELECT transfer_id, cents FROM authorised;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-003
incident-lab verify DE-003
incident-lab recover DE-003
incident-lab verify DE-003
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=4 AND count(DISTINCT transfer_id)=4 AND sum(cents)=8600 FROM live;
```

After recovery the live slice contains 4 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Monitor missing IDs, duplicate counts and gross absolute exposure separately.

**Trade-off** · A one-to-one rule needs refinement for legitimate split settlements. This repair changes the reporting copy only.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/query_syntax/groupby)

```sh
python -m pytest -q incidents/DE-003-balanced-missing-records tests/test_lifecycle.py -k DE-003
incident-lab reset DE-003
```

Continue with [DE-004](../DE-004-backfill-doubled-revenue/README.md) · [DE-011](../DE-011-join-multiplication/README.md)
