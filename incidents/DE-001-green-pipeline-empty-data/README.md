# DE-001 · The Pipeline Is Green, but the Dashboard Is Empty

[Library](../../README.md) · Simulation · Hospitality · Beginner · About 10 minutes

Data ingestion · Data transformation · Data quality · Data observability

DuckDB · SQL · Parquet

## The report

A hotel allocates desk staff using a confirmed arrivals feed.

**Expected** · Two bookings qualify and one was cancelled.

**Observed** · The job exits normally with no arrivals.

**P2 High** · The morning shift is understaffed across the property.

```mermaid
flowchart LR
  N0["Booking feed"] --> N1["State filter"] --> N2["Arrivals mart"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-001
incident-lab reproduce DE-001
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**Where do the first rows disappear?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Count raw states before checking the dashboard.

</details>

<details><summary>Hint 2</summary>

Compare spelling and case with the filter literal.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-001
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT state, count(*) AS incoming, count(l.booking_id) AS visible
FROM bookings LEFT JOIN live l USING(booking_id)
GROUP BY state ORDER BY state;
```

```text
state  |  incoming  |  visible
BOOKED  |  2  |  0
CANCELLED  |  1  |  0
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · The vendor now sends BOOKED for two reservations.

**Root cause** · The filter still recognises only confirmed. A successful query can return nothing.

**Recovery** · Map both approved labels to one state and replace the affected arrival list.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS
SELECT booking_id FROM bookings
WHERE lower(trim(state)) IN ('confirmed','booked');
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-001
incident-lab verify DE-001
incident-lab recover DE-001
incident-lab verify DE-001
```

[Business assertion](tests/verify.sql)

```sql
SELECT coalesce(list(booking_id ORDER BY booking_id),[])=[31,33] FROM live;
```

After recovery the live slice contains 2 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Monitor accepted state coverage and alert on unknown codes.

**Trade-off** · Explicit aliases need maintenance but avoid treating cancellations as bookings.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/query_syntax/where)

```sh
python -m pytest -q incidents/DE-001-green-pipeline-empty-data tests/test_lifecycle.py -k DE-001
incident-lab reset DE-001
```

Continue with [DE-004](../DE-004-backfill-doubled-revenue/README.md) · [DE-011](../DE-011-join-multiplication/README.md)
