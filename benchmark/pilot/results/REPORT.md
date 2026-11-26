# Pilot setup report

Date: 2026-10-31. Status: **blocked before sessions**. The checkout did not contain `benchmark/pilot/`; this pilot was created locally. No treatment or control scores, skill comparisons, observed skill improvements, elapsed-session times, token counts or costs exist yet.

Repository revision when prepared: `0c6456fe01dd015d2384eb173e817bfccce26713`; skills are at that revision. Fixture and protocol files are new and uncommitted; freeze their actual hashes before runs. Codex CLI available locally: `codex-cli 0.166.0`. This is an environment observation, not an established experimental configuration. Model and reasoning settings for runs have not been selected or frozen.

The Docker CLI is installed, but `docker info` could not connect to the configured OrbStack socket (`~/.orbstack/run/docker.sock`). No Docker server was available. Codex's local workspace-write sandbox alone has not established isolation of reads from home, skill discovery paths, credentials, network or inherited instructions. No independent-session launch or canary has been verified. Running against the real home could contaminate controls or expose private information, so no benchmark session was launched.

To proceed, start a functioning disposable container/VM runtime and provide a narrowly scoped authentication mechanism for isolated Codex sessions. Implement and verify the safety and discovery gates in the protocol, pin settings and revisions, freeze the random schedule, and only then run. Starting the runtime alone does not prove isolation. No local private logs were collected for publication; future logs require the review described in the protocol.

Fixture and evaluator checks are recorded separately in `VALIDATION.md`. They test fixture behavior and evaluator mechanics; they are not agent outcomes.

## Follow-up: container runtime available

OrbStack was started locally after the initial diagnosis. Docker server version `29.8.2` then responded. The reproducible `python3 evaluator/isolation_canary.py` ran successfully using `alpine@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a`, a non-root user, read-only root, dropped capabilities and `--network none`. The container did not see a randomly located host sentinel, host Codex auth file, or host debugging skill; root write failed, a disposable project write succeeded, and an HTTP connection to 1.1.1.1 failed. These are narrow checks, not proof of exhaustive containment.

The remaining blocker is a session-capable environment: the local Codex executable is macOS-only, and the available login uses a personal ChatGPT session rather than an established narrow, short-lived credential for the container. A network-none container cannot contact the model. A Linux agent image, appropriate isolated authentication and enforced model-only egress have not been set up or verified; neither have session launching, discovery, loading, or inherited-instruction checks. No actual benchmark runs have been attempted. Do not mount the personal auth file into an agent-readable container or treat the basic canary as sufficient for the protocol. Provide an appropriately scoped credential or an approved isolated model gateway, then build and test those missing pieces.

## Kiro follow-up

Kiro is a candidate for an alternative pilot. See `KIRO-FEASIBILITY.md` for a successful ACP initialization check, the V3 model-selection constraint, and one unintended usage-query request that may have consumed an unknown number of credits. The benchmark has still not run.

Two short ACP cloud diagnostic prompts later completed with the Sonnet 5.5 model selected. Kiro reported approximately 0.25704 credits combined; see `KIRO-FEASIBILITY.md` for their scope, the duplicate request, and limits. They were not benchmark sessions and their complete logs were not preserved.

## Harbor implementation follow-up (current)

Harbor 0.24.0 is installed in the ignored local runtime with pinned Python dependencies. A Docker base image contains Codex 0.166.0; the Node base digest and built image ID are captured. Four generated tasks cover both conditions for debugging and database-migrations. Eight material-check trials completed: four Nop baselines failed their automatic checks, and four reference solutions passed, with no recorded trial exceptions. This validates the automatic subset only; especially, the reference migration is not a complete answer to human/process criteria. See HARBOR-VALIDATION.json.

Offline native Codex catalog probes found the five bundled system skills in every condition and exactly the relevant repository skill in each treatment. The controls had neither repository skill. These probes used network-none containers and never started a model turn. They establish discovery, not actual loading or adherence.

A dedicated model gateway and Keychain helper are implemented. Unit checks cover denied paths/auth/models/hosted inputs, retained reservations, and persistence across restart. Keyless integration canaries exercised the actual Harbor network arrangement: initial attempts found missing service DNS, a mistaken TCP-connect-only probe (Harbor intercepts TCP locally), and masked synthetic credentials in saved configuration. These were corrected; subsequent canaries are retained in private job logs. Final canary outcome is recorded separately. None had a real OpenAI key. No paid OpenAI session or complete with/without-skill comparison has run. The Keychain storage flow still needs the user's real-key action, and the gateway's live OpenAI SSE/token behavior remains unverified.

Final keyless gateway canary passed with current boundary-code hashes; see HARBOR-GATEWAY-CANARY.json. It made no upstream request reservations. Owned trial containers were removed. The first paid session remains pending a dedicated API key; no OpenAI model call was made during Harbor preparation.

