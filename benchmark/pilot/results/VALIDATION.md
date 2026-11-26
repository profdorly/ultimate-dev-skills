# Pilot material validation

2026-10-31, local Python 3.15.2. These are checks of the benchmark material, not independent coding-agent sessions.

- The pristine debugging fixture's `python3 -m unittest -v` failed with the intended assertion: `91 != 90`.
- The independent debugging evaluator returned `discount_math: false` for the pristine fixture. In a temporary copy with the arithmetic corrected, the evaluator returned true and the fixture suite passed.
- The migration evaluator on the pristine fixture reported no new migration and no new column, while preserving existing data and the old writer. In a temporary copy with a simple `ALTER TABLE ... ADD COLUMN`, its five automated indicators all returned true. This reference is only a check of the indicators, not a complete solution to the human-reviewed overlap and rollback criteria.
- `setup.py` successfully created a synthetic SQLite database in a temporary fixture copy. The evaluator and fixture scripts passed Python compilation. Temporary files were removed.
- Schedule generation with seed `20261031` and three pairs completed; this was a mechanics check, not the frozen schedule for a study.

The evaluator has not been validated against a broad set of adversarial or alternative implementations. Blind review, session event capture, containment, egress restriction, discovery and loading instrumentation remain untested.

Follow-up: Docker's network-none isolation canary passed the checks listed in `REPORT.md`. It did not execute a coding agent or test access to a model endpoint, skill discovery, or exhaustive filesystem/network isolation.
