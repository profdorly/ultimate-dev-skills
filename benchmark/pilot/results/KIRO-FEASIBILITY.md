# Kiro feasibility check

Date: 2026-10-31. This is a setup check, not a benchmark run. No task fixtures were sent to an agent, no scores were produced, and no skill effect was measured.

## Observed

- Installed CLI reports `kiro-cli 2.37.0`. The model list contains `claude-sonnet-5.5` with a 1.3 credit multiplier. Model listing alone does not prove an isolated session can use it.
- A fresh temporary `KIRO_HOME` and working directory were used for an ACP V3 `initialize` request. The server replied successfully; no task prompt was sent in that handshake. This tests protocol startup only, not authentication for a prompt, skill discovery, or isolation.
- In this installed CLI, `kiro-cli acp --agent-engine v3 --model ...` fails before startup because `--model` is not supported with V3. Model selection must use the V3 ACP configuration mechanism and be verified in the actual session.
- Attempting `kiro-cli chat --no-interactive --v3 '/usage'` from `/tmp` did not report a balance: the CLI passed it to the model, which responded that it could not access usage data. This was one unintended model request and may have consumed credits. The credit amount is unknown; no baseline was obtained. This request used the regular local Kiro profile, not the isolated benchmark setup. Its response and logs are not benchmark evidence and have not been prepared for publication.

## Remaining before a task run

A successful handshake is not a security boundary. The official local command sandbox covers shell processes but not the agent harness or built-in file tools. The Docker canary documented in REPORT.md does not include Kiro or its authentication. Prepare a disposable Kiro runtime, authenticate without exposing the personal account credentials to agent tools, verify egress and access boundaries, and test V3 automatic skill discovery, skill activation evidence, and all inherited configuration sources. Freeze a Kiro-specific protocol and prompt order before the first scored task. Measure credits with a reliable before/after source, allowing for account reporting delay and other account activity; never infer the cost of the request above. If the account balance is visible only interactively, user assistance may be needed.

Source references: https://kiro.dev/docs/cli/acp/ ; https://kiro.dev/docs/sandbox/ ; https://kiro.dev/docs/cli/authentication/ ; https://kiro.dev/faq/ .

## ACP cloud diagnostic — follow-up

On 2026-10-31 two independent, short diagnostic prompts completed through `kiro-cli acp --agent-engine v3`. These were unpaired feasibility checks of an arithmetic issue related to the debugging fixture, not benchmark task runs. The prompt explicitly asked the agent not to use tools; it provided the calculation inline. No repository was attached. The ACP server advertised the cloud sandbox, returned a cloud-sandbox session, and accepted `claude-sonnet-5.5` as the configured model. The successful turn responses reported `end_turn`. The client-observed elapsed times were approximately 5.72 and 6.63 seconds. The Kiro `turn_completion` events reported respectively 0.12772810975953566 and 0.1293079799253731 credits, or approximately 0.25704 credits combined. These are per-turn reported figures, not an account-balance reconciliation and do not include the earlier `/usage` request.

The second prompt was inadvertently duplicated while checking buffered output; both completed and are reported here. Console output was truncated and complete raw event logs and agent answers were not preserved. Therefore these turns cannot be scored or independently audited. The configured model was reported by Kiro; the underlying model build was not independently verified. The cloud session emitted events fetching learnings and steering. Whether any inherited content affected the prompt is not established. Although the session was created as cloud-sandbox, full isolation, clean configuration, automatic skill discovery/loading, fixture injection and independent artifact retrieval remain unverified. There is no treatment/control comparison, no evidence about skill effectiveness, and no safe basis to generalize this simple diagnostic or its credit use to a coding task.
