# DE-006 · The File Arrived, but the Data Didn't

[Library](../../README.md) · Simulation · Retail · Beginner · About 15 minutes

Data ingestion · File processing · Workflow orchestration · Data quality · Data observability

DuckDB · SQL · Parquet · Python · Apache Airflow

## The report

At 08:45 retail operations reports that yesterday’s sales dashboard is missing one region. Four files arrived and the simulated Airflow run succeeded.

**Expected** · Four regions each supply 250 sales, for 1,000 rows.

**Observed** · The dashboard shows 750 sales. All four file names are present.

**P2 High** · The buyer has incomplete demand data for one region before the replenishment deadline.

```mermaid
flowchart LR
  N0["Regional CSVs"] --> N1["Delivery sensor"] --> N2["Daily sales"]
```

## Reproduce

[Install once](../../README.md#quick-start), then run from the repository root.

```sh
incident-lab start DE-006
incident-lab reproduce DE-006
```

Read the [synthetic inputs](data/setup.sql) and [failing job](broken/run.sql). The CLI writes four real CSVs. Compare their sizes in `.work/DE-006`. Try the [Airflow gate](../../environments/airflow/check.sh) with `make airflow`.

**Which signal separates an empty delivery from a transformation loss?** Write down a prediction before opening the evidence.

<details><summary>Hint 1</summary>

Compare file sizes across the four regions.

</details>

<details><summary>Hint 2</summary>

Count data rows beneath each header before following the warehouse query.

</details>

<details><summary>Inspect the diagnostic and the observed evidence</summary>

```sh
incident-lab diagnose DE-006
```

[Diagnostic query](investigation/diagnose.sql)

```sql
SELECT r.region,250 AS planned,count(l.sale_id) AS loaded,
250-count(l.sale_id) AS missing FROM regions r
LEFT JOIN live l USING(region) GROUP BY r.region ORDER BY r.region;
```

```text
region  |  planned  |  loaded  |  missing
East  |  250  |  250  |  0
North  |  250  |  250  |  0
South  |  250  |  250  |  0
West  |  250  |  0  |  250
```

</details>

<details><summary>Reveal the cause, repair and verification</summary>

**Finding** · West has a valid header and no sale rows. Its downstream partition is also empty.

**Root cause** · The exporter stopped after writing the header. The workflow checked presence alone.

**Recovery** · Obtain a replacement West file from the simulated source. Validate the control count and rebuild the affected day.

[Build the candidate](solution/fix.sql) and [replay the affected slice](recovery/replay.sql) within the runner transaction.

```sql
-- Materialise the replacement before swapping the affected records.
CREATE OR REPLACE TEMP TABLE west AS FROM replacement;
DELETE FROM delivery WHERE region='West';
INSERT INTO delivery SELECT * FROM west;
CREATE OR REPLACE VIEW candidate AS
SELECT * FROM delivery WHERE (SELECT count(*) FROM
(SELECT region FROM delivery GROUP BY region HAVING count(DISTINCT sale_id)=250))=4;
DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
```

```sh
incident-lab recover DE-006
incident-lab verify DE-006
incident-lab recover DE-006
incident-lab verify DE-006
```

[Business assertion](tests/verify.sql)

```sql
SELECT count(DISTINCT sale_id)=1000 AND count(*)=1000
AND (SELECT min(n)=250 AND max(n)=250 FROM
(SELECT region,count(*) n FROM live GROUP BY region)) FROM live;
```

After recovery the live slice contains 1,000 rows with 0 row differences. The CLI compares both directions including duplicates and checks the protected slice. If a check fails, keep the old publication and inspect the diagnostic again.

**Prevention** · Require per-region manifests and an explicit zero-sales declaration before accepting an empty file.

**Trade-off** · A fixed count fits this exercise only. Real thresholds must allow closures and seasonality.

</details>

## Regression checks

[Failure signature](tests/test_case.py) · [Two replays and unaffected history](../../tests/test_lifecycle.py) · [Technical reference](https://duckdb.org/docs/stable/data/csv/overview)

```sh
python -m pytest -q incidents/DE-006-header-only-file tests/test_lifecycle.py -k DE-006
incident-lab reset DE-006
```

Continue with [DE-001](../DE-001-green-pipeline-empty-data/README.md) · [DE-010](../DE-010-partial-api/README.md)
