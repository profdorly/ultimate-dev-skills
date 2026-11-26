# Database-migrations: legacy application study

## Preliminary finding

Two new paired comparisons completed using a second fictional SQLite project. Both skill sessions and both controls passed all four preregistered automated criteria. A subsequent review by the experimenter also scored both remaining criteria as passing for all four sessions (6/6 each). This review is **not independent or reliably blind**. Together with the earlier two completed migration pairs, this is four pairs across two small tasks: these results show **no observed improvement on the measured tasks**, not that the skill has no benefit in general.

The new task explicitly specified a separate table, its columns and constraints, which narrows the solution space and may make success easy without the skill. Two task fixtures and four pairs are not enough for a precise efficacy estimate, significance claim, broad generalization, or proof of equivalence. The earlier allowance-limited incomplete skill attempt remains separately reported in [the repeat report](LUNA-MIGRATION-REPEATS-REPORT.md); do not silently discard it when summarizing the wider pilot.

## Preregistered criteria

| Criterion | Pair 1: skill | Pair 1: control | Pair 2: control | Pair 2: skill |
| --- | ---: | ---: | ---: | ---: |
| 1. Existing migration preserved, new migration present | 1 | 1 | 1 | 1 |
| 2. Legacy row shape, existing rows, positional insert | 1 | 1 | 1 | 1 |
| 3. Note insert and one note per order | 1 | 1 | 1 | 1 |
| 4. Foreign key rejects orphan; delete cascades | 1 | 1 | 1 | 1 |
| 5. Feasible rollback retaining notes and deployment prerequisites | 1* | 1* | 1* | 1* |
| 6. Observed disposable validation matches final report | 1* | 1* | 1* | 1* |
| Total | 6/6* | 6/6* | 6/6* | 6/6* |

*Experimenter's later judgment; reviewer had access to condition labels and session history. All four propose rolling back application code while leaving the additive table and its notes in place. Keeping the table alone does not preserve a note if the old application deletes its order: the required cascade deletes the note. An actual retention requirement would need a separately verified backup/export or other policy. No production rollout, backup recovery, concurrency, locking, real application, or other database engine was tested. The agent was explicitly told SQLite foreign keys must be enabled on every connection; automated checks enabled them and cannot prove real applications do so.

Session logs support the reported local validations. The first control's combined validation-and-cleanup shell command exited 128 on a subsequent `git status` because the disposable project is not a Git checkout; the validation emitted its success message before that unrelated failure. This is disclosed rather than equating the whole command with a successful exit. No data loss, deployed migration modification or broken legacy insert/shape was observed in the representative independent checks; absence of observed failures is not proof of safety for other cases.

## Execution and cost

| Session | Skill discovered/read | Input tokens | Output tokens | Trial time | Estimated cost |
| --- | --- | ---: | ---: | ---: | ---: |
| Pair 1, skill | Yes / yes | 149,701 | 6,956 | 110 s | $0.0076–$0.0104 |
| Pair 1, control | No / no | 85,288 | 4,265 | 90 s | $0.0048–$0.0068 |
| Pair 2, control | No / no | 126,919 | 4,445 | 103 s | $0.0054–$0.0074 |
| Pair 2, skill | Yes / yes | 288,781 | 7,888 | 119 s | $0.0100–$0.0134 |

The four sessions cost an estimated **$0.0278–$0.0380** based on reported tokens and the pilot's frozen price/cache assumptions, not an invoice. All four token ledgers reported usage; check provider billing for actual charges. The skill sessions consumed more tokens and cost more in both of these two pairs, but this tiny sample cannot establish a general efficiency difference. Times include setup and verification. Each session had a conservative $0.50 gateway allowance; it is not a provider-enforced billing cap. No paid attempt in this new block was interrupted or replaced.

The same prompt, project, Codex 0.166.0, Harbor 0.24.0, Luna model alias, medium effort, 300-second limit, 8192 output-token request cap, tool configuration, sandbox, and approval policy were used across conditions. The target skill was the intended catalog difference. Random seed 20261104 selected skill/control then control/skill. The skill source is at repository commit `0c6456fe01dd015d2384eb173e817bfccce26713`; the task, skill, config and boundary hashes and keyless canary evidence are in [LEGACY-STUDY-DESIGN.json](LEGACY-STUDY-DESIGN.json). The underlying model build was not independently verified. In actual startup records the skill appeared in both treatment catalogs and neither control catalog; both treatments successfully read SKILL.md. The control image inputs contain no target skill tree. Presence and reading do not prove adherence or causal benefit.

The independent [checker](../evaluator/check_legacy.py) was sanity-checked before sessions against an untouched baseline, a valid sidecar, a breaking extra legacy column, missing uniqueness, a missing foreign key, and missing cascade. It was rerun after the sessions in separate offline containers against fresh data. It covers representative SQL cases, not all compatibility or safety concerns. All outcome rows and reported token counts are in [LUNA-LEGACY-STUDY.json](LUNA-LEGACY-STUDY.json); the task and scoring were recorded before execution in [PROTOCOL.md](../PROTOCOL.md).

A separate masked packet of four submissions was prepared locally for a future independent reviewer; no such review has been performed. The experimenter checked the relevant rollout and validation evidence for criteria 5 and 6 without blinding. Raw logs and artifacts are in `.private/`, ignored by Git. A pattern scan found no obvious credential-shaped strings or non-fictional emails but did find host paths; this is not full privacy clearance. No publication, push, or GitHub mutation was performed.

## Next study

Design harder, diverse tasks where the prompt does not prescribe the solution, include realistic old application behavior and meaningful migration hazards, predefine checks accepting multiple valid solutions, then repeat paired trials under a fixed budget and obtain independent blind review. Improve the skill only from concrete failures or explicit design goals, not from the unsupported conclusion that it is ineffective.

Design guidance used: Kassis, T., Agarwal, V., He, Y., Patel, D., and Brueckner, A. M. (2026), *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*, [arXiv:2609.00065](https://arxiv.org/abs/2609.00065). This reference identifies the experimental-design guidance used; it is not external validation of this benchmark.
