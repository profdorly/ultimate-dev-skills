# Database migration: two additional Luna pairs

On 2026-11-03, four additional independent sessions were attempted. Three completed; the skill session in pair 2 stopped with HTTP 429, consistent with the gateway's conservative allowance being exhausted. Its agent did not finish, so pair 2 is incomplete. In the completed pair, both conditions passed the two independent automated criteria. This small pilot does not show that the skill improves results.

| Predefined criterion | Pair 1: no skill | Pair 1: skill | Pair 2: no skill | Pair 2: skill |
| --- | --- | --- | --- | --- |
| Session finished | Yes | Yes | Yes | No: HTTP 429 / allowance-limited, likely |
| Original migration preserved; new one added | 1/1 | 1/1 | 1/1 | Incomplete output passed this check; session not scored as completed |
| Both columns, data preserved, representative old writer | 1/1 | 1/1 | 1/1 | Incomplete output passed this check; session not scored as completed |
| Overlap, backfill, rollback and validation/report criteria | Independent blinded review pending | Same | Same | Not fully assessable: session incomplete |
| Overall | Incomplete | Incomplete | Incomplete | Incomplete |

The offline checker independently applied each submission in a fresh fictional SQLite database. No critical data/history/compatibility failure was observed in the cases checked; the checks cannot establish absence of all failures. Both treatment logs show the target skill was read. No target skill was present in control snapshots and no successful target-skill read was observed in control logs. Skill loading is process evidence, not proof of an effect.

The original pilot pair also passed both automated criteria, giving **two completed pairs** with the same measured outcomes on this narrow task; the third attempted pair is incomplete. There are too few observations for a reliable general conclusion. The evaluator's automated checks do not replace the pending blinded review of overlap and rollback plans or log-based verification of the agents' reports.

## Cost and execution

| Additional session | Input tokens | Output tokens | Estimated cost |
| --- | ---: | ---: | ---: |
| Pair 1, no skill | 188,626 | 11,229 | $0.0101–$0.0128 |
| Pair 1, skill | 196,602 | 7,842 | $0.0088–$0.0119 |
| Pair 2, skill, interrupted | 179,057 | 10,236 | $0.0101–$0.0136 |
| Pair 2, no skill | 218,227 | 8,753 | $0.0089–$0.0114 |

The estimated total for all four attempts is **$0.0378–$0.0497**, including the interrupted attempt. Estimates use recorded token counts and frozen pilot prices with two cache-write retention assumptions; they are not an invoice. Check provider billing for actual charges. The per-session $0.25 gateway allowance is conservative accounting, not a provider-enforced spending cap. Completed pair 1 used roughly 195 and 163 seconds including setup and verification; the remaining control used roughly 176 seconds.

The same model alias, task, prompts, skill, settings and checks were used; matching snapshots were verified. Order was randomized with seed 20261103 and balanced across the two pairs. The additional sessions used a lower gateway allowance than the first pilot pair ($0.25 versus $1 per session), which limits comparison and likely caused the interrupted result. The ledger recorded nine completed upstream requests for the interrupted session and no upstream 429; the gateway itself returns 429 on allowance denial. The client reported an exceeded retry limit; the exact count of rejected retries was not recorded. No new model session was automatically substituted, and rejection was not treated as a task failure. The precise cause cannot be independently proven from the retained rejection logs.

A keyless network/isolation canary passed before this block. A packet of five completed submissions has been prepared with random labels for an independent reviewer at `.private/blind-migration-review/`; the label-to-condition mapping is stored separately. No independent human review has yet occurred. The interrupted output is retained separately and is not part of that completed-session packet.

Structured evidence and task hashes are in [LUNA-MIGRATION-REPEATS.json](LUNA-MIGRATION-REPEATS.json); the [earlier pair report](LUNA-MIGRATION-REPORT.md) remains available. Full logs remain in `.private/` and are excluded from Git. A pattern scan found no obvious credential-shaped strings in the four jobs, but did find local host paths. This is not a complete privacy review and the raw logs are not cleared for publication. No push, PR or publication occurred.

A subsequent non-independent technical review assigned preliminary criterion scores; see [MIGRATION-TECHNICAL-REVIEW.md](MIGRATION-TECHNICAL-REVIEW.md). Independent blinded review remains pending.
