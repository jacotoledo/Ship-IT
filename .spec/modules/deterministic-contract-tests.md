---
id: MOD-01
code_paths:
  - scripts/spec.py
  - scripts/env.py
  - tests/test_spec.py
  - tests/test_env.py
  - tests/test_package.py
---

# Deterministic contract tests

## Contract

Design a standard-library Python test suite for the skill package and its helpers.
Run every case in a temporary directory. Do not write to the user's skill store.
Use subprocesses for command-line behavior and direct calls for pure functions.
Assert exit status, output, file effects, and unchanged files where relevant.
Use the documented store contract as the oracle, not the current implementation.
Investigate a mismatch before deciding whether the test or implementation is wrong.

Package and discovery cases:

1. Parse the frontmatter with a standards-aware validator and check the skill name, description, and folder name.
2. Resolve every referenced skill resource. Run from a project path with spaces and non-ASCII characters.
3. Test direct invocation and discovery separately in each supported host. Treat missing hosts as not run.
4. Test a personal link and a project copy. Confirm that each resolves its own resources.

Environment helper cases:

1. Exercise Linux, macOS, and Windows facts with representative environment maps.
2. Cover absent shell variables, piped output, encoding, executable paths, and path separators.
3. Run the helper from another working directory and through the installed link.
4. Parse the output as one JSON object. Assert required keys and actual platform facts.

Spec-store cases:

1. Initialize a new store, boot it, and validate it. Confirm that a second initialization does not overwrite existing data.
2. Add modules and tasks. Assert unique IDs, correct references, priorities, and status values.
3. Exercise every documented command and legal status transition, including blocked, unblocked, dropped, and verified states.
4. Reject missing IDs, invalid flags, duplicate slugs, invalid priorities, broken dependencies, and malformed stores with a nonzero exit.
5. Test self-dependencies and dependency cycles. Record the desired validation rule if the current contract does not define it.
6. Preserve Unicode, quoted text, spaces, and line breaks. Test delimiters that can alter the graph or ledger format.
7. Test missing module files, duplicate IDs, malformed frontmatter, invalid code paths, and acceptance checkbox errors.
8. Confirm that decisions and contract changes append history, while routine status changes do not.
9. Assert that failed commands leave the existing store unchanged. Test interrupted writes and concurrent writers where supported.
10. Check root containment, path traversal, and symlink escape. Run permission and read-only cases only where the platform supports them.
11. Run all cases with LF and CRLF inputs. Exercise Windows, macOS, and Linux in the supported Python versions.
12. Accept a normal Markdown link as a list item. Reject malformed acceptance checkboxes without rejecting ordinary links.

The suite must distinguish a known limitation from a passing case. It must not add unsupported behavior to the spec by assumption.

## Acceptance

- [x] `python -m unittest discover -s tests` runs the deterministic suite without network access.
- [ ] A case inventory maps each contract item to test IDs, observable assertions, and supported platforms.
- [ ] The suite fails when a representative defect is injected into each helper.
- [ ] A clean Windows, macOS, and Linux run reports pass, fail, and skip counts separately.
