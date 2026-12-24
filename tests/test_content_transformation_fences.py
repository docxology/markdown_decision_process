"""Content transformations must not rewrite Markdown inside fenced code blocks."""

import pytest

from mdp.document import Document
from mdp.transformations import (
    LinkFormatTransformation,
    ListFormatTransformation,
    TableFormatTransformation,
    TextStyleTransformation,
)

FENCED_BLOCKS = [
    "```markdown\n"
    "# heading\n"
    "- item\n"
    "**bold** _italic_\n"
    "[link](https://example.com)\n"
    "| a | b |\n"
    "| --- | --- |\n"
    "| 1 | 2 |\n"
    "```",
    "~~~markdown\n"
    "- item\n"
    "**bold** _italic_\n"
    "[link](https://example.com)\n"
    "| a | b |\n"
    "| --- | --- |\n"
    "~~~",
]


def _apply(transform, content, tmp_path):
    output_path = tmp_path / "out.md"
    transform.apply(Document(content=content), output_path)
    return output_path.read_text(encoding="utf-8")


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_unordered_to_ordered_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n- outside\n"

    result = _apply(ListFormatTransformation(target_type="ordered"), content, tmp_path)

    assert fence in result
    assert "1. outside" in result


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_bullet_style_change_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n- outside\n"

    result = _apply(
        ListFormatTransformation(target_type="unordered", bullet_style="*"),
        content,
        tmp_path,
    )

    assert fence in result
    assert "* outside" in result


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_text_style_change_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n__outside__\n"

    result = _apply(
        TextStyleTransformation(bold_style="**", italic_style="*"),
        content,
        tmp_path,
    )

    assert fence in result
    assert "**outside**" in result


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_inline_to_reference_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n[outside](https://example.org)\n"

    result = _apply(LinkFormatTransformation(style="reference"), content, tmp_path)

    assert fence in result
    assert "[outside][1]" in result
    assert "[1]: https://example.org" in result


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_reference_to_inline_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n[outside][1]\n\n[1]: https://example.org\n"

    result = _apply(LinkFormatTransformation(style="inline"), content, tmp_path)

    assert fence in result
    assert "[outside](https://example.org)" in result
    assert "[1]: https://example.org" not in result


@pytest.mark.parametrize("fence", FENCED_BLOCKS)
def test_table_alignment_preserves_fenced_code(fence, tmp_path):
    content = f"{fence}\n\n| H | I |\n| --- | --- |\n| a | b |\n"

    result = _apply(TableFormatTransformation(alignment="center"), content, tmp_path)

    assert fence in result
    assert "|:----------:|:----------:|" in result
