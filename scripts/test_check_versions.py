"""Tests for check_versions.py.

Each test copies the six manifests into a temporary directory and edits
the copies; the repository's own files are never modified.

Run: python3 -m unittest discover scripts
"""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check_versions

REPO = Path(__file__).resolve().parent.parent
MARKETPLACE = ".claude-plugin/marketplace.json"
VERSION = "2.0.0"


class CheckVersionsTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for file, _ in check_versions.FIELDS:
            (self.root / file).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / file, self.root / file)
        # Start every copy at the same known version, whatever the repo is on.
        for file, _ in check_versions.FIELDS:
            data = self.load(file)
            if file == MARKETPLACE:
                for plugin in data["plugins"]:
                    if plugin["name"] == "mentionbird":
                        plugin["version"] = VERSION
            else:
                data["version"] = VERSION
            self.save(file, data)

    def load(self, file: str) -> dict:
        return json.loads((self.root / file).read_text(encoding="utf-8"))

    def save(self, file: str, data: dict) -> None:
        (self.root / file).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def set_plugins(self, plugins: list) -> None:
        data = self.load(MARKETPLACE)
        data["plugins"] = plugins
        self.save(MARKETPLACE, data)

    def mentionbird_entry(self, version: str = VERSION) -> dict:
        (entry,) = [p for p in self.load(MARKETPLACE)["plugins"] if p["name"] == "mentionbird"]
        return {**entry, "version": version}

    @staticmethod
    def other_entry(version: str) -> dict:
        return {"name": "other-plugin", "source": "./plugins/other-plugin", "version": version}

    def run_check(self) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_versions.main(self.root)
        return code, out.getvalue(), err.getvalue()

    def test_all_six_fields_agree(self) -> None:
        code, out, err = self.run_check()
        self.assertEqual(code, 0, err)
        self.assertEqual(out.strip(), f"All 6 version fields are {VERSION}")
        self.assertEqual(err, "")

    def test_other_marketplace_entry_with_a_different_version_is_ignored(self) -> None:
        mentionbird, other = self.mentionbird_entry(), self.other_entry("0.1.0")
        for plugins in ([mentionbird, other], [other, mentionbird]):
            with self.subTest(order=[p["name"] for p in plugins]):
                self.set_plugins(plugins)
                code, _, err = self.run_check()
                self.assertEqual(code, 0, err)

    def test_wrong_mentionbird_version_in_second_place_fails(self) -> None:
        # The first entry carries the expected version, so a check by
        # position would pass; the check by name must not.
        self.set_plugins([self.other_entry(VERSION), self.mentionbird_entry("1.0.0")])
        code, out, err = self.run_check()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("2 different versions found", err)
        self.assertRegex(err, r"\.claude-plugin/marketplace\.json\s+plugins\[name=mentionbird\]\.version\s+1\.0\.0")

    def test_missing_mentionbird_entry_fails(self) -> None:
        self.set_plugins([self.other_entry(VERSION)])
        code, out, err = self.run_check()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("a file or field is missing or unreadable", err)
        self.assertIn('(no plugins entry with name "mentionbird")', err)

    def test_duplicate_mentionbird_entries_fail(self) -> None:
        self.set_plugins([self.mentionbird_entry(), self.mentionbird_entry()])
        code, _, err = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn('(2 plugins entries with name "mentionbird")', err)

    def test_command_line_exit_codes(self) -> None:
        # A copy of the script finds its repository root from its own path,
        # as the real one does, so this runs the unchanged command line
        # against the temporary copies.
        script = self.root / "scripts" / "check_versions.py"
        script.parent.mkdir()
        shutil.copy(REPO / "scripts" / "check_versions.py", script)

        def run() -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, str(script)], capture_output=True, text=True, check=False
            )

        result = run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"All 6 version fields are {VERSION}", result.stdout)

        self.set_plugins([self.other_entry(VERSION)])
        result = run()
        self.assertEqual(result.returncode, 1)
        self.assertIn('no plugins entry with name "mentionbird"', result.stderr)


if __name__ == "__main__":
    unittest.main()
