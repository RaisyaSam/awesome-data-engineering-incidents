# DE-007 · Why Is One Spark Task Still Running?

[Library](../../README.md) · Simulation · Aviation · Advanced · About 30 minutes

Distributed computing · Performance optimisation · Data transformation

DuckDB · SQL · Parquet · Apache Spark · Python

## The report

An airport network rebuilds connection counts. One hub dominates the workload.

**Expected** · Eight logical buckets should each receive at most 2,000 events while preserving origin totals.

**Observed** · One bucket gets 9,000 of the 10,000 events. Other workers finish early.

**P2 High** · A single slow partition threatens the operations reporting deadline.

```mermaid
flowchart LR
  N0["Boardings"] --> N1["Shuffle"] --> N2["Airport totals"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-007
incident-lab reproduce DE-007
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql). Run `make spark` to measure [real local Spark partitions](../../environments/spark/skew.py). The core exercise models partition sizes in SQL.

**Does adding partitions split rows that share the same key?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Measure the maximum and median load rather than elapsed time alone.

</details>

<details><summary>Hint 2</summary>

Check the origin mix of the busiest bucket.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-007
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT bucket,load_rows,round(load_rows/avg(load_rows) OVER(),2) AS load_ratio
FROM live ORDER BY load_rows DESC,bucket;
```

```text
bucket  |  load_rows  |  load_ratio
0  |  9000  |  7.2
1  |  143  |  0.11
2  |  143  |  0.11
3  |  143  |  0.11
4  |  143  |  0.11
6  |  143  |  0.11
7  |  143  |  0.11
5  |  142  |  0.11
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · Nine in ten rows have the same origin. Hashing that key keeps the group together.

**Root cause** · Partitioning on origin concentrates work at the hub. The SQL model counts work units, not seconds.

**Recovery** · Split by deterministic event salt, count partial groups, then recombine by origin.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
CREATE OR REPLACE VIEW partials AS
SELECT event_id%8 bucket,origin,count(*) n FROM events GROUP BY 1,2;
CREATE OR REPLACE VIEW rebuilt AS SELECT origin,sum(n) n FROM partials GROUP BY origin;
CREATE OR REPLACE VIEW candidate AS SELECT bucket,sum(n) load_rows FROM partials GROUP BY bucket;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate
WHERE NOT EXISTS ((SELECT origin,count(*) FROM events GROUP BY origin EXCEPT ALL FROM rebuilt)
UNION ALL (FROM rebuilt EXCEPT ALL SELECT origin,count(*) FROM events GROUP BY origin));
```

```sh
incident-lab recover DE-007
incident-lab verify DE-007
incident-lab recover DE-007
incident-lab verify DE-007
```

[Business assertion](tests/verify.sql)

```sql
SELECT sum(load_rows)=10000 AND max(load_rows)<=2000 AND count(*)=8 FROM live;
```

After recovery the live slice contains 8 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Inspect task input size and duration distributions. Re-run the native Spark companion for actual partitions.

**Trade-off** · A second aggregation has overhead. Salting helps decomposable operations under skew and can hurt uniform workloads.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://spark.apache.org/docs/3.5.7/sql-performance-tuning.html)

```sh
python -m pytest -q incidents/DE-007-spark-skew tests/test_lifecycle.py -k DE-007
incident-lab reset DE-007
```

Continue with [DE-011](../DE-011-join-multiplication/README.md) · [DE-005](../DE-005-deleted-product/README.md)
