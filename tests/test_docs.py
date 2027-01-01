"""Checks of the Markdown files of the project."""

import re
from urllib.parse import unquote

import pytest

from poetry_mining.paths import ROOT

DOCUMENTS = [
    path
    for folder in (ROOT, ROOT / "docs", ROOT / "reports")
    for path in sorted(folder.glob("*.md") if folder == ROOT else folder.rglob("*.md"))
]
LINK = re.compile(r"\]\(([^)\s#]+)")


def test_documents_are_found():
    assert ROOT / "docs" / "data-dictionary.md" in DOCUMENTS


@pytest.mark.parametrize("path", DOCUMENTS, ids=lambda path: str(path.relative_to(ROOT)))
def test_relative_links_lead_to_a_file(path):
    targets = LINK.findall(path.read_text(encoding="utf-8"))
    relative = [unquote(target) for target in targets if "://" not in target]
    assert [target for target in relative if not (path.parent / target).exists()] == []
