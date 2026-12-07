#!/usr/bin/env python3
"""Maintain .spec/GRAPH.toon and .spec/ledger.jsonl.

Run this file. It applies scripts/env.py before it writes.
Do not read it unless a command fails.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from env import apply as apply_environment

MODULE_FIELDS = ["id", "name", "status", "spec_file", "blocks"]
TASK_FIELDS = ["id", "mod", "status", "priority", "summary"]
MODULE_STATUS = {"planned", "in_progress", "blocked", "verified", "dropped"}
TASK_STATUS = {"planned", "active", "blocked", "done", "dropped"}
PRIORITIES = {"P0", "P1", "P2"}
LEDGER_OPS = {"DROP_MODULE", "DROP_TASK", "DECISION", "CHANGE_CONTRACT"}
ID_RE = re.compile(r"^(MOD|TSK)-(\d+)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def real_stamp(value: str, pattern: str, regex: re.Pattern[str]) -> bool:
    if not isinstance(value, str) or not regex.match(value):
        return False
    try:
        datetime.strptime(value, pattern)
    except ValueError:
        return False
    return True


class SpecError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def spec_dir(root: Path) -> Path:
    return root / ".spec"


def graph_path(root: Path) -> Path:
    return spec_dir(root) / "GRAPH.toon"


def ledger_path(root: Path) -> Path:
    return spec_dir(root) / "ledger.jsonl"


def constitution_path(root: Path) -> Path:
    return spec_dir(root) / "CONSTITUTION.md"


def modules_dir(root: Path) -> Path:
    return spec_dir(root) / "modules"


def module_filename(spec_file: str) -> str | None:
    """Return the file name, or None when the path leaves modules/."""
    name = Path(spec_file).name
    if spec_file == f"modules/{name}" and name.endswith(".md") and not name.startswith("."):
        return name
    return None


def fail(message: str) -> None:
    print(f"ERR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_utf8(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise SpecError(f"{path.name} is not UTF-8 text") from exc
    except OSError as exc:
        raise SpecError(f"cannot read {path.name}") from exc


def ok(message: str) -> None:
    print(message)


def next_id(prefix: str, rows: list[dict], width: int) -> str:
    best = 0
    for row in rows:
        match = ID_RE.match(row["id"])
        if match and match.group(1) == prefix:
            best = max(best, int(match.group(2)))
    return f"{prefix}-{best + 1:0{width}d}"


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        raise SpecError("name needs a letter or a digit")
    return slug


def cell(value: str, label: str) -> str:
    text = value.strip()
    if not text:
        raise SpecError(f"{label} is empty")
    if "|" in text or "\n" in text or "\r" in text:
        raise SpecError(f"{label} contains a pipe or a line break")
    return text


def parse_graph(text: str) -> dict:
    lines = text.splitlines()
    project = ""
    version = ""
    index = 0
    while index < len(lines) and not lines[index].startswith("modules["):
        line = lines[index].strip()
        if line.startswith("project:"):
            project = line.split(":", 1)[1].strip()
        elif line.startswith("version:"):
            version = line.split(":", 1)[1].strip()
        elif line:
            raise SpecError(f"unexpected graph line: {line}")
        index += 1
    if not project:
        raise SpecError("graph is missing project")
    modules, index = _parse_table(lines, index, "modules", MODULE_FIELDS)
    while index < len(lines) and not lines[index].strip():
        index += 1
    tasks, index = _parse_table(lines, index, "tasks", TASK_FIELDS)
    while index < len(lines) and not lines[index].strip():
        index += 1
    if index != len(lines):
        raise SpecError(f"unexpected graph line: {lines[index]}")
    return {
        "project": project,
        "version": version or "0",
        "modules": modules,
        "tasks": tasks,
    }


def _parse_table(lines: list[str], index: int, name: str, fields: list[str]) -> tuple[list[dict], int]:
    if index >= len(lines):
        raise SpecError(f"graph is missing {name}")
    header = lines[index]
    match = re.match(rf"^{name}\[(\d+)\|\]\{{([^}}]+)\}}:$", header)
    if not match:
        raise SpecError(f"bad {name} header: {header}")
    count = int(match.group(1))
    got = match.group(2).split("|")
    if got != fields:
        raise SpecError(f"{name} columns are {got}")
    rows: list[dict] = []
    index += 1
    while index < len(lines) and lines[index].startswith("  "):
        cells = lines[index][2:].split("|")
        if len(cells) != len(fields):
            raise SpecError(f"{name} row has {len(cells)} cells: {lines[index]}")
        rows.append(dict(zip(fields, cells)))
        index += 1
    if len(rows) != count:
        raise SpecError(f"{name} header says {count} rows but found {len(rows)}")
    return rows, index


def render_graph(graph: dict) -> str:
    def table(name: str, fields: list[str], rows: list[dict]) -> str:
        header = f"{name}[{len(rows)}|]{{{'|'.join(fields)}}}:"
        body = ["  " + "|".join(row[field] for field in fields) for row in rows]
        return "\n".join([header, *body])

    parts = [
        f"project: {graph['project']}",
        f"version: {graph['version']}",
        "",
        table("modules", MODULE_FIELDS, graph["modules"]),
        "",
        table("tasks", TASK_FIELDS, graph["tasks"]),
        "",
    ]
    return "\n".join(parts)


def load_graph(root: Path) -> dict:
    path = graph_path(root)
    if not path.is_file():
        raise SpecError("GRAPH.toon is missing")
    return parse_graph(read_utf8(path))


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(text)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def append_ledger(root: Path, record: dict) -> None:
    for key in ("ts", "op", "id"):
        if key not in record:
            raise SpecError(f"ledger record missing {key}")
    if record["op"] not in LEDGER_OPS:
        raise SpecError(f"unknown ledger op {record['op']}")
    line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
    path = ledger_path(root)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def ledger_records(root: Path) -> list[dict]:
    path = ledger_path(root)
    if not path.is_file():
        return []
    records = []
    for number, line in enumerate(read_utf8(path).splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SpecError(f"ledger line {number} is not JSON ({exc})") from exc
        if not isinstance(record, dict):
            raise SpecError(f"ledger line {number} is not an object")
        records.append(record)
    return records


def validate_graph(graph: dict) -> list[str]:
    errors: list[str] = []
    module_ids = []
    for row in graph["modules"]:
        module_ids.append(row["id"])
        if not ID_RE.match(row["id"]) or not row["id"].startswith("MOD-"):
            errors.append(f"bad module id {row['id']}")
        if row["status"] not in MODULE_STATUS:
            errors.append(f"{row['id']} has status {row['status']}")
        if "|" in row["name"] or "|" in row["spec_file"]:
            errors.append(f"{row['id']} contains a pipe")
        if module_filename(row["spec_file"]) is None:
            errors.append(f"{row['id']} spec file must stay in modules/")
    if len(module_ids) != len(set(module_ids)):
        errors.append("duplicate module id")
    spec_files = [row["spec_file"] for row in graph["modules"]]
    if len(spec_files) != len(set(spec_files)):
        errors.append("two modules share a spec file")
    known = set(module_ids)
    dropped = {row["id"] for row in graph["modules"] if row["status"] == "dropped"}
    listed: set[str] = set()
    for row in graph["modules"]:
        if row["status"] == "dropped" or row["blocks"] == "none":
            continue
        for dep in row["blocks"].split(","):
            if dep == row["id"]:
                errors.append(f"{row['id']} blocks itself")
            elif dep not in known:
                errors.append(f"{row['id']} blocks unknown id {dep}")
            elif dep in dropped:
                errors.append(f"{row['id']} lists dropped module {dep}")
            else:
                listed.add(dep)
    for row in graph["modules"]:
        if row["status"] == "blocked" and row["id"] not in listed:
            errors.append(f"{row['id']} is blocked but no row lists it in blocks")
    active = known - dropped
    edges = {
        row["id"]: [
            dep for dep in row["blocks"].split(",")
            if dep in active and dep != row["id"]
        ]
        for row in graph["modules"]
        if row["id"] in active
    }
    indegree = {module_id: 0 for module_id in active}
    for targets in edges.values():
        for target in targets:
            indegree[target] += 1
    ready = [module_id for module_id, count in indegree.items() if count == 0]
    while ready:
        for target in edges[ready.pop()]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    if any(indegree.values()):
        errors.append("module dependency cycle")
    task_ids = []
    for row in graph["tasks"]:
        task_ids.append(row["id"])
        if not ID_RE.match(row["id"]) or not row["id"].startswith("TSK-"):
            errors.append(f"bad task id {row['id']}")
        if row["mod"] not in known:
            errors.append(f"{row['id']} points at unknown module {row['mod']}")
        if row["status"] not in TASK_STATUS:
            errors.append(f"{row['id']} has status {row['status']}")
        if row["priority"] not in PRIORITIES:
            errors.append(f"{row['id']} has priority {row['priority']}")
        if row["status"] == "blocked":
            match = re.match(r"^([A-Z]+-\d+):", row["summary"])
            if not match:
                errors.append(f"{row['id']} is blocked but summary does not start with a module id")
            elif match.group(1) not in known:
                errors.append(f"{row['id']} is blocked by unknown id {match.group(1)}")
            elif match.group(1) in dropped:
                errors.append(f"{row['id']} is blocked by dropped module {match.group(1)}")
    if len(task_ids) != len(set(task_ids)):
        errors.append("duplicate task id")
    return errors


def has_heading(text: str, heading: str) -> bool:
    return any(line.strip() == heading for line in text.splitlines())


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise SpecError("module file is missing frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise SpecError("module frontmatter does not close")
    raw = text[4:end]
    body = text[end + 5 :]
    data: dict = {"code_paths": []}
    mode = ""
    for line in raw.splitlines():
        if line.startswith("code_paths:"):
            rest = line.split(":", 1)[1].strip()
            data["code_paths"] = []
            mode = "paths" if rest == "" else ""
            if rest not in ("", "[]"):
                raise SpecError("code_paths must be a list or []")
            continue
        if mode == "paths" and line.startswith("  - "):
            data["code_paths"].append(line[4:].strip())
            continue
        mode = ""
        if ":" not in line:
            raise SpecError(f"bad frontmatter line: {line}")
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data, body


def validate_files(root: Path, graph: dict) -> list[str]:
    errors: list[str] = []
    if modules_dir(root).resolve() != spec_dir(root).resolve() / "modules":
        return ["modules directory must stay in the spec store"]
    constitution = constitution_path(root)
    if not constitution.is_file():
        errors.append("CONSTITUTION.md is missing")
    else:
        text = read_utf8(constitution)
        count = len(text.splitlines())
        if count > 100:
            errors.append(f"CONSTITUTION.md has {count} lines")
        if not has_heading(text, "## Invariants") or not has_heading(text, "## Language"):
            errors.append("CONSTITUTION.md is missing Invariants or Language")
    expected: dict[str, str] = {}
    for row in graph["modules"]:
        name = module_filename(row["spec_file"])
        if name is None:
            errors.append(f"{row['id']} spec file must stay in modules/")
            continue
        path = modules_dir(root) / name
        if path.resolve().parent != modules_dir(root).resolve():
            errors.append(f"{row['id']} spec file must stay in modules/")
            continue
        if not path.is_file():
            errors.append(f"{row['id']} spec file is missing: {row['spec_file']}")
            continue
        expected[str(path.resolve())] = row["id"]
        try:
            front, body = parse_frontmatter(read_utf8(path))
        except SpecError as exc:
            errors.append(f"{row['id']} {exc}")
            continue
        if any(key.lower() == "status" for key in front):
            errors.append(f"{row['id']} copies status into the module file")
        if front.get("id") != row["id"]:
            errors.append(f"{row['spec_file']} id is {front.get('id')}")
        if not has_heading(body, "## Contract") or not has_heading(body, "## Acceptance"):
            errors.append(f"{row['id']} is missing Contract or Acceptance")
        if "last_verified" in front and not real_stamp(front["last_verified"], "%Y-%m-%d", DATE_RE):
            errors.append(f"{row['id']} last_verified is not YYYY-MM-DD")
        for item in front.get("code_paths", []):
            text = str(item)
            if not text.strip():
                errors.append(f"{row['id']} code path is empty")
                continue
            if any(ord(char) < 32 for char in text):
                errors.append(f"{row['id']} code path is not usable")
                continue
            code_path = Path(text)
            if code_path.is_absolute() or ".." in code_path.parts:
                errors.append(f"{row['id']} code path leaves the project: {item}")
        for line in body.splitlines():
            stripped = line.strip()
            if re.match(r"^- \[[ x]\]( |$)", stripped):
                continue
            if re.match(r"^- \[[^\]]+\](?:\s|$)", stripped):
                errors.append(f"{row['id']} has a bad checkbox: {stripped}")
    if modules_dir(root).is_dir():
        for path in sorted(modules_dir(root).glob("*.md")):
            if str(path.resolve()) not in expected:
                errors.append(f"module file is not in the graph: {path.name}")
    try:
        records = ledger_records(root)
    except SpecError as exc:
        return errors + [str(exc)]
    module_ids = {row["id"] for row in graph["modules"]}
    task_ids = {row["id"] for row in graph["tasks"]}
    for number, record in enumerate(records, 1):
        for key in ("ts", "op", "id"):
            if key not in record:
                errors.append(f"ledger line {number} missing {key}")
        if record.get("op") not in LEDGER_OPS:
            errors.append(f"ledger line {number} has op {record.get('op')}")
        op = record.get("op")
        if "id" in record:
            rid = record["id"]
            if op == "DROP_MODULE" and rid not in module_ids:
                errors.append(f"ledger line {number} names unknown module {rid}")
            if op == "DROP_TASK" and rid not in task_ids:
                errors.append(f"ledger line {number} names unknown task {rid}")
            if op == "DECISION" and rid != "ROOT" and rid not in module_ids:
                errors.append(f"ledger line {number} names unknown module {rid}")
            if op == "CHANGE_CONTRACT" and rid not in module_ids:
                errors.append(f"ledger line {number} names unknown module {rid}")
        if "ts" in record and not real_stamp(str(record["ts"]), "%Y-%m-%dT%H:%M:%SZ", TS_RE):
            errors.append(f"ledger line {number} has a bad timestamp")
        if record.get("op") in {"DROP_MODULE", "DROP_TASK", "DECISION", "CHANGE_CONTRACT"}:
            if "why" not in record:
                errors.append(f"ledger line {number} missing why")
        if record.get("op") == "DECISION" and "decision" not in record:
            errors.append(f"ledger line {number} missing decision")
        if record.get("op") == "CHANGE_CONTRACT" and "summary" not in record:
            errors.append(f"ledger line {number} missing summary")
    return errors


def validate_all(root: Path) -> list[str]:
    if not spec_dir(root).is_dir():
        return ["no spec store"]
    if spec_dir(root).resolve().parent != root.resolve():
        return ["spec store must stay in the project root"]
    for path in (graph_path(root), constitution_path(root), ledger_path(root)):
        if path.resolve().parent != spec_dir(root).resolve():
            return [f"{path.name} must stay in the spec store"]
    try:
        graph = load_graph(root)
    except SpecError as exc:
        return [str(exc)]
    return validate_graph(graph) + validate_files(root, graph)


def commit(root: Path, graph: dict, new_files: list[tuple[Path, str]], record: dict | None) -> None:
    errors = validate_graph(graph)
    if errors:
        raise SpecError(errors[0])
    graph_file = graph_path(root)
    previous_graph = read_utf8(graph_file) if graph_file.is_file() else None
    ledger_file = ledger_path(root)
    previous_ledger = read_utf8(ledger_file) if ledger_file.is_file() else None
    created: list[Path] = []
    try:
        for path, content in new_files:
            if path.exists():
                raise SpecError(f"file already exists: {path.relative_to(spec_dir(root))}")
            atomic_write(path, content)
            created.append(path)
        atomic_write(graph_file, render_graph(graph))
        if record:
            append_ledger(root, record)
        problems = validate_files(root, graph)
        if problems:
            raise SpecError(problems[0])
    except Exception:
        if previous_graph is None:
            graph_file.unlink(missing_ok=True)
        else:
            atomic_write(graph_file, previous_graph)
        if previous_ledger is None:
            ledger_file.unlink(missing_ok=True)
        else:
            atomic_write(ledger_file, previous_ledger)
        for path in created:
            path.unlink(missing_ok=True)
        raise


def require_store(root: Path) -> dict:
    errors = validate_all(root)
    if errors:
        raise SpecError(errors[0])
    return load_graph(root)


def find_row(rows: list[dict], row_id: str) -> dict:
    for row in rows:
        if row["id"] == row_id:
            return row
    raise SpecError(f"unknown id {row_id}")


def module_stub(module_id: str, title: str) -> str:
    return (
        f"---\n"
        f"id: {module_id}\n"
        f"code_paths: []\n"
        f"---\n"
        f"\n"
        f"# {title}\n"
        f"\n"
        f"## Contract\n"
        f"\n"
        f"- State the behavior this module must provide.\n"
        f"\n"
        f"## Acceptance\n"
        f"\n"
        f"- [ ] Name the check that proves this module.\n"
    )


def constitution_stub(project: str) -> str:
    return (
        f"# {project}\n"
        f"\n"
        f"One or two sentences on what this project is.\n"
        f"\n"
        f"## Invariants\n"
        f"\n"
        f"## Language\n"
    )


def cmd_init(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    if not root.is_dir():
        raise SpecError("project root is not a directory")
    target = spec_dir(root)
    if target.exists():
        raise SpecError("spec store already exists")
    project = cell(args.project, "project")
    graph = {"project": project, "version": "0", "modules": [], "tasks": []}
    try:
        target.mkdir()
        modules_dir(root).mkdir()
        atomic_write(constitution_path(root), constitution_stub(project))
        atomic_write(graph_path(root), render_graph(graph))
    except Exception:
        if target.is_dir():
            shutil.rmtree(target)
        raise
    ok("OK init")


def cmd_boot(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    errors = validate_all(root)
    if errors:
        for item in errors:
            print(f"ERR: {item}", file=sys.stderr)
        raise SystemExit(1)
    graph = load_graph(root)
    print(read_utf8(constitution_path(root)).rstrip())
    print("\n# modules")
    if not graph["modules"]:
        print("(none)")
    for row in graph["modules"]:
        print(
            f"{row['id']} | {row['name']} | {row['status']} | {row['spec_file']} | blocks={row['blocks']}"
        )
    print("\n# tasks")
    if not graph["tasks"]:
        print("(none)")
    for row in graph["tasks"]:
        print(f"{row['id']} | {row['mod']} | {row['status']} | {row['priority']} | {row['summary']}")
    print("\n# ledger")
    records = ledger_records(root)
    if not records:
        print("(none)")
    for record in records[-5:]:
        print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))


def cmd_validate(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    errors = validate_all(root)
    if errors:
        for item in errors:
            print(f"ERR: {item}", file=sys.stderr)
        raise SystemExit(1)
    ok("STATUS: OK")


def cmd_add_module(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    name = cell(args.name, "name")
    slug = slugify(args.slug or name)
    module_id = next_id("MOD", graph["modules"], 2)
    relative = f"modules/{slug}.md"
    path = spec_dir(root) / relative
    graph["modules"].append(
        {
            "id": module_id,
            "name": name,
            "status": "planned",
            "spec_file": relative,
            "blocks": "none",
        }
    )
    commit(root, graph, [(path, module_stub(module_id, name))], None)
    ok(f"OK add-module {module_id} {relative}")


def cmd_add_task(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    module = find_row(graph["modules"], args.mod)
    if module["status"] == "dropped":
        raise SpecError(f"{module['id']} is dropped")
    summary = cell(args.summary, "summary")
    if args.priority not in PRIORITIES:
        raise SpecError(f"priority must be one of {', '.join(sorted(PRIORITIES))}")
    task_id = next_id("TSK", graph["tasks"], 3)
    graph["tasks"].append(
        {
            "id": task_id,
            "mod": args.mod,
            "status": "planned",
            "priority": args.priority,
            "summary": summary,
        }
    )
    commit(root, graph, [], None)
    ok(f"OK add-task {task_id}")


def _strip_block(graph: dict, blocked_id: str) -> None:
    for row in graph["modules"]:
        if row["blocks"] == "none":
            continue
        kept = [item for item in row["blocks"].split(",") if item != blocked_id]
        row["blocks"] = ",".join(kept) if kept else "none"


def _add_block(blocker: dict, blocked_id: str) -> None:
    current = [] if blocker["blocks"] == "none" else blocker["blocks"].split(",")
    if blocked_id not in current:
        current.append(blocked_id)
    blocker["blocks"] = ",".join(current)


def cmd_set_module(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    row = find_row(graph["modules"], args.id)
    if row["status"] == "dropped":
        raise SpecError(f"{row['id']} is dropped")
    if args.status is None and not args.name:
        raise SpecError("set-module needs --status or --name")
    if args.name:
        row["name"] = cell(args.name, "name")
    if args.blocked_by and args.status != "blocked":
        raise SpecError("--blocked-by is only for status blocked")
    if args.status is not None:
        if args.status == "dropped":
            raise SpecError("use drop-module to drop a module")
        if args.status not in MODULE_STATUS:
            allowed = ", ".join(sorted(MODULE_STATUS - {"dropped"}))
            raise SpecError(f"status must be one of {allowed}")
        if args.status == "blocked":
            if not args.blocked_by:
                raise SpecError("blocked status needs --blocked-by")
            blocker = find_row(graph["modules"], args.blocked_by)
            if blocker["id"] == row["id"]:
                raise SpecError("a module cannot block itself")
            if blocker["status"] == "dropped":
                raise SpecError(f"{blocker['id']} is dropped")
            _strip_block(graph, row["id"])
            _add_block(blocker, row["id"])
        elif row["status"] == "blocked":
            _strip_block(graph, row["id"])
        row["status"] = args.status
    commit(root, graph, [], None)
    ok(f"OK set-module {row['id']} {row['status']}")


def cmd_set_task(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    row = find_row(graph["tasks"], args.id)
    if row["status"] == "dropped":
        raise SpecError(f"{row['id']} is dropped")
    if args.status is None and args.summary is None and args.priority is None:
        raise SpecError("set-task needs --status, --summary, or --priority")
    if args.summary is not None:
        row["summary"] = cell(args.summary, "summary")
    if args.priority is not None:
        if args.priority not in PRIORITIES:
            raise SpecError(f"priority must be one of {', '.join(sorted(PRIORITIES))}")
        row["priority"] = args.priority
    status = args.status if args.status is not None else row["status"]
    if args.blocked_by and status != "blocked":
        raise SpecError("--blocked-by is only for status blocked")
    if args.status == "dropped":
        raise SpecError("use drop-task to drop a task")
    if args.status is not None and args.status not in TASK_STATUS:
        allowed = ", ".join(sorted(TASK_STATUS - {"dropped"}))
        raise SpecError(f"status must be one of {allowed}")
    if status == "blocked":
        if args.blocked_by:
            blocker = find_row(graph["modules"], args.blocked_by)
            if blocker["status"] == "dropped":
                raise SpecError(f"{blocker['id']} is dropped")
            prefix = f"{args.blocked_by}: "
            summary = re.sub(r"^[A-Z]+-\d+:\s*", "", row["summary"])
            row["summary"] = cell(prefix + summary, "summary")
        elif row["status"] != "blocked":
            raise SpecError("blocked status needs --blocked-by")
        elif not re.match(r"^[A-Z]+-\d+:", row["summary"]):
            raise SpecError("blocked summary must start with a module id, or pass --blocked-by")
    elif row["status"] == "blocked" and args.summary is None:
        row["summary"] = cell(re.sub(r"^[A-Z]+-\d+:\s*", "", row["summary"]), "summary")
    if args.status is not None:
        row["status"] = args.status
    commit(root, graph, [], None)
    ok(f"OK set-task {row['id']} {row['status']}")


def cmd_set_blocks(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    row = find_row(graph["modules"], args.id)
    if row["status"] == "dropped":
        raise SpecError(f"{row['id']} is dropped")
    if args.blocks == "none":
        row["blocks"] = "none"
    else:
        deps = [item.strip() for item in args.blocks.split(",") if item.strip()]
        if not deps:
            raise SpecError("blocks is empty")
        for dep in deps:
            if dep == row["id"]:
                raise SpecError("a module cannot block itself")
            find_row(graph["modules"], dep)
        row["blocks"] = ",".join(deps)
    commit(root, graph, [], None)
    ok(f"OK set-blocks {row['id']} {row['blocks']}")


def cmd_drop(args: argparse.Namespace, kind: str) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    why = cell(args.why, "why")
    if kind == "module":
        row = find_row(graph["modules"], args.id)
        op = "DROP_MODULE"
    else:
        row = find_row(graph["tasks"], args.id)
        op = "DROP_TASK"
    if row["status"] == "dropped":
        raise SpecError(f"{row['id']} is already dropped")
    if kind == "module":
        blocked_tasks = [
            task["id"] for task in graph["tasks"]
            if task["status"] == "blocked" and task["summary"].startswith(f"{row['id']}:")
        ]
        if row["blocks"] != "none" or blocked_tasks:
            raise SpecError(f"{row['id']} still blocks work; remove or reassign its dependencies")
        _strip_block(graph, row["id"])
    row["status"] = "dropped"
    record = {"ts": args.ts or utc_now(), "op": op, "id": row["id"], "why": why}
    commit(root, graph, [], record)
    ok(f"OK {op} {row['id']}")


def cmd_decide(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    decision_id = cell(args.id, "id")
    if decision_id != "ROOT":
        find_row(graph["modules"], decision_id)
    record = {
        "ts": args.ts or utc_now(),
        "op": "DECISION",
        "id": decision_id,
        "decision": cell(args.decision, "decision"),
        "why": cell(args.why, "why"),
    }
    append_only(root, record)
    ok(f"OK DECISION {record['id']}")


def cmd_change(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    graph = require_store(root)
    find_row(graph["modules"], args.id)
    record = {
        "ts": args.ts or utc_now(),
        "op": "CHANGE_CONTRACT",
        "id": args.id,
        "summary": cell(args.summary, "summary"),
        "why": cell(args.why, "why"),
    }
    append_only(root, record)
    ok(f"OK CHANGE_CONTRACT {args.id}")


def append_only(root: Path, record: dict) -> None:
    """Append a ledger line without rewriting the graph. Validate after."""
    ledger_file = ledger_path(root)
    previous = read_utf8(ledger_file) if ledger_file.is_file() else None
    try:
        append_ledger(root, record)
        problems = validate_all(root)
        if problems:
            raise SpecError(problems[0])
    except Exception:
        if previous is None:
            ledger_file.unlink(missing_ok=True)
        else:
            atomic_write(ledger_file, previous)
        raise


def cmd_log(args: argparse.Namespace) -> None:
    root = Path(args.root).resolve()
    if not spec_dir(root).is_dir():
        raise SpecError("no spec store")
    if spec_dir(root).resolve().parent != root:
        raise SpecError("spec store must stay in the project root")
    if ledger_path(root).resolve().parent != spec_dir(root).resolve():
        raise SpecError("ledger.jsonl must stay in the spec store")
    matched = []
    for record in ledger_records(root):
        if args.id and record.get("id") != args.id:
            continue
        matched.append(record)
    if args.id:
        rows = matched
    else:
        rows = matched[-5:]
    if not rows:
        ok("OK no lines")
        return
    for record in rows:
        print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=".", help="Project root. Default is the current directory.")
    parser = argparse.ArgumentParser(description="Maintain a ship-it .spec store.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str) -> argparse.ArgumentParser:
        return sub.add_parser(name, parents=[common])

    add("init").add_argument("--project", required=True)
    add("boot")
    add("validate")

    add_module = add("add-module")
    add_module.add_argument("--name", required=True)
    add_module.add_argument("--slug")

    add_task = add("add-task")
    add_task.add_argument("--mod", required=True)
    add_task.add_argument("--summary", required=True)
    add_task.add_argument("--priority", required=True)

    set_module = add("set-module")
    set_module.add_argument("--id", required=True)
    set_module.add_argument("--status")
    set_module.add_argument("--name")
    set_module.add_argument("--blocked-by")

    set_task = add("set-task")
    set_task.add_argument("--id", required=True)
    set_task.add_argument("--status")
    set_task.add_argument("--summary")
    set_task.add_argument("--priority")
    set_task.add_argument("--blocked-by")

    set_blocks = add("set-blocks")
    set_blocks.add_argument("--id", required=True)
    set_blocks.add_argument("--blocks", required=True)

    for name in ("drop-module", "drop-task"):
        drop = add(name)
        drop.add_argument("--id", required=True)
        drop.add_argument("--why", required=True)
        drop.add_argument("--ts", help=argparse.SUPPRESS)

    decide = add("decide")
    decide.add_argument("--id", required=True)
    decide.add_argument("--decision", required=True)
    decide.add_argument("--why", required=True)
    decide.add_argument("--ts", help=argparse.SUPPRESS)

    change = add("change-contract")
    change.add_argument("--id", required=True)
    change.add_argument("--summary", required=True)
    change.add_argument("--why", required=True)
    change.add_argument("--ts", help=argparse.SUPPRESS)

    log = add("log")
    log.add_argument("--id")
    return parser


def main(argv: list[str] | None = None) -> None:
    apply_environment()
    parser = build_parser()
    args = parser.parse_args(argv)
    # Pass --root after the command name. It lives on each subparser.
    commands = {
        "init": cmd_init,
        "boot": cmd_boot,
        "validate": cmd_validate,
        "add-module": cmd_add_module,
        "add-task": cmd_add_task,
        "set-module": cmd_set_module,
        "set-task": cmd_set_task,
        "set-blocks": cmd_set_blocks,
        "drop-module": lambda item: cmd_drop(item, "module"),
        "drop-task": lambda item: cmd_drop(item, "task"),
        "decide": cmd_decide,
        "change-contract": cmd_change,
        "log": cmd_log,
    }
    try:
        commands[args.command](args)
    except SpecError as exc:
        fail(str(exc))


if __name__ == "__main__":
    main()
