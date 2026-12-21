"""Native companion to DE-007. Compare per-task work and verify by origin."""

from collections import Counter
from time import perf_counter
import os
import sys

import jdk4py
from pyspark.sql import SparkSession


def profile(rows):
    start = perf_counter()
    counts = Counter()
    for _, origin in rows:
        counts[origin] += 1
    yield (sum(counts.values()), round((perf_counter() - start) * 1000, 2), dict(counts))


if __name__ == "__main__":
    # Keep the lab on Java 17 even when a host or CI runner exports a newer JVM.
    os.environ["JAVA_HOME"] = str(jdk4py.JAVA_HOME)
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    os.environ["PYSPARK_PYTHON"] = sys.executable
    spark = (
        SparkSession.builder.master("local[2]")
        .appName("DE-007")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    try:
        java_version = spark.sparkContext._jvm.java.lang.System.getProperty(
            "java.specification.version"
        )
        print("Spark JVM", java_version)
        assert java_version == "17", java_version
        spark.sparkContext.setLogLevel("ERROR")
        data = (
            spark.sparkContext.parallelize(range(10000), 8)
            .map(lambda i: (i, 0 if i < 9000 else 1 + i % 7))
            .cache()
        )
        expected = Counter(data.values().collect())
        for salted in (False, True):
            grouped = data.map(lambda row: (row[0] % 8 if salted else row[1], row[1])).partitionBy(
                8
            )
            tasks = grouped.mapPartitions(profile).collect()
            print(
                "salted" if salted else "origin",
                "(records, processing ms)",
                [(n, t) for n, t, _ in tasks],
            )
            assert sum((Counter(x) for _, _, x in tasks), Counter()) == expected
            assert max(x[0] for x in tasks) == (1250 if salted else 9000)
    finally:
        spark.stop()
