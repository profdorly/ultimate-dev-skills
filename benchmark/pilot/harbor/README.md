# Harbor pilot setup

This is a local, unpublished pilot. Harbor 0.24.0 and Codex CLI 0.166.0 are pinned. The full host Python dependency resolution is in requirements.lock. The base Node image is pinned by digest. Debian package repositories are not historical snapshots; the built image ID is captured in the generated manifest. Preserve that exact image for future repeats or explicitly record a changed image.

## Prepare without API spend

From the repository root:

```bash
bash benchmark/pilot/harbor/setup.sh
benchmark/pilot/.runtime/bin/harbor run -c benchmark/pilot/.generated/nop.json
benchmark/pilot/.runtime/bin/harbor run -c benchmark/pilot/.generated/oracle.json
benchmark/pilot/.runtime/bin/python benchmark/pilot/harbor/launch.py canary
```

Use a clean working directory and `PYTHON_DOTENV_DISABLED=1 HARBOR_TELEMETRY=0` when invoking Harbor directly. The launcher already does that. Nop must fail the automated indicators; oracle must pass. These agents do not make model calls. The oracle migration only demonstrates the automated subset; its human/process criteria are not a complete migration solution. See results/HARBOR-VALIDATION.json for actual material-check outcomes. Generated task directories contain hidden tests and reference solutions: never mount them wholesale into the evaluated agent. Harbor stages the project through its Dockerfile and verifier separately.

The normal Codex catalog was probed offline through app-server skills/list. Controls contained five CLI-bundled system skills; treatment had those same skills plus exactly the relevant repository skill. No project/home instructions from this Mac were mounted. This establishes discovery only, not actual loading or adherence. Skill loading must be observed in the paid session log. The bundled skills must be kept constant and disclosed as background configuration.

## Models and initial allowance

Sources checked 2026-10-31:

| Candidate | Input / million | Output / million | Intended use |
| --- | ---: | ---: | --- |
| GPT-6 Luna | $0.10 | $0.50 | First cheap feasibility/cost pair |
| GPT-6.1 Terra | $1.00 | $5.00 | Candidate for focused code fixes |
| GPT-6.1 Sol | $2.00 | $10.00 | Recommended balanced model for a later, stronger confirmation block |

Sources: https://developers.openai.com/api/docs/models/gpt-6-luna ; https://developers.openai.com/api/docs/models/gpt-6.1-terra ; https://developers.openai.com/api/docs/models/gpt-6.1-sol . Prices are Standard, short context. Account/model access has not been tested. Model aliases can change; record backend identifiers/fingerprints when provided. Do not change models halfway through a pair. The choice is a cost/capability hypothesis, not measured quality on our fixtures.

The first paid block is one debugging pair, sequential, model GPT-6 Luna, medium effort, 300 seconds per session (revised block), no web search, no paid judge, no automatic retries. The seed is 20261031; order is generated before paid outcomes. Stop after the first session and inspect usage before launching the second. This block supersedes the earlier generic plan for three pairs per task; repeats need a new declared block. Earlier Kiro diagnostic calls are not part of this experiment.

The gateway grants at most $0.50 in conservative request reservations per session and at most 32 requests. It reserves before forwarding, never refunds, retains reservations for failed/unknown outcomes, fixes the upstream/model, disallows hosted tools and hidden prior-response context, and caps requests at 128 KiB plus outputs at 4096 tokens. The two-session block therefore reserves at most $1.00 by this accounting. No claim that timeouts bound spending is made. The engineered upper bound assumes inline text/code token usage is bounded by UTF-8 request bytes plus an 8192-token margin and that prices stay within the conservative $0.50 input/$1 output per million reservation rates. It is NOT a provider-guaranteed billing cap. A dedicated project spend cap, if offered for the account, remains an additional control; verify enforcement rather than treating alerts as a cap. Gateway restrictions can truncate reasoning or halt a task and must be held equal across both conditions. A budget stop is recorded separately from task failure.

Illustration, not a run forecast: at 100k input and 10k output tokens per session, two sessions cost about $0.03 for Luna, $0.30 for Terra, or $0.60 for Sol (uncached Standard text). Actual repeated context, reasoning/output, cache writes and failures affect billed usage. After the first pair, use observed usage to make a planning estimate for the next block with an explicitly chosen margin. Never extrapolate a quality conclusion or a precise full-study bill from one pair.

