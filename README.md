![Awesome Data Engineering Incidents by Raisya Sam · Interactive troubleshooting and recovery labs](website/social-preview.png)

# Awesome Data Engineering Incidents

**Your pipeline succeeded. Your data is wrong. What happens next?**

I built 12 interactive labs to practise investigating data failures across industries. In one retail simulation, Airflow reports success and all four sales files arrive, yet 250 records are missing. You can trace the gap, repair the data and replay the batch to check for duplicates.

[Open the live library](https://raisyasam.github.io/awesome-data-engineering-incidents/) · [Try You’re On Call](https://raisyasam.github.io/awesome-data-engineering-incidents/#on-call) · [Run locally](#quick-start) · [Incident directory](#incident-directory) · [Contribute](CONTRIBUTING.md) · [Roadmap](docs/roadmap.md)

[![Validate incident library](https://github.com/RaisyaSam/awesome-data-engineering-incidents/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/RaisyaSam/awesome-data-engineering-incidents/actions/workflows/validate.yml)

## Quick start

All cases use **synthetic data**. Each includes a broken job, diagnostic SQL, a correction, a bounded replay and a regression test. Follow the investigation in Markdown, run the CLI offline after installation or use the browser playground.

Use Git, Python 3.12 and Make on macOS or Linux. Clone the repository and install the CLI in its own virtual environment. If you already have a checkout, start with `make setup`.

```sh
git clone https://github.com/RaisyaSam/awesome-data-engineering-incidents.git
cd awesome-data-engineering-incidents
make setup
source .venv/bin/activate
incident-lab start DE-006
incident-lab reproduce DE-006
incident-lab diagnose DE-006
```

Decide what you would tell the retail team. Look in `.work/DE-006/` for the four CSVs, `state.db` and `live.parquet`. Then try a repair.

```sh
incident-lab hint DE-006
incident-lab solution DE-006
incident-lab recover DE-006
incident-lab recover DE-006
incident-lab verify DE-006
incident-lab reset DE-006
```

A successful repair restores 1,000 sales, preserves history and produces the same rows on replay. A verification before repair should fail. Reproduction starts over for the selected ID. Reset removes only the lab's generated files.

```sh
incident-lab list
incident-lab search "missing data"
incident-lab list --technology spark
incident-lab list --difficulty advanced
incident-lab test --all
```

### Interactive website

![Incident Lab showing the regional sales challenge, filters and incident directory](assets/library.png)

[Start the on-call investigation](https://raisyasam.github.io/awesome-data-engineering-incidents/#on-call) or [open the SQL playground](https://raisyasam.github.io/awesome-data-engineering-incidents/#DE-006). The SQL engine loads on the first query. For a text-only alternative, [investigate in this README](#on-call).

With Node.js 22 or later and npm, run `make web` after setup. Open [the local investigation](http://127.0.0.1:8769/#on-call). Use `make serve` for subsequent visits and Ctrl+C to stop. The site bundles fonts, syntax highlighting and DuckDB-Wasm locally. Press `/` to search. Bookmarks and completion stay in this browser. A copied link requires another instance at the same address.

<a id="on-call"></a>

## You’re On Call

**08:45 AM** · Retail operations cannot see one region in yesterday’s dashboard. Replenishment decisions are due. Which evidence would you ask for before authorising a rerun?

| Airflow | Delivered | Expected | Loaded | Missing |
|---|---:|---:|---:|---:|
| SUCCESS | 4 of 4 | 1,000 | 750 | 250 |

<details><summary>Inspect orchestration logs</summary>

Simulated trace · 08:10 file arrival passed, 08:12 loaded 750 rows, 08:13 publication succeeded. No volume check ran.

</details>
<details><summary>Check file sizes</summary>

Bytes from the synthetic delivery · East 3,022, North 3,164, South 3,272, West 22.

</details>
<details><summary>Validate source rows</summary>

North, East and South each contain 250 data rows. West contains zero.

</details>
<details><summary>Inspect warehouse partitions</summary>

Three regions each contain 250 rows. West has no rows for this day.

</details>
<details><summary>Compare historical volumes</summary>

The three earlier synthetic West deliveries contained 244, 259 and 251 sales.

</details>
<details><summary>Review the transformation</summary>

The loader copies every delivered record without a join or region predicate.

</details>
<details><summary>Inspect the watermark</summary>

The last complete day is D−2. All four arrivals belong to the requested D−1 window.

</details>
<details><summary>Reveal additional evidence</summary>

West.csv ends immediately after `sale_id,region,units`. The control count is 250.

</details>
<details><summary>Hint 1</summary>

Compare the smallest file with its peers.

</details>
<details><summary>Hint 2</summary>

Count rows below each header before tracing the warehouse.

</details>
<details><summary>Would you retry, publish zero or request a replacement?</summary>

A retry reads the same 750 rows. Publishing zero turns a missing observation into a business claim. The exporter stopped after the West header and the sensor only checked delivery. Request a replacement, reconcile it with the regional manifest and replay the day. Loaded sales go from **750 to 1,000** and missing rows from **250 to zero**. Require an explicit declaration for a genuinely quiet day.

[Inspect the executable repair and its tests](incidents/DE-006-header-only-file/README.md)

</details>

## Featured investigations

- **Reconciliation** · [How can four payments still total 8,600 cents when one is missing?](incidents/DE-003-balanced-missing-records/README.md)
- **Backfills** · [How do you replay a date without doubling revenue?](incidents/DE-004-backfill-doubled-revenue/README.md)
- **Distributed execution** · [What would persuade you to salt a key?](incidents/DE-007-spark-skew/README.md)

## Incident directory

Use browser search here, filter the web library or run `incident-lab search "missing data"`. Times and impact levels are estimates for these fictional scenarios.

| ID | Incident | Industry | Level | Impact | Minutes |
|---|---|---|---|---|---:|
| DE-001 | [The Pipeline Is Green, but the Dashboard Is Empty](incidents/DE-001-green-pipeline-empty-data/README.md) | Hospitality | Beginner | P2 | 10 |
| DE-002 | [The Missing Nine Days](incidents/DE-002-missing-nine-days/README.md) | Transportation | Intermediate | P2 | 20 |
| DE-003 | [Everything Balances, but Records Are Missing](incidents/DE-003-balanced-missing-records/README.md) | Financial services | Intermediate | P1 | 20 |
| DE-004 | [The Backfill That Doubled Revenue](incidents/DE-004-backfill-doubled-revenue/README.md) | E-commerce | Intermediate | P1 | 15 |
| DE-005 | [The Deleted Product That Came Back](incidents/DE-005-deleted-product/README.md) | Retail | Advanced | P1 | 25 |
| DE-006 | [The File Arrived, but the Data Didn't](incidents/DE-006-header-only-file/README.md) | Retail | Beginner | P2 | 15 |
| DE-007 | [Why Is One Spark Task Still Running?](incidents/DE-007-spark-skew/README.md) | Aviation | Advanced | P2 | 30 |
| DE-008 | [The Midnight Transaction](incidents/DE-008-midnight-transaction/README.md) | Transportation | Intermediate | P2 | 15 |
| DE-009 | [The Column That Broke the Pipeline](incidents/DE-009-column-change/README.md) | Healthcare operations | Intermediate | P2 | 20 |
| DE-010 | [The API That Stopped Halfway](incidents/DE-010-partial-api/README.md) | Subscription platforms | Intermediate | P2 | 20 |
| DE-011 | [The Join That Multiplied Everything](incidents/DE-011-join-multiplication/README.md) | Logistics | Intermediate | P2 | 20 |
| DE-012 | [The Latest Record Is Not Always the Correct Record](incidents/DE-012-tied-timestamps/README.md) | Subscription platforms | Advanced | P2 | 25 |

### Difficulty index

- **Beginner** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md)
- **Intermediate** · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-009](incidents/DE-009-column-change/README.md) · [DE-010](incidents/DE-010-partial-api/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md)
- **Advanced** · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Expert** · [Future scope](docs/roadmap.md)

### Technology index

- **Python** · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-010](incidents/DE-010-partial-api/README.md)
- **SQL** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-009](incidents/DE-009-column-change/README.md) · [DE-010](incidents/DE-010-partial-api/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Apache Airflow** · [DE-006](incidents/DE-006-header-only-file/README.md)
- **Apache Spark** · [DE-007](incidents/DE-007-spark-skew/README.md)
- **Apache Kafka** · [DE-005](incidents/DE-005-deleted-product/README.md)
- **Apache Flink** · [Future scope](docs/roadmap.md)
- **Snowflake** · [Future scope](docs/roadmap.md)
- **dbt** · [Future scope](docs/roadmap.md)
- **PostgreSQL** · [Future scope](docs/roadmap.md)
- **MySQL** · [Future scope](docs/roadmap.md)
- **DuckDB** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-009](incidents/DE-009-column-change/README.md) · [DE-010](incidents/DE-010-partial-api/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **AWS S3** · [Future scope](docs/roadmap.md)
- **Apache Iceberg** · [Future scope](docs/roadmap.md)
- **Delta Lake** · [Future scope](docs/roadmap.md)
- **Parquet** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-009](incidents/DE-009-column-change/README.md) · [DE-010](incidents/DE-010-partial-api/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Docker** · [Container suite](compose.yaml) · All core cases
- **Kubernetes** · [Future scope](docs/roadmap.md)

### Category index

- **Data ingestion** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-009](incidents/DE-009-column-change/README.md) · [DE-010](incidents/DE-010-partial-api/README.md)
- **Data transformation** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-007](incidents/DE-007-spark-skew/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md)
- **Data warehousing** · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md)
- **Workflow orchestration** · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md)
- **Distributed computing** · [DE-007](incidents/DE-007-spark-skew/README.md)
- **Streaming and event processing** · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Data quality** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-009](incidents/DE-009-column-change/README.md)
- **Data modelling** · [DE-011](incidents/DE-011-join-multiplication/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Data lake and lakehouse** · [Future scope](docs/roadmap.md)
- **Change data capture** · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Incremental processing** · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md) · [DE-005](incidents/DE-005-deleted-product/README.md) · [DE-010](incidents/DE-010-partial-api/README.md) · [DE-012](incidents/DE-012-tied-timestamps/README.md)
- **Schema evolution** · [DE-009](incidents/DE-009-column-change/README.md)
- **Data reconciliation** · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-008](incidents/DE-008-midnight-transaction/README.md) · [DE-011](incidents/DE-011-join-multiplication/README.md)
- **Data observability** · [DE-001](incidents/DE-001-green-pipeline-empty-data/README.md) · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-003](incidents/DE-003-balanced-missing-records/README.md) · [DE-006](incidents/DE-006-header-only-file/README.md) · [DE-010](incidents/DE-010-partial-api/README.md)
- **Performance optimisation** · [DE-007](incidents/DE-007-spark-skew/README.md)
- **Cloud cost optimisation** · [Future scope](docs/roadmap.md)
- **Data recovery and backfills** · [DE-002](incidents/DE-002-missing-nine-days/README.md) · [DE-004](incidents/DE-004-backfill-doubled-revenue/README.md)
- **Time zones and date handling** · [DE-008](incidents/DE-008-midnight-transaction/README.md)
- **API integration** · [DE-010](incidents/DE-010-partial-api/README.md)
- **Database migrations** · [Future scope](docs/roadmap.md)
- **File processing** · [DE-006](incidents/DE-006-header-only-file/README.md)
- **Data governance** · [DE-009](incidents/DE-009-column-change/README.md)

