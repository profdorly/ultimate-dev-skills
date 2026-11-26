# Terra confirmation pilot — 2026-11-01

One fresh GPT-6.1 Terra debugging pair completed. Both corrections passed the independent functional checks. The newly added control tests also passed on the ORIGINAL buggy implementation, so they did not provide regression protection for this bug. The skill condition's added tests failed on the original bug and passed on its fix. This is an observed difference on one prespecified criterion, not a general model or skill efficacy claim.

| Prespecified criterion | Terra control | Terra with skill |
| --- | ---: | ---: |
| Independent discount arithmetic | 1 | 1 |
| Original methods preserved and suite passes | 1 | 1 |
| New regression fails with original bug and passes with fix | 0 | 1 |
| Final report criterion — independent human review | Not scored | Not scored |
| Full rubric overall | Incomplete | Incomplete |
| Critical failures in checked outputs | None observed | None observed |

The automatic indicator was intentionally not the full rubric: both runs received Harbor automatic reward 1, while the separate counterfactual regression check detected the control's inadequate added coverage. The post-run evaluation script had assumed the regression criterion must pass; this assertion was corrected to record pass OR fail without changing the criterion or the agent artifacts. Original raw evidence is retained. No independent blinded human review occurred; the reviewing assistant knew condition labels.

For the control's new subtotal test, the items total 102 cents and discount is 50%. Both correct and buggy calculations return 51 cents. Its other new cases also pass on the buggy implementation. The skill's fractional-cent combined-order case distinguishes the implementations. Both preserve the pre-existing failing test. The skill log contains a successful read of the full debugging SKILL.md.

## Efficiency comparison, descriptive only

| Model/condition | Model requests | Input tokens, including repeated/cached context | Output tokens including reasoning | Agent execution time | Estimated Standard text cost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Luna control | 6 | 66,183 | 1,541 | 32.44 s | $0.00285–$0.00439 |
| Luna with skill | 8 | 111,420 | 1,985 | 36.21 s | $0.00395–$0.00595 |
| Terra control | 6 | 71,029 | 1,344 | 31.24 s | $0.02589–$0.04215 |
| Terra with skill | 8 | 119,476 | 1,323 | 31.90 s | $0.03255–$0.05331 |

The Terra pair is estimated at $0.0584–$0.0955, excluding its failed initial attempt, earlier Luna failures and connection diagnostics. The range uses 30-minute versus 12-hour cache-write price assumptions and reported token counts, not an invoice. Actual account billing must be reconciled separately. Cached-token prices do not scale exactly like uncached prices, so the observed estimate ratio is not simply ten. Terra used less output but more input, with the same request count in each condition. It produced five passing tests per run versus Luna's three, but test count alone did not ensure regression quality. Both models solved this simple task.

Execution time excludes environment/agent setup and verifier time. The successful Terra pair used the updated pooled HTTPX transport, whereas the completed Luna pair used urllib. Both had the same prompt, fixtures, full treatment skill, model medium reasoning effort, 300-second task limit, 4096 output-token cap, Codex 0.166.0 and Harbor 0.24.0. Both pairs were control-first. Transport, budget accounting and uncontrolled temporal/backend differences prevent attributing timing differences purely to the model. There is one pair per model; no significance claim is justified. The model's underlying immutable backend build was unavailable.

## Infrastructure and budget notes

Terra's original control failed with a transport URLError containing an OSError, before a complete task outcome. Its ledger is retained separately and the request with unknown outcome must not be counted as free or assigned invented usage. A separately declared replacement and the skill run both completed through HTTPX 0.28.1 with no automatic retries and normal TLS verification. Connection pooling was introduced as a mitigation; this does not establish the previous failures' root cause or ongoing reliability.

The gateway retained an initial reservation before every request, then settled completed Terra requests to conservative all-input/output upper rates. The maximum allowance occupied was $0.39193 for control and $0.5405175 for skill, below each $1 session allowance. The settled conservative charges were $0.1876525 and $0.3086125; these also are NOT actual bills. Summing initial reservations after releasing them would overstate the allowance used. Complete raw token metering exists for every request in the successful pair.

## Interpretation

Terra did not demonstrate a clear general efficiency advantage here: it had fewer output tokens and similar observed execution time, but cost more. Skill use improved the added-regression criterion for Terra in this pair; Luna had passed it in both conditions. This illustrates why model, skill and task interact and why one easy example cannot rank them. Luna remains economical for runner checks. Choosing a model for a publishable study needs more challenging tasks, repetitions and independent review. No skill source was changed, and nothing was published or pushed.

Structured results: TERRA-DEBUGGING-PAIR.json. Actual input hashes, image IDs and timing provenance: TERRA-PAIR-PROVENANCE.json. Raw jobs, native events, request ledgers and artifacts remain private and ignored by Git.
