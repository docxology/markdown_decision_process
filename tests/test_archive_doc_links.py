"""Check that relative Markdown links in archived docs resolve to tracked files."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "docs" / "archive"


def test_archive_doc_relative_links_resolve() -> None:
    files = sorted(ARCHIVE.glob("*.md"))
    assert files
    failures: list[str] = []
    for document in files:
        for lineno, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
            for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", line):
                target = match.group(1).strip().split()[0].strip("<>")
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                relative = target.split("#", 1)[0].split("?", 1)[0]
                if not relative:
                    continue
                resolved = (document.parent / relative).resolve()
                if not resolved.is_file():
                    failures.append(f"{document.relative_to(ROOT)}:{lineno} -> {target}")
    assert not failures, failures
