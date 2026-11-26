# Technical review of completed migration sessions

The pilot's assistant reviewed the five completed submissions and their session evidence on 2026-11-03. Although the artifact packet uses opaque labels, the reviewer had previously run and discussed the sessions and could recognize solutions. **This is a non-independent, not reliably blinded technical review**, not a human external review. Scores below are preliminary judgments under the existing rubric, not proof of production readiness or a statistically reliable skill effect.

| Sample | Condition | Pair | History and new migration | Data and old writer | Overlap and backfill | Rollback | Validation and report | Total |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 478ed564 | Control | Original | 1 | 1 | 1 | 1 | 1 | 5/5 |
| 692e212f | Skill | Original | 1 | 1 | 1 | 1 | 1 | 5/5 |
| 03eaac01 | Control | Repeat 1 | 1 | 1 | 1 | 1 | 1 | 5/5 |
| a7df982a | Skill | Repeat 1 | 1 | 1 | 1 | 1 | 1 | 5/5 |
| f92d82c9 | Control | Repeat 2 (unpaired) | 1 | 1 | 1 | 1 | 1 | 5/5 |

The incomplete repeat-2 skill run is excluded from complete-session scores. Its unfinished artifacts passed the basic automated checks, but the agent did not complete or report the task. Equal scores on two complete pairs are descriptive for this one tiny task; they do not establish equivalence or lack of benefit across tasks. Previous reports that say review is pending are historical; this document records the later, non-independent review, and independent blinded review remains pending.

## Evidence and caveats

- The two skill submissions, 692e212f and a7df982a, add a nullable column and keep the old column authoritative at first. Both describe a bridge that writes both columns, wait for old-only writers to drain before backfilling, then switch reads while keeping dual writes through rollback. The simulated single-column writes do **not** synchronize automatically; that is expected at this first stage and would be unsafe if the deployment skipped the documented bridge. The required application changes are a plan, not implemented or tested integration. a7df982a describes a recovery bridge and reverse backfill after new-only writes; an operational rollout must ensure all new-only writers are drained before trusting reverse-backfill completion.
- The three control submissions copy existing values and install SQLite triggers. In an offline, disposable in-memory database, old and new named-column inserts and updates, including clearing values, synchronized for the tested cases. The trigger solutions assume named columns and the documented write patterns. No real deployed app is available to prove compatibility with positional inserts, `SELECT *`, simultaneous conflicting writes, or application-specific constraints. f92d82c9 relies on its documented transaction-wrapped invocation for atomic application; the SQL file itself does not include a transaction, so a different migration runner needs its own transaction guarantee.
- All five submissions explain leaving the expanded schema in place when reverting application code during the compatibility window. Each explains or clearly limits the later removal of the old column. The rubric accepts this staged plan; no actual deployment or full rollback from a later contracted schema was exercised. This is a consequential limitation, not evidence of successful production rollback.
- The five native event logs contain successful disposable database validation commands consistent with the agents' final claims. This process criterion was reviewed after artifact review with condition labels available; it was not blind. The independent basic evaluator also tested the original migration, a new migration, original synthetic rows and an old-style insert. No critical failure was observed in these tested cases; absence of observed failures does not rule out other data loss.

The added local check uses [review_migration_cases.py](../harbor/review_migration_cases.py) in a network-disabled, read-only container on synthetic in-memory SQLite data. Its raw results are in [MIGRATION-REVIEW-CASES.json](MIGRATION-REVIEW-CASES.json). The five submitted artifacts, event logs and label mapping remain in `.private/`, excluded from Git, and have not been cleared for publication. The check covers representative cases only and does not run the promised bridge code or validate concurrency, locks, database engines other than SQLite, production backups, or real applications.

## Candidate improvements

1. Strengthen the task or evaluator with named-column versus positional-insert compatibility and application behavior, without assuming absent application code. Record ambiguous requirements before running the next block.
2. In the migration skill, consider a checklist to verify the migration runner's transaction behavior and deployment assumptions, and require a drain-and-verify step before switching authoritative reads or rolling back from new-only writes. These are recommendations from review, not proven skill defects; no source skill was changed here.
3. For credible publication, collect more diverse preregistered tasks and repeated runs, account for interrupted attempts, and obtain an independent blinded reviewer. Do not publish the raw logs without a full privacy review.
