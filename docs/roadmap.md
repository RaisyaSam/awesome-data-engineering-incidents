# Learning roadmap

[The first twelve investigations](../README.md#incident-directory) are runnable. These 40 further investigation questions are proposals, bringing the design to 52. Numbers below identify ideas only. Assign a permanent case ID during review. Begin with a minimal local model. Label engine-specific experiments separately and verify them against primary documentation.

## Sources and ingestion

13. A partner API silently caps exports at 10,000 records. Reconcile against independently requested daily counts.
14. An inclusive cursor repeats the boundary event. Test retries when a whole page has the same timestamp.
15. A CSV with a quoted newline shifts row counts. Compare parsed records against physical lines.
16. A restarted upload leaves a truncated Parquet footer. Quarantine the file without discarding intact siblings.
17. A delayed AWS S3 partition misses the inventory cut. Reconcile the delivery manifest before advancing the date.
18. A compressed feed contains two members. Identify the reader that stops after the first.
19. A rate-limited client retries in lockstep. Bound concurrency and check total request volume.
20. A locale switch turns decimal commas into thousands. Reconcile prices in integer minor units.

## Models and reporting

21. Two overlapping dimension versions count one hotel stay twice. Test interval boundaries.
22. The current membership tier rewrites historical cohorts. Compare event-time and current joins.
23. A dbt incremental model never processes deletes. Audit source keys against the target.
24. A null in a suppression list hides all new accounts. Contrast anti-join results on unknown keys.
25. A distinct daily visitor count becomes a monthly sum. Recompute at the correct grain.
26. A unit conversion runs twice during migration. Enforce dimensional consistency before aggregation.
27. A daylight-saving fold creates two identical local departures. Retain source offsets and order by instant.
28. A fiscal week crosses a calendar year. Reconcile seven daily slices to the business calendar.

## Distributed systems and streaming

29. A Kafka consumer commits before the sink writes. Inject a crash at the boundary and reconcile offsets.
30. One idle Flink source stalls window closure. Compare watermark progress with input activity.
31. Streaming deduplication state expires before a late replay. Measure residual duplicates.
32. One large Spark broadcast exhausts executor memory. Compare plan estimates with observed input sizes.
33. A Kubernetes eviction leaves partial output. Test atomic promotion of a complete generation.
34. A poison event stops one partition while totals keep growing. Alert on partition freshness.
35. An Airflow retry sends two notifications. Deduplicate effects by logical run and recipient group.
36. A late correction arrives after a window closes. Compare retractions with compensating records.

## Storage, migration and cost

37. A Snowflake scan budget is exceeded after a filter rewrite. Compare scan plans with a bounded fixture.
38. One-row Parquet files overwhelm planning. Quantify file count and bytes before compaction.
39. Apache Iceberg snapshot expiry undercuts recovery. Check restore requirements against retention.
40. A Delta Lake merge receives competing versions. Establish a deterministic winner before writing.
41. PostgreSQL sequence state lags an imported key range. Verify the next generated key in a rollback-only rehearsal.
42. MySQL collation changes key equality. Find newly colliding SKU pairs before migrating.
43. Dual writes diverge during a warehouse cutover. Compare ordered change histories across the boundary.
44. A rolling type migration overflows a narrow consumer. Stage an expansion and test extreme values.

## Governance, observability and recovery

45. An apparently fresh table only received retry metadata. Track event freshness separately.
46. A retention job removes data under a synthetic hold. Verify exclusions on a dry-run manifest.
47. A new nested attribute escapes a masking projection. Fail publication on unclassified fields.
48. An incident alert uses yesterday’s denominator for today’s partial window. Compare equivalent hours.
49. A backfill races the daily writer. Fence overlapping partitions by generation.
50. A restore brings back expired consent flags. Apply a simulated revocation journal before release.
51. A replica snapshot misses the last completed batch. Bound recoverable data loss with immutable audit markers.
52. An Expert exercise combines schema cutover, delayed CDC and a replay. Prove the final version per key under multiple delivery orders.
