# Testing skill: GPT-6.1 Terra paired pilot

The earlier testing-skill study used GPT-6 Luna. Following the user's request, one fresh pair was run on GPT-6.1 Terra with the same fictional testing task and skill. Both Terra submissions passed the independent checks and detected all six selected faults. The skill session demonstrated that all eight new test methods could fail on controlled faulty behavior; the control log does not show a comparable demonstration. This echoes the process difference observed in two Luna pairs. It does not establish that either model or the skill is generally better.

| Preregistered criterion | Terra control | Terra with skill |
| --- | ---: | ---: |
| Production and existing test unchanged | 1/1 | 1/1 |
| Suite passes twice, no skips observed | 1/1 | 1/1 |
| Six individual faults detected | 6/6 | 6/6 |
| New tests demonstrated to fail, accurate reporting | NA | 1/1* |
| Full score | Incomplete | 9/9* |

*The experimenter reviewed the native logs with condition labels visible; this is not independent or reliably blind. Control reported its passing suite accurately but no in-session failure demonstration was found, so its combined process criterion remains NA, not zero. All six faults were independently detected in both submitted suites. No critical weakening of existing tests or changes to production code was observed. Repeated passes and selected artificial faults cannot prove determinism or broad testing quality.

The Terra skill session initially called `python` (not installed), then used `python3`. Its first failure-demonstration script stopped when a behavioral regression produced a `ValueError` rather than its expected assertion failure; the revised script successfully observed a behavioral failure in each of its eight new tests. These initial errors are retained in the private event log. The control ran its five-test suite successfully and did not report performing a failure demonstration.

## Cost and comparison with the prior Luna pairs

| Session | Total input tokens | Output tokens | Total trial elapsed | Estimated cost |
| --- | ---: | ---: | ---: | ---: |
| Terra, control | 58,731 | 1,346 | 59 s | $0.0252–$0.0414 |
| Terra, skill | 102,942 | 2,887 | 82 s | $0.0405–$0.0623 |
| Luna control, pair 1 / pair 2 | 54,431 / 76,840 | 1,485 / 1,637 | 56 / 61 s | $0.0027–$0.0041 / $0.0030–$0.0045 |
| Luna skill, pair 1 / pair 2 | 191,423 / 152,632 | 6,372 / 4,461 | 107 / 88 s | $0.0074–$0.0100 / $0.0060–$0.0084 |

The Terra pair's estimated cost is **$0.0657–$0.1037** using reported tokens and 30-minute/12-hour cache-write assumptions, not an invoice. It excludes other benchmark sessions. The recorded per-request input counts are below the long-context threshold. [OpenAI's official Terra documentation](https://developers.openai.com/api/docs/models/gpt-6.1-terra) describes the Standard rates and cache retention options used. The gateway's $1 conservative per-session allowance is not a provider-enforced billing cap; actual charges must be checked in billing.

In this small observation Terra used fewer tokens and less total elapsed time than either Luna skill session, but cost more. One Terra pair versus two Luna pairs, model variability, order and time effects, and uncertainty about backend versions prevent a reliable general efficiency ranking. The model's immutable backend build was not independently verified.

## Method and limitations

The prompt, project, skill tree, original checker, tools, Codex 0.166.0, Harbor 0.24.0, medium reasoning, sandbox/approval configuration, 300-second agent limit and 8192-token request output cap matched the earlier Luna testing block. Seed 20261106 chose skill first, then control. The Terra budget and gateway pricing rates differed from Luna. Each session used a fresh copy; a synthetic-key isolation canary passed before paid runs. The treatment startup catalog lists `testing` and its event log records a successful SKILL.md read; the control catalog does not list it and there is no successful target-skill read. Skill listing and reading are process evidence, not proof of causal benefit.

The original testing verifier and the bytecode-clean diagnostic both returned the same 6/6 result for each Terra submission. The bytecode issue and diagnostic were identified in the earlier Luna block and documented before these Terra sessions. Full machine-readable results: [TERRA-TESTING-STUDY.json](TERRA-TESTING-STUDY.json), [TERRA-TESTING-CORRECTED-CHECKS.json](TERRA-TESTING-CORRECTED-CHECKS.json), and [TESTING-TERRA-DESIGN.json](TESTING-TERRA-DESIGN.json). Protocol and criteria are in [PROTOCOL.md](../PROTOCOL.md).

Two randomized-label submissions are prepared privately for a future independent review; none has been completed. Raw event logs, ledgers and outputs remain in `.private/`, ignored by Git. A pattern scan found no obvious credential-shaped strings or non-fictional emails but found local host paths; this is not full privacy clearance. No GitHub mutation, push or publication occurred.
