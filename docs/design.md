# A case is a contract

All incidents are fictional. Only local, independently constructed fixtures are used. The canonical source is incidents/DE-*/incident.yaml plus six SQL files. Check the JSON Schema and catalogue in incident_lab. Numbers in categories are one-based, stable taxonomy IDs. Technologies identify actual runtimes or explicitly labelled companion labs. Effort and severity are teaching estimates.

`data/setup.sql` builds raw input and an independent expected relation. A protected history slice sits alongside the affected slice. A reproduction creates the observed publication. The diagnostic query must identify evidence without modifying state. A fix builds a candidate from inputs, never from the expected relation. A replay replaces the affected slice in one transaction. Validate both directions with EXCEPT ALL, which detects changed multiplicities, plus case-specific checks. A failed validation aborts the repair. No writes to upstream systems.

The CLI stores one database per incident under .work and exports a Parquet snapshot for independent inspection. Close other writers first. The database is authoritative. Parquet is a regenerable derivative. The website is a static projection and needs no credentials. Real infrastructure runs only in opt-in lab environments.

Severity describes the fictional impact. P1 Critical stops a critical operation or risks widespread incorrect publication. P2 High materially affects one business process. P3 Medium has a bounded workaround. P4 Low is informational. Beginner cases need basic filtering, Intermediate cases need joins or time reasoning, Advanced cases need state or distribution reasoning, and Expert is reserved for multi-system failures.
