import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "env.py"
spec = importlib.util.spec_from_file_location("ship_env", SCRIPT)
ship_env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ship_env)


class EnvironmentTest(unittest.TestCase):
    def test_platform_and_shell_detection(self):
        for platform, expected in (("linux", "linux"), ("darwin", "darwin"), ("win32", "windows")):
            with self.subTest(platform=platform):
                facts = ship_env.build_facts(
                    platform_name=platform,
                    environ={},
                    executable="python",
                    encoding="utf-8",
                    is_tty=False,
                    path_sep="/" if expected != "windows" else "\\",
                    skill_root=ROOT,
                )
                self.assertEqual(facts["SHIP_OS"], expected)
                self.assertEqual(facts["SHIP_CONSOLE"], "pipe")
                self.assertEqual(facts["SHIP_FILE_NEWLINE"], "lf")
                self.assertEqual(facts["SHIP_SHELL"], "cmd.exe" if expected == "windows" else "sh")

    def test_windows_comspec_and_unix_shell(self):
        self.assertEqual(ship_env.shell_name("windows", {"COMSPEC": r"C:\Windows\System32\CMD.EXE"}), "cmd.exe")
        self.assertEqual(ship_env.shell_name("linux", {"SHELL": "/bin/bash"}), "bash")

    def test_command_outputs_one_json_object_from_another_directory(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=ROOT.parent,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        facts = json.loads(result.stdout)
        self.assertEqual(Path(facts["SHIP_SKILL_ROOT"]), ROOT)
        self.assertTrue(Path(facts["SHIP_PYTHON"]).is_file())
        self.assertEqual(facts["SHIP_PATH_SEP"], "\\" if sys.platform == "win32" else "/")


if __name__ == "__main__":
    unittest.main()
