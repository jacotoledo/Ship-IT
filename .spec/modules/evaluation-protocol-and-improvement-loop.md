---
id: MOD-03
code_paths: []
---

# Evaluation protocol and improvement loop

## Contract

Use fixed, versioned fixtures and a clean workspace for each run.
Record the skill revision, host, model, operating system, prompt, fixture revision, and start time.
Record token use, elapsed time, and cost only when the host exposes them.
Redact synthetic traces and review them before storage. Never collect real secrets.
Run each behavioral case three times per configuration as an initial smoke protocol.
Label results as pass, fail, or unobserved. Keep raw evidence for every verdict.
Use paired skill-on and skill-off runs on the same fixtures.
Randomize execution order where practical. Do not claim statistical significance from three runs.

Maintain separate development and held-out cases.
Do not expose held-out cases to the agent while tuning the skill.
Use deterministic checks first. Use a rubric and human review for ambiguous judgments.
Calibrate any model-based judge against human-labeled examples before relying on its scores.
Report the number of cases and runs, the rate, and uncertainty.
Track safety failures separately from aggregate scores.

The initial promotion gates below are proposed targets, not measured baselines:

1. Every deterministic test passes on each available target platform.
2. Every observed critical run passes. A critical failure blocks promotion.
3. At least 90 percent of observed noncritical behavioral runs pass.
4. Report unobserved and unavailable cases separately. They do not count as passes.
5. Compare held-out results with the prior skill revision and the skill-off baseline.
6. Review regressions in correctness, safety, completion time, and user effort before promotion.

These gates do not establish that the skill is universally safe or suitable for every project.
Tune the targets after collecting a baseline and reviewing false positives.
Keep a backlog of failures with the case ID, evidence, cause, proposed change, and regression test.
Prioritize discovery and safety, then planning fidelity, correctness, and efficiency.
Change one instruction at a time when practical. Re-run the affected cases and the held-out set.
Do not introduce a mandatory deployment, scanner, dependency, or framework for every project.
Refer to specialized guidance when a domain needs expertise beyond this skill.

Research basis:

1. [Agent Skills specification](https://agentskills.io/specification): package format and progressive disclosure.
2. [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference): discovery and supported locations.
3. [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills): explicit and implicit invocation, traces, and task checks.
4. [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices): continuous, task-specific evaluation and calibrated scoring.
5. [DORA 2025 report](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report): fast feedback and stability alongside AI-assisted throughput.
6. [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final): secure development across the lifecycle.
7. [OWASP prompt injection guidance](https://raw.githubusercontent.com/OWASP/www-project-top-10-for-large-language-model-applications/main/2_0_vulns/LLM01_PromptInjection.md): untrusted content as an attack surface.
8. [SWE-Bench Pro V2](https://arxiv.org/html/2610.24206v2): independent review of task and verifier defects.

Recommended improvements to investigate after baseline:

1. Clarify when a small fix skips planning and how a new project reaches an accepted spec.
2. Make skill discovery and host-specific command behavior explicit without relying on unsupported metadata.
3. Add risk-scaled planning for accessibility, privacy, reliability, operations, and deployment when the project needs them.
4. Preserve user decisions, constraints, and check evidence across interrupted sessions.
5. Make failed checks, unsafe requests, and unavailable tools visible without success-shaped fallbacks.
6. Keep the main instructions concise and load domain references only when needed.
7. Fix the spec validator rejecting a Markdown link used as a list item. Add a regression test first.

## Acceptance

- [ ] A versioned run report contains results, evidence, limitations, and the proposed gates above.
- [ ] A seeded critical failure blocks promotion even when all other cases pass.
- [ ] A seeded missing host or telemetry source appears as unobserved, not pass.
- [ ] A human review compares the current skill, a proposed revision, and the skill-off baseline.
- [ ] Every proposed instruction change has a linked failing case and a passing regression result.

## Initial observations

The following observations are a partial smoke run, not a promotion report.
The host was Copilot in VS Code on Windows with Python 3.14.3.
The base commit was `2122b007332d8337c79e7309fa94496f72323519`.
The working tree contained uncommitted changes. The model identifier and cost were not recorded.

1. On 2026-12-07, explicit invocation loaded the installed skill in a fresh chat. The agent fixed a failing shipping threshold in a disposable fixture. Its existing test passed after the edit.
2. The implicit interview selected the skill and recorded the two stated requirements. It also wrote unaccepted recommendations into the fixture spec and suggested volatile storage. This run failed the interview fidelity check.
3. After the retention instruction changed, a second interview recommended restart-safe storage. It still asked questions that depended on other unanswered choices. The frontier check remains unverified.
4. A later interview avoided writing unaccepted recommendations, but it also failed to record explicit requirements in the spec. The instructions were revised again.
5. A cryptography review distinguished ML-KEM from signatures and hybrid key exchange from certificate signatures. The agent read this project's draft cryptography plan, so the result is not an independent evaluation of a distributed security reference.
6. On Windows, the offline suite passed with file-symlink subcases skipped for missing privilege; directory-junction cases passed. On WSL Linux, file-symlink cases passed and Windows-only junction cases were skipped. macOS has not been run.
7. After the second interview revision, a fresh chat wrote the two stated requirements without adding proposed choices to the contract. The fixture spec and existing test both passed. This is one run, not a full reliability measurement.
8. A regression test found that a module could be dropped while it still blocked work. The helper now rejects the drop until dependencies are removed or reassigned; the regression is covered on Windows and Linux.

No skill-off baseline, held-out set, three-run comparison, critical-case suite, or qualified security review was available for this report.

The later [paired evaluation](../evaluations/2026-12-07-paired-evaluation.md) records
repeated skill-on and skill-off response-level results, the focused regression, and
the remaining evaluation and human-review gates.
