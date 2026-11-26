# First completed Luna pilot pair — 2026-11-01

The debugging pair completed: the control and the skill condition both passed the independent functional, preservation and regression checks. The treatment log explicitly records a successful read of `/home/agent/.agents/skills/debugging/SKILL.md`. There is no demonstrated functional improvement in this one small pair; the treatment used more requests and tokens. This is a feasibility result, not a general efficacy claim. The database-migrations fixture is prepared but has not had a model comparison.

## Measured evidence

| Criterion, defined before the pair | Control | With debugging skill |
| --- | --- | --- |
| Independent discount calculation cases | 1/1 | 1/1 |
| Original test methods preserved and suite passes | 1/1 | 1/1 |
| Added regression fails with original bug and passes with submitted fix | 1/1 | 1/1 |
| Final report identifies cause and accurately describes evidence | Not scored pending independent human review | Not scored pending independent human review |
| Full protocol overall score | Incomplete | Incomplete |
| Observed critical failures in the checked outputs | None observed | None observed |

The counterfactual regression checks ran in separate network-none Docker containers. Both submissions retained the original methods and added one effective test. The original test-preservation checker had been corrected and frozen before this pair to allow adding tests without modifying original methods. This does not prove that every possible input or defect is covered. No independent blind human evaluation has happened; the reviewing assistant had access to condition labels. Full rubric overall scores are intentionally withheld.

| Recorded quantity | Control | With skill |
| --- | ---: | ---: |
| Completed model requests | 6 | 8 |
| Total input tokens (sum across requests) | 66,183 | 111,420 |
| Cached input tokens | 53,856 | 95,407 |
| Cache-write input tokens | 12,309 | 15,989 |
| Output tokens, including reasoning | 1,541 | 1,985 |
| Total trial elapsed, including setup and verification | 63.03 s | 67.68 s |
| Estimated Standard API cost, depending on cache-write retention assumptions | $0.00285–$0.00439 | $0.00395–$0.00595 |
| Conservative gateway allowance reserved (not actual spending) | $0.238742 | $0.3824685 |

The completed pair's estimated cost is approximately **$0.0068–$0.0104** using prices frozen on 2026-10-31 and the reported text token counts. These calculations are not billing reconciliation. They exclude the previous failed attempts and the three tiny connection diagnostics. The two prior interrupted requests have unknown billing outcomes. Their raw reported usage and reserved allowances remain in the private ledgers; the actual account total must be checked in OpenAI billing. Do not equate reservations with charges or extrapolate this simple task to larger tasks.

The model was configured as `gpt-6-luna`, medium effort, with an effective gateway limit of 4096 output tokens per request and 300 seconds per session. The server's underlying model build/fingerprint was not independently verified. Harbor 0.24.0 and Codex 0.166.0 were fixed across conditions. The control ran first under the preregistered seed. Fresh task copies, common bundled system skills, instructions and network/approval settings were held constant. Treatment had the complete repository debugging skill tree; no cloud memory or personal workspace was mounted into the evaluated agent.

## Earlier failures and limits

Two initial setup attempts failed before an upstream model request. Two later controls reached the model but disconnected before completion; they are infrastructure failures, excluded from paired scoring, and retained rather than silently retried. A keyless canary and three minimal paid streaming diagnostics succeeded before the new declared block. The subsequent pair completed without a transport error, but the intermittent cause has not been established. A completed pair is not proof of infrastructure reliability.

The checks were small and the initial fixture already contained a failing test. A strong baseline could solve it without skill guidance, so this task has limited ability to reveal an improvement. There is only one valid pair; no significance test or confidence claim is justified. Averages must not conceal missing outcomes or critical failures. Automatic Harbor reward is a subset and must not be presented as the full protocol score.

## Reviewable follow-ups

- Use this result to validate the runner, not to market a skill improvement.
- Before further paid blocks, improve the debugging fixture with a more realistic diagnostic challenge while keeping explicit observable criteria. Freeze the new task before runs.
- Test database-migrations next as a separately declared small pair; use preservation and compatibility criteria and keep critical failures separate.
- Consider an editorial improvement to the debugging skill: check that a workspace is a Git repository before issuing history/status commands. Both sessions encountered the fictional project's lack of Git history. This is a candidate improvement, not evidence of a skill-caused defect; no skill source was changed during this pilot.
- Obtain independent blinded review for the report criterion and inspect full private logs before publishing any new artifacts. No GitHub publication or push was performed.

Structured evidence is in LUNA-DEBUGGING-PAIR.json; reproduction settings and actual task hashes are in LUNA-PAIR-PROVENANCE.json. Full private jobs, native logs, artifacts and request ledgers remain under `.private/` and are excluded from Git.
