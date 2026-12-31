"""
Document: A module for parsing and manipulating Markdown documents.
"""

import re
from pathlib import Path
from typing import List, Dict, Optional, Union, Any

from ._headings import iter_atx_headings, iter_fenced_lines


_LIST_START = re.compile(r"([-*+]|[0-9]{1,9}[.)])( +|$)")
_ATX_START = re.compile(r"#{1,6}(?: |$)")
_SETEXT = re.compile(r"(?:=+|-+) *")
_THEMATIC_BREAK = re.compile(r"(?:\* *){3,}|(?:_ *){3,}|(?:- *){3,}")


def _paragraph_spans(content: str) -> List[tuple[int, int]]:
    """Locate prose in source coordinates, retaining original line endings."""
    spans: List[tuple[int, int]] = []
    offset = 0
    list_indent = None
    lazy_continuation = False
    # Only CR, LF and CRLF delimit Markdown lines. The fence reader expects LF.
    normalized = re.sub(r"\r\n?", "\n", content)
    for _, line, fenced in iter_fenced_lines(normalized):
        start = offset
        end = start + len(line)
        offset = end + (2 if content.startswith("\r\n", end) else 1)
        expanded = line.expandtabs(4)
        text = expanded.lstrip(" ")
        indent = len(expanded) - len(text)
        if not text or fenced:
            # A blank ends lazy continuation, but indented prose still belongs
            # to the item. Keep the outer threshold through nested items.
            lazy_continuation = False
            continue
        if list_indent is not None and indent >= list_indent:
            lazy_continuation = True
            continue
        if indent >= 4 or _ATX_START.match(text) or text.startswith(">"):
            list_indent = None
            continue

        adjacent = bool(
            spans
            and start - spans[-1][1] <= 2
            and content[spans[-1][1]:start] in ("\n", "\r", "\r\n")
        )
        if adjacent and _SETEXT.fullmatch(text):
            # An underline promotes the preceding prose block to a heading.
            spans.pop()
            continue
        if _THEMATIC_BREAK.fullmatch(text):
            list_indent = None
            continue
        if marker := _LIST_START.match(text):
            gap = len(marker[2])
            list_indent = indent + len(marker[1]) + (gap if 1 <= gap <= 4 else 1)
            lazy_continuation = True
            continue
        if list_indent is not None and lazy_continuation:
            continue
        list_indent = None
        if adjacent:
            spans[-1] = (spans[-1][0], end)
        else:
            spans.append((start, end))
    return spans


