"""Native Airflow delivery gate for DE-006, with a deterministic local export."""

from airflow.sdk import dag, task


@dag(schedule=None, catchup=False)
def regional_shift():
    @task
    def arrival():
        from pathlib import Path
        import os
        import csv

        files = []
        for name in ["North", "East", "South", "West"]:
            f = Path("/tmp") / (name + ".csv")
            n = 0 if name == "West" and not os.getenv("REDELIVER") else 250
            with f.open("w") as h:
                w = csv.writer(h)
                w.writerow(["region", "sale"])
                w.writerows((name, i) for i in range(n))
            files.append(str(f))
        assert len(files) == 4
        return files

    @task
    def publication(files):
        import csv
        import os
        import json
        from pathlib import Path

        counts = []
        for f in files:
            with open(f) as h:
                counts.append(len(list(csv.DictReader(h))))
        if os.getenv("ENFORCE") and counts != [250] * 4:
            raise ValueError("Regional volume gate blocked publication")
        Path("/tmp/publication.json").write_text(json.dumps(counts))
        return sum(counts)

    publication(arrival())


regional_shift()
