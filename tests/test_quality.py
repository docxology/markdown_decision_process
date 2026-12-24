"""Regression tests for DocumentQuality element inventory metrics."""

from mdp.document import Document
from mdp.quality import DocumentQuality


def test_mixed_document_reports_code_and_structured_density():
    """Code blocks and lists outside headings contribute to density metrics."""
    document = Document(
        content="# Title\n\nA paragraph.\n\n```python\nx = 1\n```\n\n- one\n- two\n"
    )
    metrics = DocumentQuality().analyze_document(document)["information_density"]

    assert metrics["code_density"] > 0
    assert metrics["structured_info_density"] > 0


def test_code_only_document_reports_full_code_density():
    """A fenced code block is counted even when no headings exist."""
    document = Document(content="```python\nx = 1\n```")

    metrics = DocumentQuality().analyze_document(document)["information_density"]

    assert metrics["code_density"] == 1.0


def test_list_only_document_reports_full_structured_density():
    """A list is counted as structured information."""
    document = Document(content="- one\n- two\n")

    metrics = DocumentQuality().analyze_document(document)["information_density"]

    assert metrics["structured_info_density"] == 1.0


def test_table_reports_structured_density():
    """Markdown tables count toward structured information density."""
    document = Document(content="| Name | Value |\n| --- | --- |\n| a | 1 |\n")

    metrics = DocumentQuality().analyze_document(document)["information_density"]

    assert metrics["structured_info_density"] > 0


def test_section_balance_uses_blocks_between_headings():
    """Sections with matching block counts are reported as balanced."""
    document = Document(
        content="# One\n\nFirst paragraph.\n\n# Two\n\nSecond paragraph.\n"
    )

    balance = DocumentQuality().analyze_document(document)["structural_balance"]

    assert balance["section_balance"] == 1.0


def test_hierarchy_validation_checks_nested_headings():
    """Nested headings under a parent heading participate in hierarchy checks."""
    document = Document(content="# Root\n\n## Child\n\n### Deep\n")

    balance = DocumentQuality().analyze_document(document)["structural_balance"]

    assert balance["hierarchy_valid"] is True


def test_hierarchy_validation_detects_skipped_nested_levels():
    """Skipping two levels under a nested heading invalidates the hierarchy."""
    document = Document(content="# Root\n\n## Child\n\n#### Deep\n")

    balance = DocumentQuality().analyze_document(document)["structural_balance"]

    assert balance["hierarchy_valid"] is False
