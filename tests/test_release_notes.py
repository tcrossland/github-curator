"""Tests for scripts/release_notes.py, which the release workflow runs before it publishes.

Each test builds a small repo layout in a temporary folder: plugin.json, marketplace.json
and a changelog. Run: python3 -m unittest discover tests
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("release_notes", ROOT / "scripts" / "release_notes.py")
release_notes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release_notes)

CHANGELOG = """# Changelog

Intro.

## Unreleased

- Not yet.

## 1.2.0 (2026-11-29)

- A new mode.
- A fix.

## 1.1.0 (2026-11-20)

- Older.
"""


def layout(root, version="1.2.0", ref="v1.2.0", changelog=CHANGELOG):
    (root / ".claude-plugin").mkdir()
    (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "p", "version": version}))
    (root / ".claude-plugin" / "marketplace.json").write_text(json.dumps(
        {"plugins": [{"name": "p", "source": {"source": "github", "repo": "o/p", "ref": ref}}]}))
    (root / "CHANGELOG.md").write_text(changelog)
    return root


class ReleaseNotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_the_notes_are_the_version_s_entry_alone(self):
        self.assertEqual(release_notes.notes("v1.2.0", layout(self.root)), "- A new mode.\n- A fix.\n")

    def test_the_last_entry_in_the_file_is_read_to_the_end(self):
        self.assertEqual(release_notes.notes("v1.1.0", layout(self.root, "1.1.0", "v1.1.0")), "- Older.\n")

    def test_a_version_the_manifest_doesn_t_have_is_refused(self):
        with self.assertRaisesRegex(ValueError, "plugin.json's version is '1.1.0'"):
            release_notes.notes("v1.2.0", layout(self.root, version="1.1.0"))

    def test_a_marketplace_ref_left_behind_is_refused(self):
        with self.assertRaisesRegex(ValueError, "marketplace.json's ref"):
            release_notes.notes("v1.2.0", layout(self.root, ref="v1.1.0"))

    def test_a_version_still_under_unreleased_is_refused(self):
        log = CHANGELOG.replace("## 1.2.0 (2026-11-29)\n\n- A new mode.\n- A fix.\n\n", "")
        with self.assertRaisesRegex(ValueError, "no entry headed"):
            release_notes.notes("v1.2.0", layout(self.root, changelog=log))

    def test_a_tag_that_isn_t_a_version_is_refused(self):
        for tag in ["1.2.0", "v1.2", "v1.2.0-rc.1", "latest"]:
            with self.assertRaisesRegex(ValueError, "isn't a release tag"):
                release_notes.notes(tag, layout(Path(tempfile.mkdtemp(dir=self.root))))

    def test_the_repo_s_own_files_agree_with_each_other(self):
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
        if f"## {version} (" not in (ROOT / "CHANGELOG.md").read_text():
            self.skipTest("the version in plugin.json has no changelog entry yet")
        self.assertTrue(release_notes.notes(f"v{version}").strip())


if __name__ == "__main__":
    unittest.main()
