# Contribute an investigation

Start with the symptom. Tell us what an operator would see and which observation would change their mind. An incident idea can be submitted through the incident issue form without installing anything.

## Make a draft

Run [setup](README.md#quick-start), activate the environment, then run

```sh
incident-lab new --title "Missing S3 Partition"
```

Each invocation creates a unique `drafts/DRAFT-…` directory with a miniature worked example. Replace the metadata, six SQL files, Python assertion and notes. The draft ID keeps simultaneous contributions independent. Share the draft for review. It is intentionally absent from the stable index.

1. Use original, invented fixtures. No employer references, internal names, screenshots, production logs, private rules, customer records, secrets or repurposed source code. Public postmortems may inform a question if linked at source. Current cases must remain explicitly fictional.
2. Give the fixture an independent expected relation. Make one business invariant false. Ensure a specific diagnostic identifies the discrepancy. Never use expected rows as repair inputs. Rebuild only the affected slice. Include repeat and unaffected-history checks.
3. Agree on an unused DE-NNN with the maintainer. Move the draft to `incidents/DE-NNN-short-slug`, replace the temporary ID throughout and set valid related IDs. Add native companions only where engine behaviour matters. Use the [schema](incident_lab/schema.json) and [catalogue](incident_lab/catalog.yml).
4. Run `make docs` then `make check` after promotion. For site changes, run `make build browser` with Chrome installed. Run any relevant optional [environment](docs/runtimes.md). Include the regenerated guides, index and web catalogue. Edit `templates/overview.md.in` for the README introduction. Avoid manual changes to generated output.
5. In review, include the commands tried and both outcomes. Distinguish skipped checks from passing checks. Read the [review guide](docs/review.md) and [conduct policy](CODE_OF_CONDUCT.md). By submitting, you agree to licence original contributions under the [MIT licence](LICENSE).

No contribution needs a cloud account. Never run unreviewed submissions against operational infrastructure.
