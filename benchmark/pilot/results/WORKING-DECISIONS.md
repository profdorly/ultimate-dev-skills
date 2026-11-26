# Benchmark working decisions

- Current focus: behavioral value of repository skills, measured with paired fresh sessions; no production data or live GitHub mutations.
- Completed: debugging, database-migrations, and testing pilots. The latest testing evidence and limits are in [REFUND-STUDY-REPORT.md](REFUND-STUDY-REPORT.md).
- Decision, from 2026-11-19: skill-effect pairs use GPT-6.1 Terra. Luna answered a cheaper model, and the tasks it finished were mostly ones both sides already solved. Past Luna reports stay as recorded. Terra is not a stronger proof by itself; the task still has to be one Terra can fail without the skill.
- Decision: score observable behavior and critical failures separately; preserve every interrupted session and any evaluator correction. Do not claim causality or publication readiness from a handful of runs.
- Next experiment, authorized 2026-11-19 and not yet paid: `fixtures/testing-defect` on Terra. Gateway hard stop is $0.70 and 8 requests per session. The second session starts only if the first stays complete and settles at or below $0.35 on that meter. See PROTOCOL.md.
- Before publication: complete independent blinded review and full manual privacy review of candidate artifacts. Raw `.private/` logs are not cleared for release.
