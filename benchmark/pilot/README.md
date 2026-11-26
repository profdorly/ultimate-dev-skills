# Skills behavioral benchmark pilot

The Harbor pilot, fixtures and scoring protocol are prepared; **one debugging pair has completed**. Start with [harbor/README.md](harbor/README.md) for setup, model recommendations, credential storage and budget controls. Read [PROTOCOL.md](PROTOCOL.md) before execution and [results/REPORT.md](results/REPORT.md) for evidence and remaining live-verification limits. Evaluate untrusted outputs only in disposable environments.

Fixture baseline sanity check: copy a fixture to a disposable directory, then run its documented commands. The original larger schedule can be generated with: `python3 evaluator/schedule.py --seed 20261031 --pairs 3`. The current first-pair schedule and seed are in the Harbor amendment to the protocol. The hidden checker is intentionally outside fixture directories. `PROMPT.txt` is the sole task prompt and is identical across conditions.

Basic container canary: `python3 evaluator/isolation_canary.py`. It requires Docker and the pinned Alpine image. A passing result does not establish a safe session environment or authorize a benchmark run; see the report and protocol for remaining gates.

The current implementation is in [harbor/README.md](harbor/README.md). Harbor, Codex and Docker material checks have now run without API credentials. The first completed Luna comparison is in [results/LUNA-PILOT-REPORT.md](results/LUNA-PILOT-REPORT.md). The database-migrations pair is complete; see [the report](results/LUNA-MIGRATION-REPORT.md) for automated results and remaining review limitations. See [results/HARBOR-VALIDATION.json](results/HARBOR-VALIDATION.json) for the eight offline outcomes. Model recommendations and initial budget settings in the Harbor guide supersede the earlier framework-review candidate.

A second completed pair uses GPT-6.1 Terra. See [TERRA-PILOT-REPORT.md](results/TERRA-PILOT-REPORT.md) for the descriptive Luna/Terra comparison, the regression-test difference, cost assumptions and infrastructure limitations.

Two additional migration pairs were attempted; one session was interrupted by a limit. See [the repeat report](results/LUNA-MIGRATION-REPEATS-REPORT.md) for measured results, costs and remaining blind review.

A later non-independent review of the completed migration submissions is documented in [MIGRATION-TECHNICAL-REVIEW.md](results/MIGRATION-TECHNICAL-REVIEW.md).

Two additional pairs on the legacy positional-writer task are in [LUNA-LEGACY-STUDY-REPORT.md](results/LUNA-LEGACY-STUDY-REPORT.md).

The testing skill was compared in two pairs; see [LUNA-TESTING-STUDY-REPORT.md](results/LUNA-TESTING-STUDY-REPORT.md).

The same testing task was also run with GPT-6.1 Terra; see [TERRA-TESTING-REPORT.md](results/TERRA-TESTING-REPORT.md).

The follow-up refund task and current working decisions are in [REFUND-STUDY-REPORT.md](results/REFUND-STUDY-REPORT.md) and [WORKING-DECISIONS.md](results/WORKING-DECISIONS.md).
