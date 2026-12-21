# Running the labs

## Local shell

Use Python 3.12, GNU Make and a POSIX shell. `make setup PYTHON=python3.12` creates a local virtual environment and installs this checkout in editable mode with the test tools. Some macOS directories mark all files hidden, so Python skips the editable .pth loader. On macOS setup links only the local module into the dedicated virtual environment to keep the CLI usable. Activate using `source .venv/bin/activate`. The package depends on the checkout for cases and is not a standalone wheel.

Run `incident-lab start DE-001`, then `incident-lab reproduce DE-001`. For an independent investigation, open the database after the CLI exits.

```sh
python -c "import duckdb; print(duckdb.connect('.work/DE-001/state.db',read_only=True).sql('FROM bookings'))"
```

Try your own correction in the case’s `solution/fix.sql`. You can run recovery immediately. After changing inputs or the broken job, reproduce again. Keep personal files outside `.work`. A successful reset only removes recognised generated names under the selected marked directory. A database is single-writer. CSV delivery and derived Parquet exports are outside the database transaction. If export fails, rerun recovery to refresh the derivative.

## Optional environments

- `make docker` builds the [core container](../environments/duckdb/Dockerfile) and runs the Python suite without runtime networking.
- `make kafka` runs [DE-005](../environments/kafka/events.sh) in a temporary single-broker [Kafka](https://kafka.apache.org/quickstart/) container. Check the exact sent and consumed sequence, then compare last arrival with highest revision. The producer submits revision 2 after revision 3. This is upstream disorder within an ordered partition.
- `make airflow` runs [DE-006](../environments/airflow/shift.py) with a temporary metadata store and three [Airflow DAG runs](https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html). Expect a false success, a deliberate task failure at the gate, then a complete publication after redelivery. The wrapper requires all three outcomes. No persistent scheduler is started.
- `make spark` uses Python 3.12 and a second virtual environment with [PySpark and Java](../environments/spark/requirements.txt). The launcher selects the bundled Java 17 for this process and checks the running JVM. Your shell’s JAVA_HOME is left intact. [DE-007](../environments/spark/skew.py) runs local[2], compares eight actual RDD partitions and checks counts by origin. Per-task processing times vary and exclude scheduling and shuffle. This is an explicit key-splitting experiment. See [Spark SQL tuning](https://spark.apache.org/docs/3.5.7/sql-performance-tuning.html) for alternative skew handling.

Docker Compose v2 needs network access to pull images. See [image defaults](../compose.yaml) and set KAFKA_IMAGE or AIRFLOW_IMAGE to an equivalent official tag if a mirror is unavailable. The temporary containers do not expose ports. `docker compose --profile kafka --profile airflow down` removes the project network after use.

## Static site and browser tests

`make build` installs locked Node dependencies with install scripts disabled and builds local assets. `make serve` serves only website on loopback. `make browser` requires Google Chrome on the host and python3 on PATH. It starts and closes an ephemeral server and isolated browser profile. Test screenshots stay under .local. For another port, run `make serve PORT=8770`.

No build service or database server is needed at runtime. After validation on main, the workflow packages only the website directory and deploys it to GitHub Pages. Pull requests run validation without deployment permissions. The site uses relative asset paths and hash routes. Serve .wasm as application/wasm. Each query instantiates a fresh [DuckDB-Wasm worker](https://duckdb.org/docs/2.0/clients/wasm/instantiation.html) on demand. Allow roughly 40 MB for the initial Wasm asset. The exercise accepts one read query, limits results to 100 rows and terminates a slow worker after 20 seconds. The browser has no external database access. These limits are educational safeguards. Follow [DuckDB security guidance](https://duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview.html) and review contributions as executable code.
