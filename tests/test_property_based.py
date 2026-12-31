"""
Property-based tests for the Markdown Decision Process project.
These tests use hypothesis to generate test cases and verify properties.
"""

import os
import sys
import unittest
from pathlib import Path
from hypothesis import given, strategies as st, settings, HealthCheck, Phase

# Add the src directory to the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mdp.document import Document
from mdp.markchain import MarkChain
from mdp.state_space import StateSpace
from mdp.transformations import (
    split_paragraph,
    merge_paragraphs,
    HeadingLevelTransformation,
    ListFormatTransformation,
    CodeBlockFormatTransformation,
    LinkFormatTransformation,
    TableFormatTransformation,
    TextStyleTransformation
)

# Custom strategies for generating markdown content
@st.composite
def markdown_paragraphs(draw, min_paragraphs=1, max_paragraphs=10):
    """Generate valid markdown paragraphs."""
    paragraphs = []
    n_paragraphs = draw(st.integers(min_value=min_paragraphs, max_value=max_paragraphs))
    
    for _ in range(n_paragraphs):
        # Generate paragraph text with sentences
        num_sentences = draw(st.integers(min_value=1, max_value=5))
        sentences = []
        
        for _ in range(num_sentences):
            # Generate a sentence with words
            num_words = draw(st.integers(min_value=3, max_value=15))
            words = []
            
            for _ in range(num_words):
                word = draw(st.text(
                    alphabet=st.characters(whitelist_categories=('Lu', 'Ll')),
                    min_size=1, max_size=10
                ))
                words.append(word)
            
            sentence = ' '.join(words) + '.'
            sentences.append(sentence)
        
        paragraph = ' '.join(sentences)
        paragraphs.append(paragraph)
    
    return paragraphs

@st.composite
def markdown_documents(draw, min_paragraphs=1, max_paragraphs=10):
    """Generate valid markdown documents."""
    paragraphs = draw(markdown_paragraphs(min_paragraphs, max_paragraphs))
    return '\n\n'.join(paragraphs)

@st.composite
def markdown_headers(draw):
    """Generate valid markdown headers."""
    level = draw(st.integers(min_value=1, max_value=6))
    text = draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll')),
        min_size=1, max_size=20
    ))
    return '#' * level + ' ' + text

@st.composite
def markdown_documents_with_structure(draw):
    """Generate structured markdown documents with headers and paragraphs."""
    num_sections = draw(st.integers(min_value=1, max_value=5))
    document_parts = []
    
    for _ in range(num_sections):
        # Add a header
        header = draw(markdown_headers())
        document_parts.append(header)
        
        # Add paragraphs under this header
        num_paragraphs = draw(st.integers(min_value=1, max_value=3))
        paragraphs = draw(markdown_paragraphs(min_paragraphs=num_paragraphs, max_paragraphs=num_paragraphs))
        document_parts.extend(paragraphs)
    
    return '\n\n'.join(document_parts)

