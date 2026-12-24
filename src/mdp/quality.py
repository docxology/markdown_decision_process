"""
DocumentQuality module for analyzing and measuring the quality of markdown documents.

This module provides metrics for assessing readability, information density,
and structural balance of markdown documents through the lens of value functions
in a Markov Decision Process.
"""

from errno import ENAMETOOLONG
from typing import Dict, Any, List, Optional, Union
import re
import math
from pathlib import Path
import numpy as np
try:
    import textstat
    from textstat import flesch_reading_ease, flesch_kincaid_grade, smog_index, coleman_liau_index
    TEXTSTAT_AVAILABLE = True
except ImportError:
    TEXTSTAT_AVAILABLE = False
    # Define fallback functions if textstat is not available
    def flesch_reading_ease(text): return 50.0  # Neutral score
    def flesch_kincaid_grade(text): return 8.0   # Grade 8 level
    def smog_index(text): return 10.0            # Neutral SMOG score
    def coleman_liau_index(text): return 12.0    # Grade 12 level

from ._headings import iter_fenced_lines
from .document import Document
from .state_space import StateSpace

_ATX_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
_TABLE_DIVIDER = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)+\|?\s*$")


def _flatten_headings(structure: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return heading nodes in document order, including nested sections."""
    headings: List[Dict[str, Any]] = []
    for node in structure:
        if node.get("type") == "heading":
            headings.append(node)
        headings.extend(_flatten_headings(node.get("children", [])))
    return headings


def _document_blocks(document: Document) -> List[Dict[str, Any]]:
    """Return a flat, document-ordered inventory of block elements.

    ``Document.get_structure`` describes only the heading hierarchy, so the
    density and balance metrics need their own inventory that includes
    paragraphs, lists, code blocks, blockquotes and tables outside fences.
    """
    content = document.get_content()
    lines = content.split("\n")
    fenced_flags = [fenced for _, _, fenced in iter_fenced_lines(content)]
    blocks: List[Dict[str, Any]] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if fenced_flags[index]:
            blocks.append({"type": "code"})
            while index < len(lines) and fenced_flags[index]:
                index += 1
            continue
        heading = _ATX_HEADING.match(line)
        if heading:
            blocks.append({
                "type": "heading",
                "level": len(heading.group(1)),
                "text": heading.group(2).strip(),
            })
            index += 1
            continue
        if line.lstrip().startswith(">"):
            blocks.append({"type": "blockquote"})
            index += 1
            continue
        if (
            "|" in line
            and index + 1 < len(lines)
            and not fenced_flags[index + 1]
            and _TABLE_DIVIDER.match(lines[index + 1])
        ):
            blocks.append({"type": "table"})
            index += 2
            while index < len(lines) and lines[index].strip() and "|" in lines[index]:
                index += 1
            continue
        if _LIST_ITEM.match(line):
            blocks.append({"type": "list"})
            index += 1
            while (
                index < len(lines)
                and lines[index].strip()
                and not fenced_flags[index]
                and _LIST_ITEM.match(lines[index])
            ):
                index += 1
            continue
        blocks.append({"type": "paragraph"})
        index += 1
        while index < len(lines) and lines[index].strip() and not fenced_flags[index]:
            if (
                _ATX_HEADING.match(lines[index])
                or _LIST_ITEM.match(lines[index])
                or lines[index].lstrip().startswith(">")
                or (
                    "|" in lines[index]
                    and index + 1 < len(lines)
                    and not fenced_flags[index + 1]
                    and _TABLE_DIVIDER.match(lines[index + 1])
                )
            ):
                break
            index += 1
    return blocks


def _inline_element_counts(content: str) -> Dict[str, int]:
    """Count inline links and images outside fenced code blocks."""
    unfenced = "\n".join(
        line for _, line, fenced in iter_fenced_lines(content) if not fenced
    )
    return {
        "link": len(re.findall(r"(?<!!)\[[^\]]+\]\([^)]+\)", unfenced)),
        "image": len(re.findall(r"!\[[^\]]*\]\([^)]+\)", unfenced)),
    }


class DocumentQuality:
    """
    Analyzes markdown documents and computes quality metrics.
    
    This class serves as the value function assessor in the MDP framework,
    providing reward signals based on document characteristics.
    """
    
    def __init__(self, 
                 readability_weight: float = 0.4,
                 information_density_weight: float = 0.3,
                 structural_balance_weight: float = 0.3,
                 target_audience: str = "general"):
        """
        Initialize the DocumentQuality analyzer.
        
        Args:
            readability_weight: Weight for readability metrics (0.0 to 1.0)
            information_density_weight: Weight for information density metrics (0.0 to 1.0)
            structural_balance_weight: Weight for structural balance metrics (0.0 to 1.0)
            target_audience: Target audience profile ("general", "technical", "academic")
        """
        # Validate weights sum to 1.0
        total_weight = readability_weight + information_density_weight + structural_balance_weight
        if not math.isclose(total_weight, 1.0, abs_tol=0.01):
            weights_sum = readability_weight + information_density_weight + structural_balance_weight
            # Normalize weights
            readability_weight /= weights_sum
            information_density_weight /= weights_sum
            structural_balance_weight /= weights_sum
            
        self.readability_weight = readability_weight
        self.information_density_weight = information_density_weight
        self.structural_balance_weight = structural_balance_weight
        self.target_audience = target_audience
        self._last_document: Optional[Document] = None

    def analyze_document(self, document: Union[Document, str, Path]) -> Dict[str, Any]:
        """
        Analyze a markdown document and return quality metrics.
        
        Args:
            document: MarkdownDocument instance, path to a markdown file, or content string
            
        Returns:
            Dictionary of quality metrics organized by category
        """
        # A failed replacement must not leave a previous selection usable.
        self._last_document = None
        if not isinstance(document, Document):
            try:
                is_path = isinstance(document, (str, Path)) and Path(document).exists()
            except OSError as error:
                if not isinstance(document, str) or error.errno != ENAMETOOLONG:
                    raise
                # A raw Markdown string may exceed filesystem path limits.
                is_path = False
            if is_path:
                document = Document(file_path=document)
            else:
                document = Document(content=str(document))
        
        # Get document structure
        structure = document.get_structure()
        
        # Calculate metrics for each category
        readability = self._calculate_readability_metrics(document, structure)
        information_density = self._calculate_information_density_metrics(document, structure)
        structural_balance = self._calculate_structural_balance_metrics(document, structure)
        
        # Calculate overall score
        overall_score = (
            self.readability_weight * readability.get('overall_readability', 0) +
            self.information_density_weight * information_density.get('overall_density', 0) +
            self.structural_balance_weight * structural_balance.get('overall_balance', 0)
        )
        
        # Determine overall semantic class based on metrics
        overall_semantic_class = self._determine_semantic_class(
            readability, information_density, structural_balance
        )
        
        self._last_document = document
        return {
            'readability': readability,
            'information_density': information_density,
            'structural_balance': structural_balance,
            'overall_score': overall_score,
            'overall_semantic_class': overall_semantic_class
        }
        
    def _calculate_readability_metrics(self, 
                                      document: Document, 
                                      structure: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate readability metrics for the document.
        
        Args:
            document: MarkdownDocument instance
            structure: Document structure from get_structure()
            
        Returns:
            Dictionary of readability metrics
        """
        text = document.get_content()
        
        # Count sentences, words, and syllables
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        words = []
        for sentence in sentences:
            words.extend([w for w in re.findall(r'\b[a-zA-Z]+\b', sentence) if w])
        
        word_count = len(words)
        sentence_count = len(sentences)
        
        if word_count == 0 or sentence_count == 0:
            return {
                'avg_words_per_sentence': 0,
                'avg_sentence_length': 0,
                'complex_word_percentage': 0,
                'flesch_reading_ease': 0,
                'overall_readability': 0
            }
        
        # Calculate average words per sentence
        avg_words_per_sentence = word_count / sentence_count
        
        # Calculate average sentence length (in characters)
        sentence_lengths = [len(s) for s in sentences]
        avg_sentence_length = sum(sentence_lengths) / sentence_count
        
        # Calculate syllable count (approximate)
        def count_syllables(word):
            word = word.lower()
            # Count vowel groups as syllables
            count = len(re.findall(r'[aeiouy]+', word))
            # Adjust for common patterns
            if word.endswith('e'):
                count -= 1
            if word.endswith('le') and len(word) > 2 and word[-3] not in 'aeiouy':
                count += 1
            if count == 0:
                count = 1
            return count
        
        syllable_count = sum(count_syllables(word) for word in words)
        
        # Calculate complex words (words with 3+ syllables)
        complex_words = [word for word in words if count_syllables(word) >= 3]
        complex_word_percentage = len(complex_words) / word_count if word_count > 0 else 0
        
        # Calculate Flesch Reading Ease score (with fallback if textstat not available)
        if TEXTSTAT_AVAILABLE:
            flesch_reading_ease_score = flesch_reading_ease(text)
        else:
            # Simple fallback based on average sentence length
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            avg_sentence_length = sum(len(s.split()) for s in sentences) / max(1, len(sentences))
            # Rough approximation: higher sentence length = lower readability
            flesch_reading_ease_score = max(0, 100 - (avg_sentence_length - 15) * 2)
        # Normalize to 0-1 range
        normalized_flesch = max(0, min(flesch_reading_ease_score, 100)) / 100
        
        # Calculate overall readability score (0-1 range)
        overall_readability = (
            normalized_flesch * 0.5 +
            (1 - min(complex_word_percentage, 0.5) / 0.5) * 0.3 +
            (1 - min(avg_words_per_sentence, 30) / 30) * 0.2
        )
        
        return {
            'avg_words_per_sentence': avg_words_per_sentence,
            'avg_sentence_length': avg_sentence_length,
            'complex_word_percentage': complex_word_percentage,
            'flesch_reading_ease': flesch_reading_ease_score,
            'overall_readability': overall_readability
        }
        
    def _calculate_information_density_metrics(self, 
                                             document: Document, 
                                             structure: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate information density metrics for the document.
        
        Args:
            document: MarkdownDocument instance
            structure: Document structure from get_structure()
            
        Returns:
            Dictionary of information density metrics
        """
        # Count different types of elements
        element_counts = {
            'paragraph': 0,
            'heading': 0,
            'list': 0,
            'code': 0,
            'blockquote': 0,
            'table': 0,
            'link': 0,
            'image': 0
        }
        
        # Count all block elements
        for element in _document_blocks(document):
            element_type = element['type']
            if element_type in element_counts:
                element_counts[element_type] += 1

        # Count inline links and images outside fenced code blocks
        for element_type, count in _inline_element_counts(document.get_content()).items():
            element_counts[element_type] += count
        
        # Count total elements
        total_elements = sum(element_counts.values())
        
        # Calculate code density
        code_density = element_counts['code'] / max(1, total_elements)
        
        # Calculate list and table density (information-rich elements)
        structured_info_density = (element_counts['list'] + element_counts['table']) / max(1, total_elements)
        
        # Calculate media density
        media_density = element_counts['image'] / max(1, total_elements)
        
        # Calculate link density
        link_density = element_counts['link'] / max(1, total_elements)
        
        # Calculate text content word count and unique word ratio
        text = document.get_content()
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        unique_words = len(set(words))
        word_count = len(words)
        
        lexical_diversity = unique_words / max(1, word_count)
        
        # Calculate overall information density score (0-1 range)
        overall_density = (
            code_density * 0.3 +
            structured_info_density * 0.25 +
            media_density * 0.15 +
            link_density * 0.1 +
            lexical_diversity * 0.2
        )
        
        return {
            'code_density': code_density,
            'structured_info_density': structured_info_density,
            'media_density': media_density,
            'link_density': link_density,
            'lexical_diversity': lexical_diversity,
            'overall_density': overall_density
        }
        
    def _calculate_structural_balance_metrics(self, 
                                            document: Document, 
                                            structure: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate structural balance metrics for the document.
        
        Args:
            document: MarkdownDocument instance
            structure: Document structure from get_structure()
            
        Returns:
            Dictionary of structural balance metrics
        """
        # Extract headings and their levels, including nested sections
        headings = []
        for element in _flatten_headings(structure):
            headings.append({
                'level': element['level'],
                'text': element['text']
            })
        
        # Check if document has a title (h1)
        has_title = any(h['level'] == 1 for h in headings)
        
        # Check header hierarchy validity
        hierarchy_valid = True
        max_level_seen = 0
        for heading in headings:
            if heading['level'] > max_level_seen + 1:
                hierarchy_valid = False
                break
            max_level_seen = max(max_level_seen, heading['level'])
        
        # Calculate hierarchy score
        if len(headings) <= 1:
            hierarchy_score = 1.0 if has_title else 0.5
        else:
            hierarchy_score = 1.0 if hierarchy_valid and has_title else 0.5 if hierarchy_valid or has_title else 0.0
        
        # Calculate section balance
        sections = []
        current_section: Dict[str, Any] = {'heading': None, 'elements': []}
        body_types = {'paragraph', 'list', 'code', 'blockquote', 'table'}
        
        for element in _document_blocks(document):
            if element['type'] == 'heading':
                if current_section['elements']:
                    sections.append(current_section)
                current_section = {'heading': element, 'elements': []}
            elif element['type'] in body_types:
                current_section['elements'].append(element)
                
        # Add the final section
        if current_section['elements']:
            sections.append(current_section)
            
        # Calculate section length balance
        section_lengths = [len(s['elements']) for s in sections]
        
        if not section_lengths:
            section_balance = 0.0
        elif len(section_lengths) == 1:
            section_balance = 1.0
        else:
            avg_length = sum(section_lengths) / len(section_lengths)
            # Calculate coefficient of variation (lower is better)
            variance = sum((length - avg_length) ** 2 for length in section_lengths) / len(section_lengths)
            std_dev = math.sqrt(variance)
            cv = std_dev / avg_length if avg_length > 0 else 0
            # Convert to a 0-1 score (1 is perfectly balanced)
            section_balance = max(0, 1 - min(cv, 1))
        
        # Calculate content type distribution
        element_types = {element['type'] for element in _document_blocks(document)}
        for element_type, count in _inline_element_counts(document.get_content()).items():
            if count:
                element_types.add(element_type)
        unique_types = set(element_types)
        type_balance = len(unique_types) / 8  # Normalize by number of possible types
        
        # Calculate overall structural balance score (0-1 range)
        overall_balance = (
            hierarchy_score * 0.4 +
            section_balance * 0.4 +
            type_balance * 0.2
        )
        
        return {
            'has_title': has_title,
            'hierarchy_valid': hierarchy_valid,
            'hierarchy_score': hierarchy_score,
            'section_balance': section_balance,
            'type_balance': type_balance,
            'overall_balance': overall_balance
        }
        
    def _determine_semantic_class(self, 
                                readability: Dict[str, float],
                                information_density: Dict[str, float],
                                structural_balance: Dict[str, float]) -> str:
        """
        Determine the overall semantic class of the document based on metrics.
        
        Args:
            readability: Readability metrics
            information_density: Information density metrics
            structural_balance: Structural balance metrics
            
        Returns:
            String describing the document's semantic class
        """
        readability_score = readability.get('overall_readability', 0)
        density_score = information_density.get('overall_density', 0)
        balance_score = structural_balance.get('overall_balance', 0)
        
        # Determine document class based on metrics
        if readability_score > 0.8 and balance_score > 0.8:
            if density_score > 0.7:
                return "comprehensive_reference"
            else:
                return "clear_instructional"
        elif density_score > 0.8:
            if readability_score < 0.4:
                return "technical_dense"
            else:
                return "information_rich"
        elif balance_score < 0.3:
            return "poorly_structured"
        elif readability_score < 0.3:
            return "difficult_reading"
        else:
            return "balanced_document"
            
    def compare_documents(self, 
                       doc1: Union[Document, str, Path],
                       doc2: Union[Document, str, Path]) -> Dict[str, Any]:
        """
        Compare two documents and return their relative quality metrics.
        
        Args:
            doc1: First document (MarkdownDocument, path, or content string)
            doc2: Second document (MarkdownDocument, path, or content string)
            
        Returns:
            Dictionary containing comparison metrics
        """
        metrics1 = self.analyze_document(doc1)
        metrics2 = self.analyze_document(doc2)
        
        # Calculate differences
        differences = {
            'readability_diff': metrics2['readability']['overall_readability'] - metrics1['readability']['overall_readability'],
            'information_density_diff': metrics2['information_density']['overall_density'] - metrics1['information_density']['overall_density'],
            'structural_balance_diff': metrics2['structural_balance']['overall_balance'] - metrics1['structural_balance']['overall_balance'],
            'overall_score_diff': metrics2['overall_score'] - metrics1['overall_score']
        }
        
        # Determine which document is better overall
        if differences['overall_score_diff'] > 0.05:
            comparison_result = "second_document_better"
        elif differences['overall_score_diff'] < -0.05:
            comparison_result = "first_document_better"
        else:
            comparison_result = "documents_similar"
            
        return {
            'doc1_metrics': metrics1,
            'doc2_metrics': metrics2,
            'differences': differences,
            'comparison_result': comparison_result
        }

    def get_all_metrics(
        self, document: Optional[Union[Document, str, Path]] = None
    ) -> Dict[str, float]:
        """Return the existing numerical quality metrics in one mapping.

        Uses an explicit document or the last successfully analyzed document.
        Category metric names and values are those of ``analyze_document``;
        ``overall_score`` is included and the semantic class remains categorical.
        A failed replacement analysis clears the prior document selection.
        """
        selected = document if document is not None else self._last_document
        if selected is None:
            raise ValueError("Provide a document or successfully analyze one first")
        analysis = self.analyze_document(selected)
        results: Dict[str, float] = {}
        for category in ("readability", "information_density", "structural_balance"):
            results.update(analysis[category])
        results["overall_score"] = analysis["overall_score"]
        return results
