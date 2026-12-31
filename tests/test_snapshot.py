"""
Snapshot tests for the Markdown Decision Process project.
These tests capture the output of transformations and compare against stored snapshots.
"""

import os
import sys
import json
import hashlib
import unittest
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from mdp.document import Document
from mdp.state_space import StateSpace
from mdp.transformations import (
    split_paragraph,
    merge_paragraphs,
    normalize_headings,
    change_heading_level,
    HeadingLevelTransformation,
    ListFormatTransformation,
    TransformationPipeline # Ensured it's imported
)

class SnapshotTest(unittest.TestCase):
    """Base class for snapshot tests."""
    
    def setUp(self):
        """Set up test environment."""
        self.snapshot_dir = Path(__file__).parent / "snapshots"
        self.snapshot_dir.mkdir(exist_ok=True)
        
        # Create fixtures directory if it doesn't exist
        self.fixtures_dir = Path(__file__).parent / "fixtures"
        self.fixtures_dir.mkdir(exist_ok=True)
        
        # Create a sample markdown file if it doesn't exist
        self.sample_file = self.fixtures_dir / "sample.md"
        if not self.sample_file.exists():
            self.sample_file.write_text("""# Sample Document

This is a paragraph in a sample document. It contains some text
that spans multiple lines but should be treated as a single paragraph.

## Section One

This is the first section of the document.
It also has multiple lines.

### Subsection

This is a subsection with some **bold** and *italic* text.

## Section Two

This is the second section with a list:

- Item one
- Item two
- Item three

### Another Subsection

Here is another subsection with a code block:

```python
def hello():
    print("Hello, world!")
```

#### Deep Nesting

This is a deeply nested heading that should be normalized.

##### Even Deeper

This is an even deeper heading level.

## Conclusion

This is the conclusion of the document.
""")
        
        # Load the sample document
        self.doc = Document(file_path=str(self.sample_file))
    
    def assertEqualToSnapshot(self, value, snapshot_name):
        """Assert that a value matches its stored snapshot."""
        snapshot_path = self.snapshot_dir / f"{snapshot_name}.json"
        
        # Convert document to serializable form if needed
        if isinstance(value, Document):
            serialized = {
                "content": value.content,
                "hash": hashlib.md5(value.content.encode()).hexdigest()
            }
        else:
            serialized = value
        
        # Create new snapshot if it doesn't exist
        if not snapshot_path.exists():
            with open(snapshot_path, 'w') as f:
                json.dump(serialized, f, indent=2)
            self.skipTest(f"Created new snapshot: {snapshot_name}")
        
        # Load existing snapshot
        with open(snapshot_path, 'r') as f:
            expected = json.load(f)
        
        # Compare with current output
        self.assertEqual(expected, serialized)
    
    def updateSnapshot(self, value, snapshot_name):
        """Update a snapshot with a new value."""
        snapshot_path = self.snapshot_dir / f"{snapshot_name}.json"
        
        # Convert document to serializable form if needed
        if isinstance(value, Document):
            serialized = {
                "content": value.content,
                "hash": hashlib.md5(value.content.encode()).hexdigest()
            }
        else:
            serialized = value
        
        # Create or update the snapshot
        with open(snapshot_path, 'w') as f:
            json.dump(serialized, f, indent=2)