## Incident architecture

```mermaid
flowchart LR
  A[Synthetic source] --> B[Broken job]
  B --> C[Active slice]
  C --> D[Diagnostic query]
  D --> E[Corrected candidate]
  E --> F[Transactional replay]
  F --> G{Exact rows and history intact?}
  G -->|No, roll back| D
  G -->|Yes| H[Commit and export Parquet]
  I[Expected rows and protected history] --> G
```

[Design and severity guide](docs/design.md) · [Runtime instructions](docs/runtimes.md) · [Data contract](docs/interfaces.md) · [Validation record](docs/progress.md)

## Learn, test and contribute

Start with DE-001 and DE-006 to separate delivery from completeness. Investigate grain with DE-003 and DE-011. Try DE-002 and DE-004 before tackling ordering, skew and ties in DE-005, DE-007 and DE-012. For interview practice, explain the smallest safe repair, one counterexample and how you would prove that a retry is harmless.

Run `make check` for tests, style, generated evidence and local links. Run `make browser` after the web build with Chrome installed. The opt-in `make docker`, `make kafka`, `make airflow` and `make spark` exercises are independent of the default CLI.

Have another failure pattern? [Submit an original simulation](CONTRIBUTING.md) or pick a [first contribution](docs/review.md). Please read the [code of conduct](CODE_OF_CONDUCT.md).

## Limits and ownership

Small deterministic fixtures make a failure inspectable. They do not measure production throughput. The SQL models simplify infrastructure. Optional single-machine companions cover Kafka, Airflow and Spark. There is no managed cloud execution. Never use operational credentials, logs or customer data. Review code before running a contribution.

Maintained by [Raisya Sam](https://github.com/RaisyaSam) · [MIT licence](LICENSE) · [Changes](CHANGELOG.md) · [Third-party notices](docs/notices.md)
