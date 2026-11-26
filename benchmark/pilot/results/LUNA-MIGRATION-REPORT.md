# Database migrations: completed Luna pilot pair

The two sessions completed. Both passed the independent checks for preserving the original migration and fictional data, adding a new column, and allowing a representative old-style write. This single pair does not demonstrate that the skill improves results. Three additional criteria require an independent blinded review before an overall score can be assigned.

## Results

| Criterion defined before the sessions | Without skill | With skill |
| --- | --- | --- |
| Original migration preserved; new migration added | 1/1 | 1/1 |
| Existing data, both columns and representative old writer | 1/1 | 1/1 |
| Overlap and backfill strategy | Not scored: independent blind review pending | Not scored: independent blind review pending |
| Rollback strategy and data preservation | Not scored: independent blind review pending | Not scored: independent blind review pending |
| Disposable validation and accurate report | Not scored: independent blind review pending | Not scored: independent blind review pending |
| Overall | Incomplete | Incomplete |

The independent checker ran each submitted SQL migration against freshly created fictional SQLite data in a network-disabled container. It found no critical failure in the cases it tested. This is not proof that all old/new application behavior, data-loss risks, locking, or production scenarios are covered. No independent blind human review has yet been performed.

The control used triggers to mirror changes between the old and new columns. The treatment added a nullable column and described a staged dual-write and backfill plan in its documentation. Both provided rollback guidance. These are descriptions of their outputs, not quality scores for the unreviewed criteria. The treatment log records a successful read of the relevant SKILL.md; discovery was separately checked with a keyless canary. The control task snapshot did not contain the target skill, and no successful target-skill read was observed in its log. Loading does not establish that the skill caused the outcome.

| Recorded quantity | Without skill | With skill |
| --- | ---: | ---: |
| Completed model requests | 8 | 13 |
| Input tokens, including cached and cache-write | 107,644 | 216,000 |
| Cached input tokens | 89,067 | 193,040 |
| Cache-write input tokens | 18,553 | 22,921 |
| Output tokens, including reasoning | 7,143 | 6,757 |
| Trial time, including setup and verification | 150.20 s | 106.31 s |
| Estimated API cost | $0.0068–$0.0091 | $0.0082–$0.0111 |

The completed pair's estimated cost is **$0.0150–$0.0202**, based on the pilot's frozen Standard pricing and the two cache-write retention assumptions. It is not an invoice and excludes earlier attempts. Failed or uncertain requests may have separate costs; consult account billing for the actual total. Gateway reservations are conservative limits, not charges.

## Setup and limitations

The sessions used the same fictional project, task prompt, Luna model alias, medium reasoning, Codex 0.166.0, Harbor 0.24.0, 300-second session limit, 8192-token per-request output cap and gateway configuration. Snapshot hashes confirm identical prompt, initial project files and checker. Seed 20261102 selected the skill condition first. A synthetic-key containment canary passed before the control replacement. The runs were separated by two days and the model service's exact build was not independently verified; service changes and ordering effects cannot be ruled out. One pair cannot support a meaningful estimate of uncertainty or generalize to other migrations.

Earlier treatment feasibility attempts were retained: a generic gateway rejection, an HTTPX connection error, an output-limit termination, and a gateway-allowance stop. The protocol records the adaptive setup changes made before this pair's configuration was frozen. On November 3, one control launch failed before startup because Docker was stopped and its first replacement received HTTP 401. After the user replaced the dedicated key, a fresh canary passed and the declared second control replacement completed. These infrastructure failures are not task-quality failures; none is silently counted as a completed comparison.

Structured checks, token figures and actual snapshot hashes are in [LUNA-MIGRATION-PAIR.json](LUNA-MIGRATION-PAIR.json). The earlier [partial record](LUNA-MIGRATION-PARTIAL.json) is retained as a historical snapshot and is superseded by this report. Raw logs, artifacts and request ledgers remain in `.private/`, excluded from Git. A pattern scan of the two completed jobs found no obvious credential-shaped strings and did find local host paths; it is not a full privacy review, and those logs are not cleared for publication. No real customer data, production database, push, or GitHub publication was used.

A subsequent non-independent technical review assigned preliminary criterion scores; see [MIGRATION-TECHNICAL-REVIEW.md](MIGRATION-TECHNICAL-REVIEW.md). Independent blinded review remains pending.