## Put the key in Keychain, never in chat

Create a new OpenAI API project dedicated to this benchmark and a project-specific key restricted to the required Responses capability where supported. Keep other services/models disabled where possible. Check spend controls in the platform dashboard. Do not reuse a production key. Do not paste the key into this chat, a tracked file, a shell command argument, or the clipboard while sharing the screen.

In your own Terminal, from the repository root:

```bash
python3 benchmark/pilot/harbor/credential.py store
```

The prompt hides input and uses the macOS Keychain API directly, avoiding shell history/process arguments. macOS may ask for Keychain access. The dedicated service is `ultimate-dev-skills-benchmark-openai`, account `pilot`. The helper has no command that prints the stored value. Its syntax was checked; storing a real key remains a user action and has not been tested in this run. You can inspect or delete the entry with Keychain Access and revoke the project key on the OpenAI platform after the pilot.

## First paid session — only after the key and launch gates are ready

```bash
benchmark/pilot/.runtime/bin/python benchmark/pilot/harbor/launch.py first
```

The key is read only by the launcher, held in memory and a temporary 0600 file mounted only into a separate gateway container. It is never passed to Codex: Codex receives an expendable gateway token. The temporary credential file is removed on normal exit. A host crash may leave it behind; inspect task-specific temporary secret directories and revoke the dedicated key if needed. Raw private logs must be reviewed before publication. The launcher aborts on a failed canary and atomically prevents silently repeating the same paid slot. An unresolved/failed attempt needs investigation and a declared replacement, not deletion of the claim file to retry.

The agent runs as a non-root user in a disposable Docker environment with phase-specific network rules; the verifier has no network. The gateway is separately networked and can only forward to the fixed OpenAI Responses URL in its code. The evaluated agent's network allowlist contains only the gateway. Keyless probes check gateway health, direct HTTPS/DNS denial, denial of unapproved external TLS, absence of the gateway secret/Docker socket/host auth, and hidden tests not yet staged. Harbor uses a transparent network interceptor, so a successful local TCP connection alone is not evidence of external access. These are bounded canaries, not an exhaustive sandbox-security audit.

After the first session, inspect its `ledger/requests.json`, use `cost_report.py <ledger-path>`, review logs/artifacts and classify any failures. The second session has its own explicit command:

```bash
benchmark/pilot/.runtime/bin/python benchmark/pilot/harbor/launch.py second
```

Both session slots are limited to one attempt by the launcher. The real API connection, account access, actual skill loading, complete trajectories and real token metering cannot be verified without the key. Do not label the draft configurations or offline material checks as benchmark results. The complete PROTOCOL.md rubric still applies: Harbor's numeric automated reward is only a subset, and critical failures must be reported separately. Human evaluation should use blinded artifact copies; no independent blind review has happened yet.

## Completed first pair

See [LUNA-PILOT-REPORT.md](../results/LUNA-PILOT-REPORT.md) for the completed debugging comparison and its limitations. Both paid slots have been used; these commands intentionally do not silently repeat them. Any future block must have new declared run IDs and preserve earlier failures. The actual API path and token metering worked in the completed pair, while intermittent prior transport failures remain unexplained.

## Terra block update

The Terra block is complete; see [TERRA-PILOT-REPORT.md](../results/TERRA-PILOT-REPORT.md). Launching now uses a separately pinned HTTPX gateway image built by setup.sh. Its credential remains outside the agent. Terra requests use an initial conservative reservation followed by settlement only when complete token usage is known; uncertain requests retain their initial reservations. The allowance is $1 per Terra session. The earlier no-refund description applies to the historical Luna runs. These mechanics differ from the Luna block and must be disclosed in comparisons. Both Terra slots and the separately declared replacement are consumed, so further runs require a new documented block.

## Migration pilot settings and current status

The migration feasibility block used a 512 KiB request limit, 8192 output tokens per request and a $1 conservative allowance per session. Fully metered requests settle at conservative Luna rates; uncertain requests retain their reservations. Connection-establishment retries and the earlier adaptive changes are detailed in PROTOCOL.md. Both completed sessions passed independent basic SQL checks after a control replacement; additional criteria await independent blind review. See [the report](../results/LUNA-MIGRATION-REPORT.md).
