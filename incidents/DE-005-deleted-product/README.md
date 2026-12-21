# DE-005 · The Deleted Product That Came Back

[Library](../../README.md) · Simulation · Retail · Advanced · About 25 minutes

Change data capture · Streaming and event processing · Incremental processing

DuckDB · SQL · Parquet · Apache Kafka

## The report

A shop retires a recalled product. A delayed update arrives after the deletion.

**Expected** · Only product 82 remains on sale with six units.

**Observed** · Product 81 appears again with eight units.

**P1 Critical** · The checkout could accept orders for recalled stock.

```mermaid
flowchart LR
  N0["Catalogue log"] --> N1["CDC consumer"] --> N2["Stock view"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-005
incident-lab reproduce DE-005
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql). See the single-partition [Kafka companion](../../environments/kafka/events.sh) with `make kafka`.

**Which clock defines the business order of events?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Compare arrival and source sequence for product 81.

</details>

<details><summary>Hint 2</summary>

A delete carries ordering information even when the row disappears.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-005
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT product, max(revision) source_tip, arg_max(revision,arrival) last_applied,
arg_max(op,revision) source_action FROM changes JOIN live USING(product)
GROUP BY product HAVING max(revision)<>arg_max(revision,arrival);
```

```text
product  |  source_tip  |  last_applied  |  source_action
81  |  3  |  2  |  delete
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Source revision 3 deletes product 81 before revision 2 reaches the consumer.

**Root cause** · The consumer ranks arrival time above the source revision.

**Recovery** · Replay the retained event log by source revision, then apply deletes to the serving view.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
WITH latest AS (SELECT * FROM changes
QUALIFY row_number() OVER(PARTITION BY product ORDER BY revision DESC)=1)
SELECT product,units FROM latest WHERE op<>'delete';
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-005
incident-lab verify DE-005
incident-lab recover DE-005
incident-lab verify DE-005
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=1 AND min(product)=82 AND sum(units)=6 FROM live;
```

After recovery the live slice contains 1 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Persist deletion revisions at least through the maximum replay horizon. Reject conflicting equal revisions.

**Trade-off** · Longer retention costs space. The fixture assumes a monotonic source sequence per product.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/functions/window_functions)

```sh
python -m pytest -q incidents/DE-005-deleted-product tests/test_lifecycle.py -k DE-005
incident-lab reset DE-005
```

Continue with [DE-012](../DE-012-tied-timestamps/README.md) · [DE-002](../DE-002-missing-nine-days/README.md)
