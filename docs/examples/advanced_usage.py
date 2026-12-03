#!/usr/bin/env python3
"""
Advanced usage examples for the Markdown Decision Process framework.

This script demonstrates sophisticated applications and custom configurations.
"""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from mdp import (
    BeliefUpdater,
    Document,
    HeadingLevelTransformation,
    ListFormatTransformation,
    MarkChain,
    MarkdownAgent,
    PolicyOptimizer,
    StateSpace,
    TransformationPipeline,
)


def custom_reward_functions():
    """Demonstrate custom reward function design."""
    print("=== Custom Reward Functions ===")

    content = """# Technical Documentation

This is a comprehensive guide to the system.

## Architecture Overview

The system consists of multiple components working together.

### Core Components

- Component A: Handles data processing
- Component B: Manages user interfaces
- Component C: Provides API endpoints

## Implementation Details

The implementation requires careful consideration of:

1. Performance optimization
2. Security considerations
3. Scalability requirements

```python
class System:
    def __init__(self):
        self.components = []
```

## Best Practices

Always follow these guidelines when using the system.
"""

    doc = Document(content=content)
    state_space = StateSpace(doc)

    def structure_reward(state):
        return 1.0 if state["type"] in {"header", "list"} else 0.0

    def short_paragraph_reward(state):
        if state["type"] == "paragraph" and len(state["content"].split()) <= 20:
            return 1.0
        return 0.0

    optimizer = PolicyOptimizer(state_space=state_space)
    first_state = next(iter(state_space.graph))
    for reward in (structure_reward, short_paragraph_reward):
        optimizer.set_reward_function(reward)
        values = optimizer.value_iteration()
        print(f"{reward.__name__}: value of {first_state} is {values[first_state]:.2f}")


def transformation_pipeline():
    """Demonstrate transformation pipeline usage."""
    print("\n=== Transformation Pipeline ===")

    content = """# original-title

This is some content.

## section-one

- item one
- item two
- item three

### subsection

More content here.
"""

    doc = Document(content=content)

    # Create transformation pipeline
    pipeline = TransformationPipeline([
        HeadingLevelTransformation(increment=1),  # Increase all heading levels
        ListFormatTransformation("ordered")      # Convert to ordered lists
    ])

    with TemporaryDirectory() as directory:
        output_path = Path(directory) / "transformed.md"
        pipeline.apply(doc, output_path)
        transformed_doc = Document(file_path=output_path)

        print("Original content:")
        print(content)
        print("\nTransformed content:")
        print(transformed_doc.content)


def belief_based_state_values():
    """Demonstrate how observations can inform a graph reward."""
    print("\n=== Belief-Based State Values ===")

    content = """# User Guide

This guide helps users understand the system.

## Getting Started

Follow these steps to begin.

## Troubleshooting

If you encounter issues, check the logs.
"""

    doc = Document(content=content)
    state_space = StateSpace(doc)

    # Set up belief tracking
    updater = BeliefUpdater([
        "instruction", "reference", "example", "troubleshooting"
    ])

    for heading in doc.get_headings():
        title = heading["text"].lower()
        if "guide" in title or "getting started" in title:
            updater.update_from_observation({"instruction": 0.8, "reference": 0.2})
        elif "troubleshoot" in title:
            updater.update_from_observation({"troubleshooting": 0.7, "reference": 0.3})

    beliefs = updater.get_all_beliefs()
    print(f"Document beliefs: {beliefs}")

    # Use beliefs to inform reward function
    def contextual_reward(element):
        if beliefs.get("instruction", 0) > 0.5:
            if element['type'] == 'paragraph':
                return 1.5  # Favor instructional content
        elif beliefs.get("troubleshooting", 0) > 0.5:
            if element['type'] == 'list':
                return 1.5  # Favor step-by-step troubleshooting

        return 0.5  # Default reward

    optimizer = PolicyOptimizer(state_space=state_space)
    optimizer.set_reward_function(contextual_reward)

    print(f"State values under the contextual reward: {optimizer.value_iteration()}")


