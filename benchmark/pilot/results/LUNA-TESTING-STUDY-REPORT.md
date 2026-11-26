# Testing skill: mutation-sensitivity pilot

## Finding

Two fresh paired sessions with and without the testing skill completed on one fictional Python project. All four submitted suites passed and detected all six preregistered faulty implementations. **The quality checks did not show a difference between conditions on this task.**

A process difference was observed in the native session logs: both agents with the skill deliberately demonstrated that each of their new test methods failed against faulty behavior, whereas neither control log shows a comparable demonstration. This is evidence of an additional testing practice in these two pairs, not proof that the skill generally improves test quality or that the control tests could not fail. The experimenter reviewed logs with condition labels known; independent blinded review remains pending. The sample and task are too small for a reliable population estimate.

## Predefined outcomes

| Criterion | Pair 1 control | Pair 1 skill | Pair 2 skill | Pair 2 control |
| --- | ---: | ---: | ---: | ---: |
| Production and pre-existing test unchanged | 1/1 | 1/1 | 1/1 | 1/1 |
| Suite passed twice; no skips observed | 1/1 | 1/1 | 1/1 | 1/1 |
| Six individual faulty implementations detected | 6/6 | 6/6 | 6/6 | 6/6 |
| New tests shown to fail, and reporting accurate | NA | 1/1* | 1/1* | NA |
| Full protocol score | Incomplete | 9/9* | 9/9* | Incomplete |

*The experimenter's non-independent log review found each new test method exercised against faulty behavior and a matching final report. Control sessions reported passing test counts correctly, but no comparable negative-test demonstration was found; in line with the preregistered protocol the combined process criterion is NA, not a fabricated zero. Automated detection afterward shows the control submissions can detect the six selected faults. Repeated success does not prove full determinism, and an observed absence of skips is not an exhaustive audit. No weakened original test or production-code modification was observed in final submissions.

For the first skill session, the agent's initial shell command using process substitution failed because `/bin/sh` did not accept it; subsequent test execution succeeded. It also revised its own fault-probe script twice before reporting success. These are process observations, not hidden task failures. The second skill session used a deliberately faulty implementation in a temporary copy and showed each of its six new methods failing before re-running the real code successfully.

## Checker correction and limitations

Before any paid sessions, the independent checker was sanity-tested against unchanged baseline tests (0/6 faults detected) and independently written suitable tests (6/6). Two initially ineffective mutation definitions were corrected and the sanity test repeated before the study started.

During the block, after observing the first control's result, the experimenter noticed that copied Python bytecode could theoretically interfere with mutations. The original verifier, agent artifacts, and results were preserved. A separately documented, post-hoc diagnostic removed copied bytecode before executing the same checks in another offline container. **All four corrected results matched their original results exactly**; the corrected check was also sanity-tested with pre-existing bytecode. Because this potential issue and correction were identified mid-block, the corrected analysis is not fully preregistered or blind. The [original results](LUNA-TESTING-STUDY.json) and [corrected check results](LUNA-TESTING-CORRECTED-CHECKS.json) are both retained.

The six selected defects concern negative requested seats, negative available seats, equality at capacity, over-capacity requests, arithmetic deduction, and boolean input. They are deliberately limited artificial faults. Passing them does not establish general test effectiveness, real-system behavior, or results for another framework. Agent tests and mutation checks ran in disposable network-isolated containers using fictional code and no external services.

## Cost, settings and evidence

| Session | Input tokens | Output tokens | Trial elapsed | Estimated API cost |
| --- | ---: | ---: | ---: | ---: |
| Pair 1 control | 54,431 | 1,485 | 56 s | $0.0027–$0.0041 |
| Pair 1 skill | 191,423 | 6,372 | 107 s | $0.0074–$0.0100 |
| Pair 2 skill | 152,632 | 4,461 | 88 s | $0.0060–$0.0084 |
| Pair 2 control | 76,840 | 1,637 | 61 s | $0.0030–$0.0045 |

The four attempts are estimated at **$0.0191–$0.0270**, excluding earlier unrelated benchmark runs. These are token-based estimates under frozen cache/pricing assumptions, not an invoice; actual charges require provider billing. The skill sessions used more tokens and time in these two pairs, but this small sample cannot establish a general cost or speed effect. The $0.50 per-session gateway allowance was conservative accounting, not a provider-enforced billing cap. All four sessions completed; no substitutions or unexplained token usage were recorded.

The prompt, project and complete target skill were frozen before sessions. The agents used Luna, medium reasoning, Codex 0.166.0, Harbor 0.24.0, 300 seconds per agent and the same sandbox, tools and approval settings. Seed 20261105 selected control/skill then skill/control. The two treatment startup catalogs included `testing` and both logs show successful SKILL.md reads; neither control startup catalog listed the target skill or showed a successful read. Exact underlying model build was not independently verified. Design and task hashes are in [TESTING-STUDY-DESIGN.json](TESTING-STUDY-DESIGN.json); the protocol and rubric were recorded before paid execution in [PROTOCOL.md](../PROTOCOL.md).

Four masked submissions are prepared under `.private/blind-testing-review/` for a future independent reviewer, with a separate private mapping. No independent blinded review has been done. Raw logs and artifacts remain under `.private/`, ignored by Git. A pattern scan found no obvious credential-shaped strings or non-fictional email addresses but did find host paths; it is not a full privacy review or publication clearance. No GitHub push, PR or publication was performed.
