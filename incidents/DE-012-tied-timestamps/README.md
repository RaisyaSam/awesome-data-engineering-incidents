# DE-012 · The Latest Record Is Not Always the Correct Record

[Library](../../README.md) · Simulation · Subscription platforms · Advanced · About 25 minutes

Data modelling · Change data capture · Incremental processing · Streaming and event processing

DuckDB · SQL · Parquet

## The report

A customer changes plans twice in the same second. A replay reverses file order.

**Expected** · The authoritative revision 8 enables the team plan for account A.

**Observed** · Two valid input orders produce different winners for A.

**P2 High** · Users could lose purchased access after a replay.

```mermaid
flowchart LR
  N0["Plan revisions"] --> N1["Deduplication"] --> N2["Entitlements"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-012
incident-lab reproduce DE-012
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**Can two different plans satisfy the latest timestamp rule?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Find tied update times with distinct payloads.

</details>

<details><summary>Hint 2</summary>

Compare a forward and a reversed file order under the same timestamp rule.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-012
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT account,updated_second,first(plan ORDER BY file_pos) forward_winner,
first(plan ORDER BY file_pos DESC) reverse_winner FROM changes
GROUP BY account,updated_second HAVING count(DISTINCT plan)>1;
```

```text
account  |  updated_second  |  forward_winner  |  reverse_winner
A  |  10  |  basic  |  team
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Both plans share the same second. The earlier revision wins when its file is scanned first.

**Root cause** · A timestamp alone defines a partial order. The broken query models one legal tie order using file position.

**Recovery** · Use the producer revision to resolve ties and reject different payloads at the same revision.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
WITH versions AS (
 SELECT account,revision,max(updated_second) stamp,
 CASE WHEN count(DISTINCT plan)>1 THEN error('Conflicting revision') ELSE max(plan) END plan
 FROM changes GROUP BY account,revision
)
SELECT account,plan FROM versions
QUALIFY row_number() OVER(PARTITION BY account ORDER BY stamp DESC,revision DESC)=1;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-012
incident-lab verify DE-012
incident-lab recover DE-012
incident-lab verify DE-012
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=2 AND countif(account='A' AND plan='team')=1 FROM live;
```

After recovery the live slice contains 2 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Permute arrivals in regression tests. Enforce a unique payload per key and revision.

**Trade-off** · An arbitrary stable hash would be reproducible but cannot establish business authority.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/functions/window_functions)

```sh
python -m pytest -q incidents/DE-012-tied-timestamps tests/test_lifecycle.py -k DE-012
incident-lab reset DE-012
```

Continue with [DE-005](../DE-005-deleted-product/README.md) · [DE-008](../DE-008-midnight-transaction/README.md)
