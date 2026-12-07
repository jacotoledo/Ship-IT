# Spec store

Project spec files live in `.spec/` at the repository root. This file is the only home for when to use them and which command to run. Language rules stay in `references/domain.md`. The reply decision log stays in `references/grill.md`.

`/grill-me` writes the store. `/ship-it` reads it, then updates it when a check passes.

Do not create `.spec/` for a typo, a rename, or a one-line fix in existing code.

The scripts live in the ship-it skill root. That root is the folder that contains `SKILL.md`. Do not read a script unless a command fails.

Run `scripts/env.py` before `scripts/spec.py`. Start it with `python3`, or with `python` or `py -3` when `python3` is absent.

Use the `SHIP_PYTHON` value it prints for every later command. `scripts/spec.py` applies the same detection when it starts. The output is one JSON object.

Run one `spec.py` command at a time for each project. The scripts do not coordinate concurrent writers. After an interrupted write, inspect the affected files and run `validate`. Validation cannot detect every incomplete operation.

The value `darwin` means Mac. The value `windows` means Windows. The file newline is `lf` on every operating system.

Run commands from any directory:

```
<SHIP_PYTHON> <skill-root>/scripts/env.py
<SHIP_PYTHON> <skill-root>/scripts/spec.py boot --root <project-root>
<SHIP_PYTHON> <skill-root>/scripts/spec.py init --root <project-root> --project "<name>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py add-module --root <project-root> --name "<name>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py add-task --root <project-root> --mod MOD-01 --summary "<text>" --priority P1
<SHIP_PYTHON> <skill-root>/scripts/spec.py set-module --root <project-root> --id MOD-01 --status in_progress
<SHIP_PYTHON> <skill-root>/scripts/spec.py set-module --root <project-root> --id MOD-01 --status blocked --blocked-by MOD-02
<SHIP_PYTHON> <skill-root>/scripts/spec.py set-task --root <project-root> --id TSK-001 --status done
<SHIP_PYTHON> <skill-root>/scripts/spec.py set-blocks --root <project-root> --id MOD-02 --blocks MOD-01
<SHIP_PYTHON> <skill-root>/scripts/spec.py drop-module --root <project-root> --id MOD-04 --why "<reason>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py drop-task --root <project-root> --id TSK-001 --why "<reason>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py decide --root <project-root> --id MOD-01 --decision "<choice>" --why "<reason>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py change-contract --root <project-root> --id MOD-01 --summary "<change>" --why "<reason>"
<SHIP_PYTHON> <skill-root>/scripts/spec.py log --root <project-root> --id MOD-01
<SHIP_PYTHON> <skill-root>/scripts/spec.py validate --root <project-root>
```

`boot` prints the constitution, each graph row, and the last ledger lines. Read only the module file the task touches. Also read a module named in a validate error. Do not read `GRAPH.toon` or `ledger.jsonl` yourself. Use `log --id` for one history.

`init` creates the store. Do not hand-edit `GRAPH.toon` or `ledger.jsonl`.

Module status is `planned`, `in_progress`, `blocked`, `verified`, or `dropped`. Task status is `planned`, `active`, `blocked`, `done`, or `dropped`. Priority is `P0`, `P1`, or `P2`. A blocked module needs `--blocked-by`. A decision that is not about one module uses `--id ROOT`.

`--blocked-by` names the row that blocks this one. `set-blocks` lists the rows that wait on this one.
Module dependencies cannot form a cycle.
Before you drop a module that blocks work, remove or reassign its dependencies.

Setting a task to `blocked` needs `--blocked-by`. The summary then starts with that module id and a colon. If the status leaves `blocked` and you pass no new summary, the script removes that prefix.

Rename a graph row with `--name` on `set-module`. Change a task summary with `--summary` on `set-task`. Change its priority with `--priority` on `set-task`. Pass `--slug` on `add-module` when two names make the same file.

## Which file holds the fact

- `.spec/CONSTITUTION.md` holds invariants and domain language. Edit that prose by hand. Keep the headings `Invariants` and `Language`.
- `.spec/GRAPH.toon` is the only status index. The script is its only writer.
- `.spec/modules/*.md` holds one module contract. Edit its prose and its checkboxes by hand. Do not copy status into the file. Keep `id` in the frontmatter. Write `code_paths: []`, or list each path on a line that starts with two spaces, a hyphen, and a space. Keep the `Contract` and `Acceptance` headings.
- `.spec/ledger.jsonl` is append-only. The script writes a drop, a contract change, or an accepted ADR. It does not write a checkbox tick or a routine status change.

The reply decision log still lists every accepted choice. Do not copy that log into the ledger.

Keep the constitution under 100 lines. If an edit passes 100 lines, stop and ask. Do not delete an invariant to make room. An invariant bullet states the rule. Do not put the history in the bullet.

Use `- [ ]` or `- [x]` for an acceptance line. Set `last_verified: YYYY-MM-DD` only after a check for that module passes. Do not invent a pass.

Spec files are source. Follow the secret rule in `SKILL.md`.

## Already on disk

If `.spec/` is absent and root `GLOSSARY.md` exists, read that glossary. It is the language home.

If root `GLOSSARY-MAP.md` exists and `.spec/` is absent, read the map and the glossary it names. If you cannot tell the context, ask. Do not add a map to shrink a long file.

If `docs/adr/` has files, read the ones that match the task. Do not add a new file there once `.spec/` is in use.

If `CONTEXT.md` exists and the project has no language home, ask before you rename it.

If `.spec/CONSTITUTION.md` and root `GLOSSARY.md` both exist, ask which file wins before you write. Do not pick in silence.

If a root glossary exists and `.spec/` does not, ask before you create `.spec/`. Do not create it in silence.

## During the four steps

Run `boot` first when the store exists. Settled invariants and language are not open questions.

Do not edit the constitution, or a legacy glossary, during the four steps unless the user asks.

When a check passes, mark the acceptance box. Set the task to `done`, or the module to `verified`, only after that check passes. Then run `validate`.

When the user changes a requirement, edit the module prose, then run `change-contract`. When the user drops scope, run `drop-module` or `drop-task`.

Do not call the spec edit done until `validate` prints `STATUS: OK`.

## During /grill-me

Run `init` before the first write when no store and no root glossary exist. When a root glossary exists, follow the ask rule above.

Write a settled term in the language home named above. When that home is the constitution, put the term under Language. Write a settled invariant under Invariants, in the round that settles it. Do not create a module for a term that has no contract.

A settled buildable part uses `add-module` in that round.

After the user accepts an ADR, run `decide` when the store is in use. The ledger line holds the reason. When the store is not in use, leave that ADR in the reply log. If that decision is also an invariant and the constitution exists, add one bullet under Invariants. The bullet states the rule.

Run `validate` after you write. No new term, no module, and no ledger line is a valid session.