class Document:
    """Class for parsing and manipulating Markdown documents."""
    
    def __init__(self, file_path: Optional[Union[str, Path]] = None, content: Optional[str] = None):
        """
        Initialize a Document instance.
        
        Args:
            file_path: Path to a markdown file
            content: String content of a markdown document
            
        Note:
            Either file_path or content must be provided.
        """
        if file_path is None and content is None:
            raise ValueError("Either file_path or content must be provided")

        self.file_path = None
        self._content: str = ""

        # Determine if file_path is actually a file path or content
        if file_path:
            # Check if it's a valid file path (reasonable length and looks like a path)
            file_path_str = str(file_path)
            # Real files and explicit Path objects remain paths regardless of
            # checkout depth. Preserve the legacy positional-content shorthand.
            try:
                exists = Path(file_path_str).is_file()
            except (OSError, ValueError):
                exists = False
            if (isinstance(file_path, Path) or exists or
                (len(file_path_str) < 100 and
                 ('/' in file_path_str or '\\' in file_path_str or
                  file_path_str.endswith(('.md', '.txt', '.markdown'))))):
                self.file_path = Path(file_path)
                if not self.file_path.exists():
                    raise FileNotFoundError(f"File not found: {file_path}")
                with open(file_path, "r", encoding="utf-8") as f:
                    self._content = f.read()
            else:
                # Treat as content
                self._content = str(file_path)
        else:
            if content is None:
                raise ValueError("Either file_path or content must be provided")
            self._content = content
            
        self._parse_document()
    
    def _parse_document(self) -> None:
        """Parse the document into its components."""
        self._parsed_headings: Optional[List[Dict[str, Any]]] = None
        self._parsed_paragraphs: Optional[List[str]] = None
        self._parsed_lists: Optional[List[Dict[str, Any]]] = None
        self._parsed_code_blocks: Optional[List[Dict[str, Any]]] = None
        self._parsed_structure: Optional[List[Dict[str, Any]]] = None

    def _get_unfenced_content(self) -> str:
        """Return document text with fenced code blocks removed."""
        return "\n".join(
            line
            for _, line, fenced in iter_fenced_lines(self._content)
            if not fenced
        )
    
    def get_content(self) -> str:
        """
        Get the raw content of the document.
        
        Returns:
            The raw markdown content
        """
        return self._content
    
    def update_content(self, content: str) -> None:
        """
        Update the document content.
        
        Args:
            content: New markdown content
        """
        self._content = content
        self._parse_document()
    
    def save(self, output_path: Union[str, Path]) -> None:
        """
        Save the document to a file.
        
        Args:
            output_path: Path to save the document
        """
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(self._content)
    
    def get_paragraphs(self) -> List[str]:
        """Return prose in editing order, excluding headings, lists and fences."""
        if self._parsed_paragraphs is None:
            self._parsed_paragraphs = [
                self._content[start:end].strip(" \t")
                for start, end in _paragraph_spans(self._content)
            ]
        return self._parsed_paragraphs

    def get_headings(self) -> List[Dict[str, Any]]:
        """
        Get ATX headings outside fenced code blocks from the document.
        
        Returns:
            List of dictionaries with heading data (level and text)
        """
        if self._parsed_headings is None:
            self._parsed_headings = [
                {'level': len(match.group(1)), 'text': match.group(2).strip()}
                for _, match in iter_atx_headings(self._content)
            ]

        return self._parsed_headings
    
    def get_lists(self) -> List[Dict[str, Any]]:
        """
        Get all lists from the document.
        
        Returns:
            List of dictionaries with list data (type and items)
        """
        if self._parsed_lists is None:
            self._parsed_lists = []
            
            # Lists are runs of consecutive item lines. Each item is matched as one
            # whole line, so the patterns run in linear time (the previous
            # `(?:[*-]\s+.+\n?)+` form backtracked exponentially on long lines).
            # Pattern for unordered lists
            ul_pattern = r'(?:^|\n\n)([\*\-][^\S\n][^\n]+(?:\n[\*\-][^\S\n][^\n]+)*)(?=\n\n|\n?\Z)'
            # Pattern for ordered lists
            ol_pattern = r'(?:^|\n\n)(\d+\.[^\S\n][^\n]+(?:\n\d+\.[^\S\n][^\n]+)*)(?=\n\n|\n?\Z)'
            
            # Find unordered lists
            unfenced_content = self._get_unfenced_content()
            for ul_match in re.finditer(ul_pattern, "\n\n" + unfenced_content, re.MULTILINE):
                items = re.findall(r'[\*\-]\s+(.+)', ul_match.group(1))
                self._parsed_lists.append({
                    'type': 'unordered',
                    'items': items
                })
            
            # Find ordered lists
            for ol_match in re.finditer(ol_pattern, "\n\n" + unfenced_content, re.MULTILINE):
                items = re.findall(r'\d+\.\s+(.+)', ol_match.group(1))
                self._parsed_lists.append({
                    'type': 'ordered',
                    'items': items
                })
        
        return self._parsed_lists
    
    def get_code_blocks(self) -> List[Dict[str, Any]]:
        """
        Get all code blocks from the document.
        
        Returns:
            List of dictionaries with code block data (language and code)
        """
        if self._parsed_code_blocks is None:
            self._parsed_code_blocks = []
            
            # Pattern for code blocks
            pattern = r'```(\w*)\n(.*?)```'
            
            for match in re.finditer(pattern, self._content, re.DOTALL):
                language = match.group(1) or "plain"
                code = match.group(2).strip()
                self._parsed_code_blocks.append({
                    'language': language,
                    'code': code
                })
        
        return self._parsed_code_blocks
    
    def get_statistics(self) -> Dict[str, int]:
        """
        Get statistics about the document.
        
        Returns:
            Dictionary with document statistics
        """
        stats = {
            'char_count': len(self._content),
            'word_count': len(re.findall(r'\b\w+\b', self._content)),
            'paragraph_count': len(self.get_paragraphs()),
            'heading_count': len(self.get_headings()),
            'list_count': len(self.get_lists()),
            'code_block_count': len(self.get_code_blocks())
        }
        
        return stats
    
    def get_structure(self) -> List[Dict[str, Any]]:
        """
        Get the document structure as a hierarchical tree.

        Returns:
            List of dictionaries representing the document structure
        """
        if self._parsed_structure is None:
            structure: List[Dict[str, Any]] = []
            current_sections: List[Optional[Dict[str, Any]]] = [None] * 7  # Level 0-6 sections (0 is the root)
            current_sections[0] = {'children': structure}

            headings = self.get_headings()

            for heading in headings:
                level = heading['level']
                if level < 1 or level > 6:
                    continue

                section = {
                    'type': 'heading',
                    'level': level,
                    'text': heading['text'],
                    'children': []
                }

                # Add this section as a child of the appropriate parent
                parent_level = level - 1
                while current_sections[parent_level] is None:
                    parent_level -= 1
                parent = current_sections[parent_level]
                if parent is not None:
                    parent['children'].append(section)

                # Update current_sections
                current_sections[level] = section

                # Reset all deeper levels
                for i in range(level + 1, 7):
                    current_sections[i] = None

            self._parsed_structure = structure

        return self._parsed_structure
    
    def search(self, query: str, element_types: Optional[List[str]] = None, use_regex: bool = False) -> List[Dict[str, Any]]:
        """
        Search for content in the document.
        
        Args:
            query: The search query
            element_types: List of element types to search in (headings, paragraphs, lists, code_blocks)
            use_regex: Whether to interpret the query as a regular expression
            
        Returns:
            List of dictionaries with search results
        """
        results = []
        
        if element_types is None:
            element_types = ['headings', 'paragraphs', 'lists', 'code_blocks']
        
        # Compile regex if needed
        pattern = re.compile(query) if use_regex else None
        
        # Search in headings
        if 'headings' in element_types:
            for heading in self.get_headings():
                if (pattern is not None and pattern.search(heading['text'])) or (not use_regex and query in heading['text']):
                    results.append({
                        'type': 'heading',
                        'level': heading['level'],
                        'text': heading['text'],
                        'match': query
                    })
        
        # Search in paragraphs
        if 'paragraphs' in element_types:
            for paragraph in self.get_paragraphs():
                if (pattern is not None and pattern.search(paragraph)) or (not use_regex and query in paragraph):
                    results.append({
                        'type': 'paragraph',
                        'text': paragraph,
                        'match': query
                    })
        
        # Search in lists
        if 'lists' in element_types:
            for list_item in self.get_lists():
                for item in list_item['items']:
                    if (pattern is not None and pattern.search(item)) or (not use_regex and query in item):
                        results.append({
                            'type': 'list_item',
                            'list_type': list_item['type'],
                            'text': item,
                            'match': query
                        })
        
        # Search in code blocks
        if 'code_blocks' in element_types:
            for block in self.get_code_blocks():
                if (pattern is not None and pattern.search(block['code'])) or (not use_regex and query in block['code']):
                    results.append({
                        'type': 'code_block',
                        'language': block['language'],
                        'text': block['code'],
                        'match': query
                    })
        
        return results
    
    def evaluate_metrics(self) -> Dict[str, float]:
        """
        Evaluate document quality metrics.
        
        Returns:
            Dictionary containing quality metrics for the document
        """
        metrics = {}
        
        # Basic readability metrics
        paragraphs = self.get_paragraphs()
        stats = self.get_statistics()
        
        # Average paragraph length
        if paragraphs:
            avg_paragraph_length = sum(len(p.split()) for p in paragraphs) / len(paragraphs)
            metrics['avg_paragraph_length'] = avg_paragraph_length
        else:
            metrics['avg_paragraph_length'] = 0
        
        # Heading density
        if stats['word_count'] > 0:
            metrics['heading_density'] = stats['heading_count'] / (stats['word_count'] / 100)
        else:
            metrics['heading_density'] = 0
        
        # Structure depth
        max_heading_level = 0
        for heading in self.get_headings():
            max_heading_level = max(max_heading_level, heading['level'])
        metrics['structure_depth'] = max_heading_level
        
        # List-to-paragraph ratio
        if stats['paragraph_count'] > 0:
            metrics['list_to_paragraph_ratio'] = stats['list_count'] / stats['paragraph_count']
        else:
            metrics['list_to_paragraph_ratio'] = 0
            
        # Code block ratio
        if stats['word_count'] > 0:
            metrics['code_block_ratio'] = stats['code_block_count'] / (stats['word_count'] / 500)
        else:
            metrics['code_block_ratio'] = 0
            
        # Overall complexity score (1-10)
        complexity_score = (
            min(metrics['structure_depth'] * 1.5, 5) +  # Max 5 points for depth
            min(metrics['list_to_paragraph_ratio'] * 2, 3) +  # Max 3 points for lists
            min(metrics['code_block_ratio'] * 2, 2)  # Max 2 points for code blocks
        )
        metrics['complexity_score'] = min(complexity_score, 10)  # Cap at 10
        
        return metrics
    
    @property
    def content(self) -> str:
        """
        Provide a content property to match test expectations.
        
        Returns:
            The raw markdown content
        """
        return self._content
    
    def split(self, delimiter: str = '\n') -> List[str]:
        """
        Provide a split method to match test expectations.
        
        Args:
            delimiter: The delimiter to split on (defaults to newline)
        
        Returns:
            List of strings split by the delimiter
        """
        return self._content.split(delimiter)
    
    def parse(self) -> None:
        """
        Provide a parse method to match test expectations.
        This is essentially a no-op since parsing happens in __init__.
        """
        # Already parsed in __init__, so this is a no-op
        pass
    
    def add_element(self, content: str, element_type: str = "paragraph") -> None:
        """
        Add a new element to the document.
        
        Args:
            content: The content of the new element
            element_type: The type of element (default is 'paragraph')
        """
        # Determine how to add the element based on its type
        if element_type == "paragraph":
            # Add a paragraph with a blank line before it
            self._content += "\n\n" + content
        elif element_type == "header":
            # Add a header at the end
            self._content += "\n\n# " + content
        elif element_type == "list":
            # Add a list item
            self._content += "\n\n- " + content
        else:
            # For other types, just append the content
            self._content += "\n\n" + content
        
        # Re-parse the document to update internal structures
        self._parse_document()