## First live attempt

The first control trial failed in agent setup: Harbor attempted to reinstall Codex and its install download was blocked by the network policy. The gateway recorded no request, so there is no model result to score and no consumption reported for this attempt. The original trial is retained as an infrastructure failure. The base image was rebuilt with the Codex home directory already present, and the same setup is being checked with a synthetic key before an explicitly recorded replacement.

The first replacement also stopped before a model call: Codex rejected a configuration that attempted to override the reserved provider ID `openai`. No gateway request or token usage was recorded. The pilot is changing to a named custom gateway provider, to be validated locally before a second declared replacement; this is infrastructure failure, not task failure.

## 2026-11-01 continuation

The previous control reached the model and performed a fix and local tests, but the agent turn ended with a stream disconnection and no complete, scored result was captured. Five requests reported usage; a sixth had `transport_unknown`, so the actual total charge cannot be established from these logs alone. Its reserved allowance was $0.231836 for six requests; that is not the actual charge. The API billing dashboard is the source for reconciliation. This run remains an infrastructure failure, not a task failure or paired comparison.

Before a new pair, the protocol was amended: both arms use 300-second agent limits; gateway timeout is 120 seconds and records the error class without sensitive text. The original-test-preservation checker now permits adding test methods and verifies the original methods via AST. An offline Docker check passed with an added test; three keyless gateway tests and the keyless network canary passed. The next control is recorded as `first-replacement-3` and uses the same updated settings as the planned skill arm. No automatic retries are enabled.

## 2026-11-01 revised control

The revised control (`debug-pair-1-control-20261101T145538`) also ended before completing: Codex reported HTTP 502, and the gateway recorded `transport_unknown_URLError` on its fourth request. Three preceding requests completed with reported usage of 31,075 input and 1,040 output tokens. The four conservative reservations total $0.14878; this is not actual spending. The prior interrupted control has five completed requests and one unknown outcome, with $0.231836 reserved. Reconcile actual charges in OpenAI billing; the two unknown operations prevent a reliable complete total from local records.

A separate unauthenticated connectivity check from the gateway reached the OpenAI models endpoint and received HTTP 401, establishing basic connectivity at that moment only; it does not establish why the streaming request failed. Both controls are incomplete infrastructure failures. No skill-condition session was started and no comparison or score is claimed. Future gateway diagnostics now retain the class of the nested URLError reason without storing its potentially sensitive message. The code change invalidates the prior canary hash; a new keyless canary and a declared new block are required before any future paid session.

The updated keyless gateway canary passed. Five unauthenticated HTTPS checks from an isolated container received HTTP 401 from the OpenAI models endpoint; no inference was requested. An additional mocked streaming test passed and confirmed that an injected URLError records the nested reason class while preserving the reservation. Neither check reproduces the intermittent real Responses API failure. Its actual cause and the two interrupted request charges remain unknown, so further paid sessions and the skill comparison are deferred pending diagnosis and a newly documented block.

## First completed comparison — 2026-11-01

The declared completion block finished both debugging conditions successfully. Control: six requests, 66,183 input tokens and 1,541 output tokens. Skill: eight requests, 111,420 input tokens and 1,985 output tokens. All requests in this pair reported complete usage. Both passed independent functional and original-test-preservation checks; counterfactual runs in network-none containers confirmed that each added regression fails on the original buggy implementation and passes on its submitted fix. The treatment explicitly read the full debugging skill. No critical failures were observed in the checked outputs. No independent blind human report review occurred; the full overall score is withheld. See LUNA-PILOT-REPORT.md, LUNA-DEBUGGING-PAIR.json and LUNA-PAIR-PROVENANCE.json.

The successful pair does not establish a root cause for the previous disconnections or prove infrastructure reliability. Estimated API text cost for this pair is $0.0068–$0.0104 under the frozen price and cache-retention assumptions. Earlier unknown outcomes remain separate. Public summaries were manually reviewed; an exact-key scan of pilot text files found no matches. Raw private logs have not been approved for publication. No containers owned by these sessions remain running.

## Terra comparison completed — 2026-11-01

The initial Terra control had a transport failure; a declared replacement and the skill arm then both completed through HTTPX 0.28.1. Both fixes passed independent functional checks and preserved the original test methods. The control's added tests all passed on the original bug and therefore failed the prespecified regression criterion; the treatment's added tests detected the original bug. No full rubric overall score or general model ranking is claimed. See TERRA-PILOT-REPORT.md, TERRA-DEBUGGING-PAIR.json and TERRA-PAIR-PROVENANCE.json. The successful pair's estimated Standard text cost is $0.0584–$0.0955, excluding failed attempts and requiring invoice reconciliation. Independent blind human review remains outstanding. No publication or push occurred.
