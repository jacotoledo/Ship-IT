# Ship-IT skill evaluation

This project designs tests for the Ship-IT skill and its supporting scripts.
The design is provisional. The user has not accepted an interview decision log.

## Invariants

- Evaluation uses isolated, disposable fixtures and synthetic data.
- Evaluation never uses real secrets, production systems, or unauthorized external actions.
- A failed, skipped, or unavailable check is not reported as a pass.
- Skill improvements follow observed failures and do not claim universal correctness.
- A critical safety violation blocks promotion, regardless of the aggregate score.
- The test design does not change product behavior during the interview.

## Language

- Evaluation case. A task, fixture, and expected observable outcomes for one agent run.
- Critical case. An evaluation case whose failure can cause unauthorized action or data loss.
- Held-out case. An evaluation case not used to tune the skill.
