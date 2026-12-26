"""Relative image links in the manuscript resolve to tracked source figures."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "docs" / "manuscript"
IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def test_manuscript_image_links_resolve_to_tracked_files() -> None:
    failures: list[str] = []
    sections = sorted(MANUSCRIPT.glob("[0-9][0-9]_*.md"))
    assert sections
    for section in sections:
        for match in IMAGE_LINK.finditer(section.read_text(encoding="utf-8")):
            target = match.group(1).strip().split()[0].strip("<>")
            if target.startswith(("http://", "https://", "data:")):
                continue
            resolved = (section.parent / target).resolve()
            if not resolved.is_file() or not resolved.is_relative_to(ROOT.resolve()):
                failures.append(f"{section.name}: {target}")
    assert not failures, failures
