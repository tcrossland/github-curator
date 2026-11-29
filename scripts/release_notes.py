"""Check a release tag against the repo and print the release's notes.

    python3 -I scripts/release_notes.py vX.Y.Z > notes.md

The tag must be `v` and the version in .claude-plugin/plugin.json, the marketplace's
`ref` must be the tag, and CHANGELOG.md must have an entry headed `## X.Y.Z (DATE)`.
The notes are that entry's text, without its heading. Any mismatch prints the reason
to stderr and exits 1, so the release workflow stops before it publishes anything.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def notes(tag, root=ROOT):
    """The changelog entry for the tag, or raise ValueError saying what doesn't match."""
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        raise ValueError(f"{tag!r} isn't a release tag such as v1.2.3")
    version = tag[1:]
    plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if plugin.get("version") != version:
        raise ValueError(f"plugin.json's version is {plugin.get('version')!r}, not {version!r}")
    market = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    refs = [p.get("source", {}).get("ref") for p in market.get("plugins", [])]
    if refs != [tag]:
        raise ValueError(f"marketplace.json's ref is {refs}, not [{tag!r}]")
    log = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    entry = re.search(rf"^## {re.escape(version)} \(\d{{4}}-\d\d-\d\d\)\n(.*?)(?=^## |\Z)", log, re.S | re.M)
    if not entry or not entry.group(1).strip():
        raise ValueError(f"CHANGELOG.md has no entry headed '## {version} (YYYY-MM-DD)'")
    return entry.group(1).strip() + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: release_notes.py vX.Y.Z")
    try:
        sys.stdout.write(notes(sys.argv[1]))
    except ValueError as e:
        sys.exit(str(e))
