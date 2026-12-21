# Standalone data contract

[Metadata schema](../incident_lab/schema.json) · [Taxonomy](../incident_lab/catalog.yml) · [Generated export](../website/catalog.json)

Read the UTF-8 JSON export offline. Version 1 exposes `cases` keyed by permanent DE-NNN IDs and `index` for labels. Category IDs start at one. Preserve ID positions across releases. Title and folder names may change. Treat unknown fields as optional and reject unsupported major versions. Draft identifiers are never exported.

Each case carries the validated YAML fields, folder, SQL and two evidence records. `sql` maps data, broken, diagnose, solution, recovery and verify to SQL strings. `before` and `after` contain expected and actual counts, differences, ordered columns and arrays of diagnostic values. Differences count both directions of a multiset comparison. One changed row can contribute two differences. Dates and wall-clock timestamps are ISO strings. Missing values are null. Diagnostics may retain historical evidence after a successful recovery. Check differences and validation separately.

`init` creates publication state. `diff` and `guard` are reader checks. The DE-006 companion includes files in bytes, source counts, header and historyRows. Treat query text as data unless you have reviewed it. Use the [runner](../incident_lab/core/runner.py) only in a trusted checkout.

```python
import json
from pathlib import Path

library = json.loads(Path("website/catalog.json").read_text())
assert library["version"] == 1
case = library["cases"]["DE-006"]
print(case["before"]["actual"], case["after"]["actual"])
```

Future diagnostic tools could consume evidence by ID. A recovery tool could use replay checks as test contracts. Observability, teaching and benchmark clients can index categories, severity, fixture size and reference URLs without importing the runner. No external tool or future project is required.
