import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def test_installed_package_metadata_and_resources(self):
        with tempfile.TemporaryDirectory(prefix="skill test ") as temp:
            skill = Path(temp) / "ship-it"
            skill.mkdir()
            shutil.copy(ROOT / "SKILL.md", skill)
            shutil.copytree(ROOT / "references", skill / "references")
            shutil.copytree(ROOT / "scripts", skill / "scripts")
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            frontmatter, body = text[4:].split("\n---\n", 1)
            fields = re.findall(r"^([a-z][a-z-]*):", frontmatter, re.MULTILINE)
            self.assertEqual(len(fields), len(set(fields)))
            self.assertTrue(set(fields) <= {"name", "description", "license", "compatibility", "metadata", "allowed-tools"})
            self.assertIn(f"name: {skill.name}\n", frontmatter + "\n")
            match = re.search(r"^description: >\n((?:  .*\n)+)", frontmatter + "\n", re.MULTILINE)
            self.assertIsNotNone(match)
            description = " ".join(line.strip() for line in match.group(1).splitlines())
            self.assertTrue(0 < len(description) <= 1024)
            for name in re.findall(r"`((?:references|scripts)/[^` ]+)`", body):
                self.assertTrue((skill / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
