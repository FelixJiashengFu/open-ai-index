#!/usr/bin/env python3
"""
Check data/official_installs.json against the registries.

An entry passes when the package's own metadata on PyPI or npm links back to the repository (after
renames listed in "aliases"). Run it after editing the file; it needs network access to pypi.org and
registry.npmjs.org and is not part of CI.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from package_metrics import install_package_name  # noqa: E402


def _get(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "open-ai-index"}), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def linked_repos(cmd: str) -> set[str]:
    """GitHub slugs the package's registry page links to."""
    name = install_package_name(cmd) or ""
    if cmd.startswith(("pip", "uv")):
        info = _get(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json")["info"]
        text = json.dumps([info.get("home_page"), info.get("project_urls"), info.get("download_url")])
    else:
        d = _get(f"https://registry.npmjs.org/{urllib.parse.quote(name, safe='@')}")
        text = json.dumps([d.get("repository"), d.get("homepage"), d.get("bugs")])
    return {f"{a}/{b.removesuffix('.git')}".lower() for a, b in re.findall(r"github\.com[/:]([\w.-]+)/([\w.-]+)", text)}


def main() -> int:
    data = json.loads((ROOT / "data" / "official_installs.json").read_text(encoding="utf-8"))
    bad = 0
    for slug, spec in data.items():
        cmd = spec["cmd"]
        want = {slug.lower(), *(a.lower() for a in spec.get("aliases", []))}
        try:
            got = linked_repos(cmd)
        except Exception as e:  # noqa: BLE001
            got = set()
            print(f"ERROR {slug}: {cmd}: {e}")
        if not (got & want):
            bad += 1
            print(f"UNVERIFIED {slug}: {cmd} -> {sorted(got)[:4]}")
    print(f"{len(data) - bad}/{len(data)} verified")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
