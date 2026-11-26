# Framework selection review

Current model/implementation settings supersede this initial review: see [harbor/README.md](harbor/README.md).

Reviewed 2026-10-31. Recommendation: Harbor with its native Codex agent, local disposable Docker tasks, custom deterministic checks and human evidence review. Use SkillsBench as methodological reference. No model requests were made for this review, no API key was collected, and no framework execution has been validated yet. Source inspection and documentation establish available interfaces, not a successful integration.

## Findings

- **Harbor** supplies task environments, verifiers, repeated trials, trajectories and a native Codex integration. The inspected Codex class explicitly advertises skills support and registers supplied skill directories in Codex's normal discovery location. The generic ACP agent supports registry and local entries, saves ACP events and trajectories, and supports V3-style model selection. However, its capability declaration does not advertise skills support. No Kiro-specific integration was found in the inspected agent code, and the ACP registry tree had no Kiro entry. A local entry could be used to develop a Kiro integration, but authentication, Linux installation, native skill discovery, metering and permission behavior still need validation. This is possible extensibility, not confirmed Kiro compatibility.
- **SkillsBench** is a benchmark and methodology reference, rather than the preferred minimal runner for this repository's custom debugging and database-migration tasks. Its current README uses BenchFlow, native task.md packages and Docker or Modal. The historical paper used Harbor; treating that historical architecture as its current execution setup was inaccurate. The inspected BenchFlow agent registry did not mention Kiro. Generic ACP extension mechanisms do not establish tested Kiro support.
- **NVIDIA SkillEvaluator** is purpose-built for live with/without-skill comparisons and uses a pinned Harbor release underneath. Its supported agents are Codex, Claude Code and OpenCode, not Kiro. It can accept native tasks and custom-only graders, avoiding its standard LLM judges. It is useful for broader skill-maintenance automation, but the extra layer and standard aggregate scores are unnecessary for our first small, explicitly preregistered pilot. Our safety/critical-failure criteria remain custom regardless of framework.

## Evidence snapshots

Harbor inspected commit: `5eb713ff9500daced4e143b98765a7c732744a1b` (main, package declares 0.25.0; do not assume it is the released version). Relevant files: `src/harbor/agents/factory.py`, `installed/codex.py`, `installed/acp.py`, `installed/acp_runner.py`, `capabilities.py`, `docs-mintlify/agents/acp.mdx`.

SkillEvaluator inspected commit: `a61e1f3ff609118c0c07e5f569aaf58fa5a76be0` (package declares 0.6.0). Its documentation pins Harbor 0.24.0; its release compatibility differs from Harbor main. Relevant docs: agents-and-sandboxes.mdx, tier3-live-evaluation.mdx, custom-graders.mdx.

SkillsBench current README was fetched directly; its full repository clone did not finish during review and was not used as code evidence. BenchFlow's current `src/benchflow/agents/registry.py` was fetched directly (SHA-256 `622f97755ed91bfabe3a4aa17be9c460dc16ade7c6a8d5bb363584dffe6b165a`). The ACP registry recursive main tree was inspected for Kiro paths; none were found. These are snapshots and may change.

## Small-cost implementation proposal

1. Pin a released Harbor version and agent version after checking their actual contracts. Convert one debugging fixture into a Harbor task. Validate pristine failure and oracle success without model calls. Review containment, hidden verifier access, inherited instructions and native skill discovery for the exact installed version.
2. Candidate model: `gpt-5.4-mini-2026-03-17`, subject to account access and Codex compatibility verification. The official model page lists standard pricing at $0.75 per million input tokens, $0.075 cached input, and $4.50 output. Example only: two sessions each totaling 100,000 uncached input and 10,000 output tokens would cost $0.24 combined. This is arithmetic, not a prediction of our runs. Reasoning/output tokens, repeated context and failures affect actual cost.
3. First paid block: one pair only (two fresh sessions), sequential, randomized order, fixed model/effort, no automatic retries, no paid LLM grader, identical timeouts. Record complete events/artifacts and reported token use before considering more runs. A time limit is not a monetary cap. Verify account spend enforcement and a conservative request-level/run budget mechanism before paid execution; start with a proposed $1 budget for the first pair, not a guarantee or a charge authorization inferred from this document.
4. Only then decide on repeat pairs and the database-migrations task. Do not generalize from one pair or the earlier Kiro arithmetic diagnostics. If the task is too easy to reveal differences, document the ceiling and create a newly versioned task before further scored runs.

## Primary sources

- https://github.com/harbor-framework/harbor
- https://github.com/harbor-framework/harbor/blob/main/docs-mintlify/agents/acp.mdx
- https://github.com/harbor-framework/harbor/blob/main/src/harbor/agents/installed/codex.py
- https://github.com/benchflow-ai/skillsbench/blob/main/README.md
- https://github.com/benchflow-ai/benchflow/blob/main/src/benchflow/agents/registry.py
- https://docs.nvidia.com/skills/skillevaluator/agents-and-sandboxes
- https://github.com/NVIDIA/SkillEvaluator/blob/main/docs/custom-graders.mdx
- https://developers.openai.com/api/docs/models/gpt-5.4-mini
