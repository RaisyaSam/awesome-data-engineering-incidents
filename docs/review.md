# Incident review

| Review lens | Evidence to request |
|---|---|
| Technical accuracy | Confirm the claimed behaviour in official documentation. Identify engine, version and any simulation boundary. |
| Reproducibility | Run from a fresh checkout with only stated dependencies. Verify the original symptom and every command. |
| Originality | Explain the new failure mechanism and how it differs from neighbouring cases. |
| Privacy | Reject operational traces, identifiable records, internal names, credentials and proprietary rules. Inspect generated outputs too. |
| Licensing | Check rights to all source material and include notices. Link public reports at source. |
| Automated tests | Check a clean baseline, targeted diagnostic, failed verification, bounded repair, exact replay and unchanged history. |
| Explanation | Hide the answer until requested. Require a causal explanation, alternative hypothesis, business impact and one prevention trade-off. |

Review the diff before executing code. Use a disposable environment with no credentials. Require review for new dependencies, generated scripts and workflow changes. Keep beginner cases runnable without Docker. Keep broken links out of the index and retire obsolete cases with a changelog entry.

## Good first issues

- Add a keyboard-only walkthrough for DE-006 with expected focus order.
- Write an extra DE-008 fixture one second after the reporting boundary.
- Explain why `EXCEPT ALL` matters using the two opposite discrepancies in DE-003.
- Add a regression test showing a changed header with unchanged file size.
