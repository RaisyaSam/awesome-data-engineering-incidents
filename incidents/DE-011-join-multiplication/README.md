# DE-011 · The Join That Multiplied Everything

[Library](../../README.md) · Simulation · Logistics · Intermediate · About 20 minutes

Data transformation · Data modelling · Data warehousing · Data reconciliation

DuckDB · SQL · Parquet

## The report

A carrier bills by parcel mass. Each shipment has multiple items and tracking scans.

**Expected** · Shipment A weighs 5 kg and B weighs 4 kg.

**Observed** · The report shows 14 kg across five join rows.

**P2 High** · Clients would be overcharged for parcels with several scans.

```mermaid
flowchart LR
  N0["Parcel lines"] --> N1["Scan enrichment"] --> N2["Weight report"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-011
incident-lab reproduce DE-011
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**What should one row mean before and after this join?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Count rows by shipment in each input.

</details>

<details><summary>Hint 2</summary>

Join two lines to two scans by hand.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-011
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT shipment, sum(i.kg) AS source_kg, l.kg AS reported_kg
FROM items i JOIN live l USING(shipment)
GROUP BY shipment,l.kg HAVING sum(i.kg)<>l.kg ORDER BY shipment;
```

```text
shipment  |  source_kg  |  reported_kg
A  |  5  |  10
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · A produces four rows because each item matches both scans.

**Root cause** · Both sides have repeated shipment keys. The join changes the grain before summing.

**Recovery** · Aggregate lines per shipment and reduce scans to one latest timestamp first.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
WITH mass AS (SELECT shipment,sum(kg) kg FROM items GROUP BY shipment),
latest AS (SELECT shipment,max(hour_seen) last_seen FROM scans GROUP BY shipment)
SELECT shipment,kg,last_seen FROM mass JOIN latest USING(shipment);
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-011
incident-lab verify DE-011
incident-lab recover DE-011
incident-lab verify DE-011
```

[Business assertion](tests/verify.sql)

```sql
SELECT sum(kg)=9 AND count(*)=2 AND max(last_seen)=9 FROM live;
```

After recovery the live slice contains 2 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Assert the grain on both sides and compare mass before and after enrichment.

**Trade-off** · Pre-aggregation discards scan detail. Keep raw scans for tracing.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/query_syntax/from)

```sh
python -m pytest -q incidents/DE-011-join-multiplication tests/test_lifecycle.py -k DE-011
incident-lab reset DE-011
```

Continue with [DE-001](../DE-001-green-pipeline-empty-data/README.md) · [DE-004](../DE-004-backfill-doubled-revenue/README.md)