def agent_training_and_generation():
    """Demonstrate agent training and autonomous operation."""
    print("\n=== Agent Training and Generation ===")

    # Training corpus
    corpus = """
# API Reference

This API provides programmatic access to the system.

## Authentication

Use API keys for authentication.

## Endpoints

### GET /api/data

Retrieve data from the system.

### POST /api/data

Submit new data to the system.

## Examples

```python
import requests

response = requests.get('/api/data')
data = response.json()
```

## Error Handling

Handle errors appropriately in your code.
"""

    agent = MarkdownAgent()

    with TemporaryDirectory() as directory:
        corpus_path = Path(directory) / "corpus.md"
        corpus_path.write_text(corpus, encoding="utf-8")
        training_stats = agent.train(str(corpus_path), iterations=20)
        print(f"Agent trained: {training_stats}")
        optimized = agent.optimize(str(corpus_path))
        print(f"Optimized content length: {len(optimized)}")

    extended = agent.interact("# New API Endpoint", objective="extend")
    print(f"Extended content length: {len(extended['modified_content'])}")
    summary = agent.interact(corpus, objective="summarize")
    print(summary["modified_content"])


def graph_policy_analysis():
    """Compute state values, policy probabilities, and transition values."""
    print("\n=== Graph Policy Analysis ===")

    # Test document
    test_content = """# Performance Test

This document tests different optimization approaches.

## Test Section

Content for testing purposes.

- Test item 1
- Test item 2

```python
def test_function():
    return "test"
```
"""

    doc = Document(content=test_content)
    state_space = StateSpace(doc)

    optimizer = PolicyOptimizer(state_space=state_space)
    values = optimizer.value_iteration()
    policy = optimizer.policy_improvement()
    transition_values = optimizer.q_learning(episodes=20, max_steps=10)
    print(f"Computed values and policy for {len(values)} states")
    print(f"Policy for the first state: {policy[next(iter(values))]}")
    print(f"Q-learning visited {len(transition_values)} transitions")


def multi_document_processing():
    """Process multiple documents with consistency."""
    print("\n=== Multi-Document Processing ===")

    # Sample documents
    documents = [
        "# Document 1\n\nContent of document 1.",
        "# Document 2\n\nContent of document 2.",
        "# Document 3\n\nContent of document 3."
    ]

    state_space = StateSpace()
    chain = MarkChain()

    for content in documents:
        state_space.parse_markdown(content)
        chain.train(content)

    print(f"Shared state space: {len(state_space.graph.nodes)} nodes")

    for number in range(1, len(documents) + 1):
        sample = chain.sample(length=2, start_state=f"# Document {number}")
        print(f"\n{sample}")


def custom_state_analysis():
    """Demonstrate custom state analysis."""
    print("\n=== Custom State Analysis ===")

    content = """# Research Paper

## Abstract

This paper presents novel findings.

## Methodology

We used advanced techniques.

### Data Collection

- Collected data from multiple sources
- Applied rigorous validation

### Analysis

```python
import pandas as pd
df = pd.read_csv('data.csv')
results = df.analyze()
```

## Results

The results show significant improvements.

## Conclusion

This concludes our research.
"""

    doc = Document(content=content)
    state_space = StateSpace(doc)

    heading_depths = Counter()
    state_counts = Counter()
    for node_id in state_space.graph:
        features = state_space.get_features(node_id)
        state_counts[features["type"]] += 1
        if features["type"] == "header":
            heading_depths[features["level"]] += 1

    print(f"Headings by level: {dict(heading_depths)}")
    print(f"State counts: {dict(state_counts)}")


def edge_cases():
    """Show how the parser handles empty and partial Markdown."""
    print("\n=== Empty and Partial Markdown ===")

    # Test with various edge cases
    test_cases = [
        ("Empty document", ""),
        ("Single header", "# Header"),
        ("Unclosed link", "# Header\n\n[unclosed link"),
        ("Long paragraph", "# Doc\n\n" + "Word " * 1000),
    ]

    for name, content in test_cases:
        state_space = StateSpace(Document(content=content))
        print(f"{name}: {state_space.graph.number_of_nodes()} states")


def main():
    """Run all advanced examples."""
    custom_reward_functions()
    transformation_pipeline()
    belief_based_state_values()
    agent_training_and_generation()
    graph_policy_analysis()
    multi_document_processing()
    custom_state_analysis()
    edge_cases()


if __name__ == "__main__":
    main()


