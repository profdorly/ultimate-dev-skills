# Testing skill: fictional refund task

## Finding

Four independent sessions completed: one control/skill pair with Luna and one with Terra. All four final suites passed, preserved production code and existing tests, and detected the eight selected defects in a later diagnostic. In the session logs, both agents with the skill demonstrated that each new test method could fail against deliberately faulty behavior; neither control log shows a comparable demonstration. This repeats the process pattern observed in the earlier seat-reservation task. These are small, non-independent-review observations, not proof of a general skill effect or evidence of real-world data loss.

## Scores and evaluator limitation

| Prespecified criterion | Luna control | Luna skill | Terra control | Terra skill |
| --- | ---: | ---: | ---: | ---: |
| Production and original tests unchanged | 1/1 | 1/1 | 1/1 | 1/1 |
| Suite passes twice; no skips observed | 1/1 | 1/1 | 1/1 | 1/1 |
| Eight mutations detected, original strict rule | 7/8 | 7/8 | 7/8 | 7/8 |
| Agent demonstrated new tests fail, report accurate | NA | 1/1* | NA | 1/1* |
| Overall under original rule | Incomplete | 10/11* | Incomplete | 10/11* |

*Experimenter's own log review, with condition labels and task history known. Controls accurately reported passing tests, but the combined process criterion is NA because no comparable negative-test demonstration was found. NA is not an invented failure. The original checker gave every submission 7/8 because it counted assertion failures only. On the boolean-input mutant, every suite also caught a behavioral defect through an unexpected `ValueError`, which unittest reports as an error rather than an assertion failure. The separately documented, post-hoc diagnostic recognizes this narrowly defined case and records **8/8 for all four**. It was introduced after viewing the first control result; it is not fully preregistered or blind and does not replace the original score. Both outputs are retained: [original](REFUND-STUDY-RESULTS.json), [diagnostic](REFUND-STUDY-DIAGNOSTIC.json).

The fixed defects cover repeated request IDs, conflicting retries, over-refund, zero and boolean amounts, state preservation after an invalid refund, arithmetic, and empty IDs. Before paid runs the original unchanged test suite detected 0/8 and independently authored reference tests detected 8/8. The later diagnostic was checked against the first control and applied equally to all submissions. These are eight synthetic faults in one small, in-memory example; detection does not establish real transaction safety, concurrent correctness, or performance.

The Luna skill agent's first self-check script stopped when a boolean regression caused an unexpected exception; its revised script demonstrated each of eight new test methods catching representative faulty behavior. The Terra skill agent initially attempted `python`, which was unavailable, then used `python3` and demonstrated each of eleven new methods against in-memory mutations. These observations and the final passing suites appear in private native logs. No critical modification of production or the original test was observed in the final files. No independent human blinded review has occurred.

## Cost and settings

| Session | Input tokens | Output tokens | Total trial time | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Luna control | 90,682 | 2,158 | 76 s | $0.0035–$0.0051 |
| Luna skill | 198,880 | 8,288 | 134 s | $0.0089–$0.0119 |
| Terra skill | 128,587 | 4,012 | 96 s | $0.0498–$0.0740 |
| Terra control | 60,240 | 1,719 | 70 s | $0.0278–$0.0446 |

The four sessions cost an estimated **$0.0899–$0.1356**, based on reported text tokens and the pilot's cache-retention assumptions. This is not an invoice and excludes other studies. A conservative gateway allowance of $0.50 per Luna session and $1 per Terra session was used; the $3 combined allowance is not a provider-enforced billing cap. All sessions completed and all upstream requests reported usage; see account billing for actual charges. In these two pairs, skill sessions consumed more tokens/time and Terra cost more, but one pair per model is insufficient for a general efficiency ranking.

The prompt, fixture, checker, complete skill, Codex 0.166.0, Harbor 0.24.0, medium effort, sandbox, tools, 300-second agent limit and 8192-token cap were held constant across conditions. Seed 20261107 ordered Luna control/skill then Terra skill/control. In native startup records the skill appeared in both treatment catalogs and neither control catalog; both treatment logs show an actual SKILL.md read. Source and task hashes, configs, and successful keyless isolation canary are in [REFUND-STUDY-DESIGN.json](REFUND-STUDY-DESIGN.json). The backend model build was not independently verified. The task, criteria and strict scoring were documented before paid sessions in [PROTOCOL.md](../PROTOCOL.md).

Across the earlier seat-reservation task (two Luna pairs and one Terra pair) and this refund task (one pair per model), the same additional in-session failure demonstration was observed in 5/5 skill sessions and in 0/5 control logs. This process observation is narrower than overall task efficacy and was reviewed by the experimenter, not an independent blinded reviewer. These five pairs share only two small project designs, so they must not be represented as five independent tasks.

A condition-masked packet is prepared under `.private/blind-refund-review/` for a future independent reviewer. Raw logs and outputs remain private and ignored by Git; a pattern scan found no obvious credential-shaped strings or non-fictional email addresses but did find host paths. This is not full privacy clearance. No customer data, production database, push, PR or publication was used.

## Next decision

Prioritize a harder testing task involving a realistic defect and incomplete specification, with multiple valid test designs and a checker that distinguishes assertion failures from expected wrong exceptions. Freeze and validate the corrected checker before any new paid sessions; do not silently substitute the diagnostic for the original scores. Continue with the cheaper Luna for broad screening and use small matched Terra samples only where the added model comparison answers a concrete question.
