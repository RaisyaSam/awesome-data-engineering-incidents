# DE-008 · The Midnight Transaction

[Library](../../README.md) · Simulation · Transportation · Intermediate · About 15 minutes

Time zones and date handling · Data transformation · Data reconciliation

DuckDB · SQL · Parquet

## The report

A commuter taps in near midnight in Kuala Lumpur. The service day starts at local midnight.

**Expected** · The boundary falls at 16:00 UTC. One tap belongs to 31 May and two to 1 June.

**Observed** · The first June tap appears on the May close.

**P2 High** · Two accounting periods disagree at month end.

```mermaid
flowchart LR
  N0["UTC taps"] --> N1["Service calendar"] --> N2["Fare report"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-008
incident-lab reproduce DE-008
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql).

**At what instant does June start for this station?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Keep the instant intact until the final date projection.

</details>

<details><summary>Hint 2</summary>

Compare taps one second either side of 16:00 UTC.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-008
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT tap_id, utc_time, utc_time+INTERVAL 8 HOUR AS station_time,service_day
FROM taps JOIN live USING(tap_id)
WHERE (utc_time+INTERVAL 8 HOUR)::DATE<>service_day;
```

```text
tap_id  |  utc_time  |  station_time  |  service_day
42  |  2026-05-31 16:00:00  |  2026-06-01 00:00:00  |  2026-05-31
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Tap 42 is exactly midnight locally but is still dated May in UTC.

**Root cause** · The transform casts a UTC clock reading to a date before applying the station offset.

**Recovery** · Apply the contracted UTC+08 offset before taking the date. Republish both days.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW candidate AS SELECT tap_id,
(utc_time+INTERVAL 8 HOUR)::DATE AS service_day FROM taps;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-008
incident-lab verify DE-008
incident-lab recover DE-008
incident-lab verify DE-008
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(*)=3 AND countif(service_day=DATE '2026-06-01')=2 FROM live;
```

After recovery the live slice contains 3 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Test month and year boundaries and carry the service zone with each station.

**Trade-off** · A fixed offset is deliberately limited to this Malaysian fixture. Use named zones with transition tests elsewhere.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/sql/functions/date)

```sh
python -m pytest -q incidents/DE-008-midnight-transaction tests/test_lifecycle.py -k DE-008
incident-lab reset DE-008
```

Continue with [DE-002](../DE-002-missing-nine-days/README.md) · [DE-012](../DE-012-tied-timestamps/README.md)
