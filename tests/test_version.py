"""The version in .claude-plugin/plugin.json must be the newest entry in CHANGELOG.md.

Claude Code installs a plugin update only when the manifest's version changes, so every change
gets a new version and a changelog entry. This test fails when one is made without the other.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENTRY = re.compile(r"^## (\d+)\.(\d+)\.(\d+) \(\d{4}-\d{2}-\d{2}\)$", re.M)


def changelog_versions():
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    return [tuple(int(n) for n in m) for m in ENTRY.findall(text)]


def test_plugin_version_is_the_newest_changelog_entry():
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    versions = changelog_versions()
    assert versions, "CHANGELOG.md has no entry headed '## X.Y.Z (YYYY-MM-DD)'"
    newest = ".".join(str(n) for n in versions[0])
    assert manifest["version"] == newest, (
        "plugin.json says %s, but the newest CHANGELOG.md entry is %s" % (manifest["version"], newest))


def test_changelog_entries_are_newest_first_and_unique():
    versions = changelog_versions()
    assert all(a > b for a, b in zip(versions, versions[1:])), (
        "CHANGELOG.md entries must be newest first, each version once: %s" % versions)
