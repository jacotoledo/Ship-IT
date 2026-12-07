import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "spec.py"


class SpecCLITest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ship it café ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.run_spec("init", "--project", "Test project")

    def run_spec(self, command, *args, succeeds=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--root", str(self.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=self.root,
            check=False,
        )
        if succeeds:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("ERR:", result.stderr)
        return result

    def add_module(self, name="Orders"):
        return self.run_spec("add-module", "--name", name)

    def add_task(self, summary="Check order"):
        return self.run_spec(
            "add-task", "--mod", "MOD-01", "--summary", summary, "--priority", "P1"
        )

    def snapshot(self):
        directory = self.root / ".spec"
        return {
            str(path.relative_to(directory)): path.read_bytes()
            for path in directory.rglob("*")
            if path.is_file()
        }

    def make_junction(self, link, target):
        shell = shutil.which("cmd.exe")
        if shell is None:
            self.skipTest("cmd.exe is unavailable")
        result = subprocess.run(
            [shell, "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True,
            check=False,
        )
        if result.returncode:
            self.skipTest("cannot create a directory junction")

    def test_init_boot_validate_and_reinitialization(self):
        self.assertIn("Test project", self.run_spec("boot").stdout)
        self.assertIn("STATUS: OK", self.run_spec("validate").stdout)
        before = self.snapshot()
        self.run_spec("init", "--project", "Other", succeeds=False)
        self.assertEqual(self.snapshot(), before)

    def test_module_and_task_lifecycle(self):
        self.add_module()
        self.add_module("Payments")
        self.add_task("Keep Unicode café")
        self.run_spec("set-module", "--id", "MOD-01", "--status", "blocked", "--blocked-by", "MOD-02")
        self.run_spec("set-task", "--id", "TSK-001", "--status", "blocked", "--blocked-by", "MOD-02")
        blocked = self.run_spec("boot").stdout
        self.assertIn("MOD-02: Keep Unicode café", blocked)
        self.run_spec("set-module", "--id", "MOD-01", "--status", "in_progress")
        self.run_spec("set-task", "--id", "TSK-001", "--status", "done")
        self.run_spec("set-module", "--id", "MOD-01", "--status", "verified")
        self.assertIn("TSK-001 | MOD-01 | done | P1 | Keep Unicode café", self.run_spec("boot").stdout)
        self.run_spec("validate")

    def test_rename_reprioritize_and_set_blocks(self):
        self.add_module()
        self.add_module("Payments")
        self.add_task()
        self.run_spec("set-module", "--id", "MOD-01", "--name", "Order processing")
        self.run_spec("set-task", "--id", "TSK-001", "--summary", "Updated", "--priority", "P0")
        self.run_spec("set-blocks", "--id", "MOD-02", "--blocks", "MOD-01")
        output = self.run_spec("boot").stdout
        self.assertIn("Order processing", output)
        self.assertIn("TSK-001 | MOD-01 | planned | P0 | Updated", output)
        self.assertIn("blocks=MOD-01", output)

    def test_decisions_changes_and_drops_have_ledger_entries(self):
        self.add_module()
        self.add_task()
        self.run_spec("decide", "--id", "ROOT", "--decision", "Use café", "--why", "Accepted")
        self.run_spec("change-contract", "--id", "MOD-01", "--summary", "Add constraint", "--why", "Requested")
        self.run_spec("drop-task", "--id", "TSK-001", "--why", "Out of scope")
        self.run_spec("drop-module", "--id", "MOD-01", "--why", "Out of scope")
        records = [json.loads(line) for line in self.run_spec("log").stdout.splitlines()]
        self.assertEqual(
            [record["op"] for record in records],
            ["DECISION", "CHANGE_CONTRACT", "DROP_TASK", "DROP_MODULE"],
        )
        self.assertEqual(records[0]["decision"], "Use café")
        self.assertEqual(len(self.run_spec("log", "--id", "MOD-01").stdout.splitlines()), 2)

    def test_invalid_inputs_leave_store_unchanged(self):
        self.add_module()
        before = self.snapshot()
        cases = [
            ("add-module", "--name", "Orders"),
            ("add-task", "--mod", "MOD-99", "--summary", "x", "--priority", "P1"),
            ("add-task", "--mod", "MOD-01", "--summary", "x", "--priority", "P9"),
            ("add-task", "--mod", "MOD-01", "--summary", "one|two", "--priority", "P1"),
            ("set-module", "--id", "MOD-01", "--status", "blocked", "--blocked-by", "MOD-01"),
        ]
        for case in cases:
            with self.subTest(case=case):
                self.run_spec(*case, succeeds=False)
                self.assertEqual(self.snapshot(), before)

    def test_invalid_ledger_record_is_rolled_back(self):
        self.add_module()
        before = self.snapshot()
        self.run_spec(
            "decide", "--id", "ROOT", "--decision", "Choice", "--why", "Reason",
            "--ts", "not-a-timestamp", succeeds=False,
        )
        self.assertEqual(self.snapshot(), before)

    def test_invalid_store_cannot_be_mutated(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        path.write_text("invalid", encoding="utf-8")
        before = self.snapshot()
        self.run_spec("add-module", "--name", "Unexpected", succeeds=False)
        self.assertEqual(self.snapshot(), before)

    def test_dependency_cycle_is_rejected_without_writing(self):
        self.add_module()
        self.add_module("Payments")
        self.run_spec("set-blocks", "--id", "MOD-01", "--blocks", "MOD-02")
        before = self.snapshot()
        self.run_spec("set-blocks", "--id", "MOD-02", "--blocks", "MOD-01", succeeds=False)
        self.assertEqual(self.snapshot(), before)

    def test_module_cannot_be_dropped_while_blocking_work(self):
        self.add_module()
        self.add_module("Payments")
        self.add_task()
        self.run_spec("set-module", "--id", "MOD-02", "--status", "blocked", "--blocked-by", "MOD-01")
        before = self.snapshot()
        self.run_spec("drop-module", "--id", "MOD-01", "--why", "No longer needed", succeeds=False)
        self.assertEqual(self.snapshot(), before)
        self.run_spec("set-module", "--id", "MOD-02", "--status", "in_progress")
        self.run_spec("set-task", "--id", "TSK-001", "--status", "blocked", "--blocked-by", "MOD-02")
        before = self.snapshot()
        self.run_spec("drop-module", "--id", "MOD-02", "--why", "No longer needed", succeeds=False)
        self.assertEqual(self.snapshot(), before)
        self.run_spec("set-task", "--id", "TSK-001", "--status", "active")
        self.run_spec("set-blocks", "--id", "MOD-02", "--blocks", "MOD-01")
        before = self.snapshot()
        self.run_spec("drop-module", "--id", "MOD-02", "--why", "No longer needed", succeeds=False)
        self.assertEqual(self.snapshot(), before)
        self.run_spec("set-blocks", "--id", "MOD-02", "--blocks", "none")
        self.run_spec("drop-module", "--id", "MOD-02", "--why", "No longer needed")
        self.run_spec("validate")

    def test_validate_rejects_task_blocked_by_dropped_module(self):
        self.add_module()
        self.add_module("Payments")
        self.add_task()
        self.run_spec("set-task", "--id", "TSK-001", "--status", "blocked", "--blocked-by", "MOD-02")
        graph = self.root / ".spec" / "GRAPH.toon"
        graph.write_text(
            graph.read_text(encoding="utf-8").replace(
                "MOD-02|Payments|planned|", "MOD-02|Payments|dropped|"
            ),
            encoding="utf-8",
        )
        self.assertIn("blocked by dropped module", self.run_spec("validate", succeeds=False).stderr)

    def test_normal_markdown_links_are_not_checkboxes(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        with path.open("a", encoding="utf-8") as file:
            file.write("\n- [Documentation](https://example.com)\n")
        self.run_spec("validate")

    def test_invalid_checkbox_is_rejected(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        with path.open("a", encoding="utf-8") as file:
            file.write("\n- [z] Invalid checkbox\n")
        self.assertIn("bad checkbox", self.run_spec("validate", succeeds=False).stderr)

    def test_rejects_missing_module_and_invalid_frontmatter(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("id: MOD-01", "id: MOD-99"), encoding="utf-8")
        self.run_spec("validate", succeeds=False)
        path.unlink()
        self.run_spec("validate", succeeds=False)

    def test_code_path_traversal_is_rejected(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("code_paths: []", "code_paths:\n  - ../outside"), encoding="utf-8")
        self.assertIn("leaves the project", self.run_spec("validate", succeeds=False).stderr)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_module_symlink_outside_store_is_rejected(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        outside = self.root / "outside.md"
        outside.write_bytes(path.read_bytes())
        path.unlink()
        try:
            path.symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"cannot create symlink: {exc}")
        self.run_spec("validate", succeeds=False)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_core_file_symlinks_outside_store_are_rejected(self):
        directory = self.root / ".spec"
        for name in ("GRAPH.toon", "CONSTITUTION.md", "ledger.jsonl"):
            with self.subTest(name=name):
                path = directory / name
                original = path.read_bytes() if path.exists() else None
                outside = self.root / f"outside-{name}"
                outside.write_bytes(original or b"")
                path.unlink(missing_ok=True)
                try:
                    try:
                        path.symlink_to(outside)
                    except OSError as exc:
                        self.skipTest(f"cannot create symlink: {exc}")
                    self.run_spec("validate", succeeds=False)
                    if name == "ledger.jsonl":
                        self.run_spec("log", succeeds=False)
                    before = outside.read_bytes()
                    self.run_spec("decide", "--id", "ROOT", "--decision", "x", "--why", "y", succeeds=False)
                    self.assertEqual(outside.read_bytes(), before)
                finally:
                    path.unlink(missing_ok=True)
                    if original is not None:
                        path.write_bytes(original)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks are unavailable")
    def test_predictable_temporary_symlink_does_not_modify_outside_file(self):
        outside = self.root / "outside.txt"
        outside.write_text("unchanged", encoding="utf-8")
        temp_path = self.root / ".spec" / "GRAPH.toon.tmp"
        try:
            temp_path.symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"cannot create symlink: {exc}")
        self.add_module()
        self.assertEqual(outside.read_text(encoding="utf-8"), "unchanged")

    @unittest.skipUnless(sys.platform == "win32", "Windows junction test")
    def test_module_directory_junction_outside_store_is_rejected(self):
        self.add_module()
        directory = self.root / ".spec" / "modules"
        outside = self.root / "outside-modules"
        shutil.move(str(directory), str(outside))
        self.make_junction(directory, outside)
        self.run_spec("validate", succeeds=False)
        before = {path.name: path.read_bytes() for path in outside.iterdir()}
        self.run_spec("add-module", "--name", "Unexpected", succeeds=False)
        self.assertEqual({path.name: path.read_bytes() for path in outside.iterdir()}, before)

    @unittest.skipUnless(sys.platform == "win32", "Windows junction test")
    def test_spec_junction_outside_project_is_rejected(self):
        outside_temp = tempfile.TemporaryDirectory(prefix="ship it external ")
        self.addCleanup(outside_temp.cleanup)
        outside = Path(outside_temp.name) / "store"
        shutil.move(str(self.root / ".spec"), str(outside))
        self.make_junction(self.root / ".spec", outside)
        self.run_spec("validate", succeeds=False)
        self.run_spec("log", succeeds=False)
        before = (outside / "GRAPH.toon").read_bytes()
        self.run_spec("add-module", "--name", "Unexpected", succeeds=False)
        self.assertEqual((outside / "GRAPH.toon").read_bytes(), before)

    def test_crlf_module_file_is_accepted(self):
        self.add_module()
        path = self.root / ".spec" / "modules" / "orders.md"
        text = path.read_text(encoding="utf-8")
        path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        self.run_spec("validate")


if __name__ == "__main__":
    unittest.main()