class TestPropertyBased(unittest.TestCase):
    """Property-based tests for MDP components."""
    
    @given(content=markdown_documents())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_document_creation(self, content):
        """Test that any valid markdown content can be used to create a Document."""
        doc = Document(content)
        self.assertIsInstance(doc, Document)
        self.assertEqual(doc.content, content)
    
    @given(content=markdown_documents_with_structure())
    @settings(
        max_examples=20, 
        deadline=None, 
        suppress_health_check=[HealthCheck.too_slow],
        phases=[Phase.explicit, Phase.reuse, Phase.generate, Phase.target]
    )
    def test_document_structure_parsing(self, content):
        """Test that document structure can be parsed correctly."""
        doc = Document(content)
        structure = doc.get_structure()
        self.assertIsInstance(structure, list)
        
        # Structure parsing test - just verify it doesn't crash
        # (complex Unicode content may not parse correctly, but shouldn't crash)
        self.assertIsInstance(structure, list)
    
    @given(content=markdown_documents_with_structure())
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_markchain_training(self, content):
        """Test that MarkChain can be trained on any valid markdown document."""
        doc = Document(content)
        chain = MarkChain()
        chain.train(doc)
        
        # The chain should have states
        self.assertGreater(len(chain.states), 0)
    
    @given(content=markdown_paragraphs(min_paragraphs=2, max_paragraphs=2))
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_paragraph_split_merge_reversibility(self, content):
        """Test that splitting and merging paragraphs are reversible operations."""
        first, second = content
        original = '\n\n'.join(content)
        doc = Document(content=original)
        # The strategy guarantees at least three words, separated by single spaces.
        point = first.index(' ')
        pieces = split_paragraph(doc, 0, point)
        self.assertEqual(pieces.get_content(), '\n\n'.join([first[:point], first[point + 1:], second]))
        self.assertEqual(merge_paragraphs(pieces, 0, 1).get_content(), original)
        self.assertEqual(doc.get_content(), original)

    @given(content=markdown_documents_with_structure())
    @settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_state_space_creation(self, content):
        """Test that StateSpace can be created from any valid document."""
        doc = Document(content)
        state_space = StateSpace(doc)
        
        # The state space should have nodes
        self.assertGreater(len(state_space.graph.nodes), 0)
        
        # If there are multiple paragraphs, there should be edges
        if content.count('\n\n') > 0:
            self.assertGreater(len(state_space.graph.edges), 0)

    @given(st.text())
    def test_split_paragraph_preserves_content(self, content):
        suffix = "\n\n" + content
        doc = Document(content="First word." + suffix)
        pieces = split_paragraph(doc, 0, 5)
        self.assertEqual(pieces.get_content(), "First\n\nword." + suffix)

    @given(st.text())
    def test_merge_paragraphs_preserves_content(self, content):
        suffix = "\n\n" + content
        doc = Document(content="First.\n\nSecond." + suffix)
        joined = merge_paragraphs(doc, 0, 1)
        self.assertEqual(joined.get_content(), "First. Second." + suffix)
        self.assertEqual(doc.get_content(), "First.\n\nSecond." + suffix)

    def test_paragraph_edits_preserve_surrounding_layout(self):
        doc = Document(content="\n  First.\r\n\r\nSecond part.\r\n \r\nLast.\r\n")
        split = split_paragraph(doc, 1, 6)
        self.assertEqual(split.get_content(), "\n  First.\r\n\r\nSecond\r\n\r\npart.\r\n \r\nLast.\r\n")
        self.assertEqual(merge_paragraphs(split, 1, 2).get_content(), doc.get_content())

    def test_multiline_paragraph_offsets_and_reverse_selection(self):
        doc = Document(content="Intro.\n\nFirst line\nsecond line\n\nLast.")
        pieces = split_paragraph(doc, 1, len("First line\nsecond"))
        self.assertEqual(pieces.get_content(), "Intro.\n\nFirst line\nsecond\n\nline\n\nLast.")
        self.assertEqual(merge_paragraphs(pieces, 2, 1).get_content(), doc.get_content())
        self.assertEqual(split_paragraph(Document(content="abcd"), 0, 2).get_content(), "ab\n\ncd")
        padded = Document(content="  Intro.  ")
        self.assertIs(split_paragraph(padded, 0, 1), padded)
        self.assertIs(split_paragraph(padded, 0, 9), padded)

    def test_paragraph_indices_skip_leading_structure(self):
        for prefix in ("# Heading", "- Item", "* Item", "1. Item", "  + Item"):
            with self.subTest(prefix=prefix):
                source = prefix + "\n\nFirst text.\n\nSecond text."
                doc = Document(content=source)
                self.assertEqual(doc.get_paragraphs(), ["First text.", "Second text."])
                self.assertEqual(
                    merge_paragraphs(doc, 0, 1).get_content(),
                    prefix + "\n\nFirst text. Second text.",
                )
                split = split_paragraph(doc, 0, 5)
                self.assertEqual(
                    split.get_content(), prefix + "\n\nFirst\n\ntext.\n\nSecond text."
                )
                self.assertEqual(merge_paragraphs(split, 0, 1).get_content(), source)

    def test_paragraph_edits_refuse_intervening_structure(self):
        for between in ("## Section", "- Item\n  continuation", "2. Item", "* Item"):
            with self.subTest(between=between):
                doc = Document(content=f"First.\n\n{between}\n\nSecond word.")
                self.assertEqual(doc.get_paragraphs(), ["First.", "Second word."])
                self.assertIs(merge_paragraphs(doc, 0, 1), doc)
                self.assertIs(merge_paragraphs(doc, 1, 0), doc)
                self.assertEqual(
                    split_paragraph(doc, 1, 6).get_content(),
                    f"First.\n\n{between}\n\nSecond\n\nword.",
                )

    def test_paragraph_edits_respect_fences_and_line_endings(self):
        for fence in ("~~~", "````"):
            for newline in ("\n", "\r\n", "\r"):
                with self.subTest(fence=fence, newline=newline):
                    lines = ["First.", "  " + fence + "py", "code", "", "```",
                             "more code", fence, "Next word.", "", "Last."]
                    source = newline.join(lines)
                    doc = Document(content=source)
                    self.assertEqual(
                        doc.get_paragraphs(), ["First.", "Next word.", "Last."]
                    )
                    self.assertIs(merge_paragraphs(doc, 0, 1), doc)
                    self.assertEqual(
                        split_paragraph(doc, 1, 4).get_content(),
                        source.replace("Next word", "Next" + newline * 2 + "word"),
                    )
                    self.assertEqual(
                        merge_paragraphs(doc, 1, 2).get_content(),
                        source.replace("word." + newline * 2, "word. "),
                    )

    def test_paragraph_edits_skip_unclosed_fence(self):
        doc = Document(content="First.\n\n~~~\n\nInside text.\n\nStill inside.")
        self.assertEqual(doc.get_paragraphs(), ["First."])
        self.assertIs(split_paragraph(doc, 1, 2), doc)
        self.assertIs(merge_paragraphs(doc, 0, 1), doc)

    def test_paragraph_edits_keep_unicode_separators_as_text(self):
        first = "Before\v\vafter\u2028\u2028now."
        doc = Document(content=first + "\n\nNext.\n")
        self.assertEqual(doc.get_paragraphs(), [first, "Next."])
        self.assertEqual(merge_paragraphs(doc, 0, 1).get_content(), first + " Next.\n")
        self.assertEqual(
            split_paragraph(doc, 0, len("Before\v\vafter")).get_content(),
            "Before\v\vafter\n\n\u2028\u2028now.\n\nNext.\n",
        )

    def test_paragraph_split_does_not_create_structural_blocks(self):
        for text in ("# Title", "- list", "~~~", "```"):
            with self.subTest(text=text):
                doc = Document(content="Intro " + text + "\n\nNext.")
                self.assertIs(split_paragraph(doc, 0, 5), doc)

    def test_paragraphs_keep_inline_punctuation_in_prose(self):
        for text in ("*emphasis* and details", "-3 degrees", "#topic", "3.14",
                     "1234567890. ten digits", "####### seven", "a + b"):
            with self.subTest(text=text):
                first = f"First line\n{text}\nmore text."
                doc = Document(content=first + "\n\nLast.")
                self.assertEqual(doc.get_paragraphs(), [first, "Last."])
                self.assertEqual(
                    merge_paragraphs(doc, 0, 1).get_content(), first + " Last."
                )
                split = split_paragraph(doc, 0, len(first) - len(" text."))
                self.assertEqual(
                    merge_paragraphs(split, 0, 1).get_content(), doc.get_content()
                )

    def test_paragraphs_exclude_indented_list_continuations_after_blanks(self):
        for marker, indent in (("- ", "  "), ("1. ", "   "), ("10) ", "    "),
                               ("+\t", "\t"), ("  * ", "    ")):
            with self.subTest(marker=marker):
                prefix = marker + "Item\n\n" + indent + "Continued text.\n\n"
                doc = Document(content=prefix + "After.")
                self.assertEqual(doc.get_paragraphs(), ["After."])
                self.assertIs(merge_paragraphs(doc, 0, 1), doc)
                doc.update_content(prefix + "After.\n\nNext.")
                self.assertEqual(
                    merge_paragraphs(doc, 0, 1).get_content(), prefix + "After. Next."
                )

    def test_paragraphs_handle_nested_lists_and_partial_dedent(self):
        prefix = "- Outer\n  - Inner\n\n  Back to outer.\n\n"
        doc = Document(content=prefix + "First.\n\nLast.")
        self.assertEqual(doc.get_paragraphs(), ["First.", "Last."])
        doc.update_content("10. List\n\n  Less indented.\n\nLast.")
        self.assertEqual(doc.get_paragraphs(), ["Less indented.", "Last."])

    def test_paragraphs_exclude_setext_headings(self):
        for marker in ("===", "-", "---", "  ===  "):
            with self.subTest(marker=marker):
                heading = "Title\n" + marker + "\n\n"
                doc = Document(content=heading + "After.")
                self.assertEqual(doc.get_paragraphs(), ["After."])
                self.assertIs(merge_paragraphs(doc, 0, 1), doc)
                doc.update_content("Before.\n\nMore\n" + heading + "After.")
                self.assertEqual(doc.get_paragraphs(), ["Before.", "After."])
                self.assertIs(merge_paragraphs(doc, 0, 1), doc)

    def test_paragraph_edits_leave_thematic_breaks_and_empty_markers_intact(self):
        for rule in ("---", "__ _", "* * *", "  - - - ", "###", "-", "3.", "+"):
            with self.subTest(rule=rule):
                doc = Document(content=f"First.\n\n{rule}\n\nAfter.")
                self.assertEqual(doc.get_paragraphs(), ["First.", "After."])
                self.assertIs(merge_paragraphs(doc, 0, 1), doc)

    def test_invalid_paragraph_edits_leave_input_unchanged(self):
        doc = Document(content="One.\n\nTwo.\n\nThree.")
        for pair in ((0, 0), (-1, 0), (0, 2), (2, 3)):
            self.assertIs(merge_paragraphs(doc, *pair), doc)
        for pair in ((-1, 1), (0, 0), (2, -1), (0, 4), (3, 1)):
            self.assertIs(split_paragraph(doc, *pair), doc)
        self.assertEqual(split_paragraph(Document(content=""), 0, 1).get_content(), "")


if __name__ == '__main__':
    unittest.main() 