class TestDocumentTransformations(SnapshotTest):
    """Snapshot tests for document transformations."""
    
    def test_split_paragraph(self):
        """Split the first prose paragraph after the sample heading."""
        first = self.doc.get_paragraphs()[0]
        self.assertTrue(first.startswith("This is a paragraph"))
        split = split_paragraph(self.doc, 0, len("This is"))
        self.assertEqual(
            split.get_content(),
            self.doc.get_content().replace("This is a", "This is\n\na", 1),
        )

    def test_merge_paragraphs(self):
        """A section heading separates the first two sample paragraphs."""
        self.assertGreaterEqual(len(self.doc.get_paragraphs()), 2)
        self.assertIs(merge_paragraphs(self.doc, 0, 1), self.doc)

    def test_normalize_headings(self):
        """Test normalizing heading levels."""
        transformed_doc = normalize_headings(self.doc)
        self.assertEqualToSnapshot(transformed_doc, "normalize_headings")
        # Normalize headings
        # transformed_doc = normalize_headings(self.doc)
        # 
        # # Compare with snapshot
        # self.assertEqualToSnapshot(transformed_doc, "normalize_headings")
    
    def test_change_heading_level(self):
        """Test changing heading level."""
        # Find a heading to change
        headings = [elem for elem in self.doc.get_structure() if elem.get('type') == 'header']
        if headings:
            transformed_doc = change_heading_level(self.doc, 0, 3)
            self.assertEqualToSnapshot(transformed_doc, "change_heading_level")
        # Find a heading
        # structure = self.doc.get_structure()
        # heading_index = next(i for i, el in enumerate(structure) if el.startswith('##'))
        # 
        # # Change the heading level
        # transformed_doc = change_heading_level(self.doc, heading_index, 3)
        # 
        # # Compare with snapshot
        # self.assertEqualToSnapshot(transformed_doc, "change_heading_level")
    
    def test_transformation_sequence(self):
        """Test applying a sequence of transformations."""
        # Define a transformation sequence with instantiated objects
        # We need to use actual Transformation classes.
        # For the purpose of this test, let's use transformations that exist.
        
        transformations_for_pipeline = [
            HeadingLevelTransformation(increment=1), # Example: Increment all heading levels
            ListFormatTransformation(target_type="ordered") # Example: Convert lists to ordered
        ]
        
        # Apply the transformation sequence using TransformationPipeline
        # TransformationPipeline.apply saves to an output file.
        # We need a temporary file for this.
        import tempfile
        temp_output_path = Path(tempfile.gettempdir()) / "snapshot_transformed_sequence.md"
        
        pipeline = TransformationPipeline(transformations_for_pipeline)
        pipeline.apply(self.doc, temp_output_path)
        
        transformed_doc = Document(file_path=temp_output_path)
        
        # Compare with snapshot
        self.assertEqualToSnapshot(transformed_doc, "transformation_sequence")
        
        # Clean up temp file
        if temp_output_path.exists():
            temp_output_path.unlink()

    def test_snapshot_consistency_after_split(self):
        """The source snapshot and heading tree survive a paragraph split."""
        original = self.doc.get_content()
        pieces = split_paragraph(self.doc, 0, len("This is a"))
        self.assertEqual(len(pieces.get_paragraphs()), len(self.doc.get_paragraphs()) + 1)
        self.assertEqual(pieces.get_structure(), self.doc.get_structure())
        self.assertEqual(self.doc.get_content(), original)

    def test_snapshot_consistency_after_multiple_transforms(self):
        """Compare every byte after splitting and rejoining a real fixture."""
        pieces = split_paragraph(self.doc, 0, len("This is a"))
        self.assertIsNot(pieces, self.doc)
        joined = merge_paragraphs(pieces, 0, 1)
        self.assertEqual(joined.get_content(), self.doc.get_content())

    def test_complex_transformation_snapshot(self):
        # Initial document
        # self.snapshot_manager.take_snapshot(self.doc, "initial_complex")

        # Apply a sequence of transformations using TransformationPipeline
        # Define transformation objects
        complex_transformations = [
            HeadingLevelTransformation(min_level=2, increment=-1), # e.g., H2s become H1s
            ListFormatTransformation(target_type="unordered", bullet_style="*") # Change list style
            # Add other existing transformations here if desired
        ]

        import tempfile
        temp_dir = Path(tempfile.gettempdir())

        # current_doc = self.doc
        # snapshot_prefix = "complex_snap_"
        # For simplicity in this refactor, let's apply the whole pipeline once.

        pipeline_output_path = temp_dir / "complex_transformed_snapshot.md"
        pipeline = TransformationPipeline(complex_transformations)
        pipeline.apply(self.doc, pipeline_output_path)
        final_doc = Document(file_path=pipeline_output_path)

        # self.snapshot_manager.take_snapshot(final_doc, "final_after_complex_sequence")
        # For assertEqualToSnapshot, we'd use it like this:
        self.assertEqualToSnapshot(final_doc, "final_after_complex_sequence_pipeline")

        # Verify the final snapshot (this part of the original test was a bit circular)
        # retrieved_final = self.snapshot_manager.get_snapshot("final_after_complex_sequence")
        # self.assertEqual(final_doc.content, retrieved_final.content)
        
        # Clean up temp file
        if pipeline_output_path.exists():
            pipeline_output_path.unlink()

if __name__ == '__main__':
    unittest.main() 