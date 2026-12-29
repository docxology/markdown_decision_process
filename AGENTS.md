# Markdown Decision Process - AI Agent Collaboration Guide

## Overview

This document provides comprehensive guidance for AI agents (like Claude, GPT-4, etc.) working on the Markdown Decision Process (MDP) framework. It describes the codebase architecture, development workflows, testing strategies, and best practices for effective collaboration.

## Repository Structure

```
markdown_decision_process/
├── src/mdp/              # Core framework implementation
│   ├── markchain.py      # Markov chain document generation
│   ├── state_space.py    # Graph-based document analysis
│   ├── policy_optimizer.py  # RL-based optimization
│   ├── belief_updater.py    # Semantic uncertainty management
│   ├── document.py       # Document representation
│   ├── transformations.py   # Document transformations
│   ├── visualization.py     # Plotting and visualization
│   ├── export.py         # Export functionality
│   ├── pandoc.py         # Pandoc integration
│   ├── quality.py        # Quality assessment
│   ├── markdown_agent.py    # Autonomous agent
│   ├── plugin_interface.py  # Plugin system interfaces
│   ├── plugin_manager.py    # Plugin management
│   ├── plugins.py        # Built-in plugins
│   └── animations.py     # Animation generation
├── tests/                # Comprehensive test suite
├── examples/             # Usage examples and demonstrations
├── docs/                 # Documentation and guides
└── pyproject.toml        # Modern Python packaging
```

## Core Architecture Principles

### 1. MDP/POMDP Theoretical Foundation

The framework is built on rigorous decision-theoretic foundations:

- **States**: Markdown elements (headers, paragraphs, lists, code blocks, etc.)
- **Actions**: Document transformations (reordering, restructuring, rewording)
- **Transitions**: Probabilistic state-to-state movements
- **Rewards**: Document quality metrics (readability, structure, coherence)
- **Beliefs**: Probability distributions over semantic interpretations

### 2. Modular Design

Each module has a single responsibility and clear interfaces:

- **MarkChain**: Generative models for document creation
- **StateSpace**: Structural analysis and graph operations
- **PolicyOptimizer**: Reinforcement learning for optimization
- **BeliefUpdater**: Probabilistic semantic inference
- **Plugins**: Domain-specific extensions

### 3. The MDP Theme

**IMPORTANT**: This codebase maintains a playful but scientifically accurate theme where Markdown processing is reimagined through Markov Decision Process concepts. When writing code or documentation:

- Use terminology like "states", "transitions", "policies", "rewards", "beliefs"
- Frame document elements as states in a stochastic process
- Refer to document quality metrics as "reward functions"
- Call semantic interpretation "belief updating"
- Maintain scientific accuracy while keeping the conceptual joke alive

## Development Workflow

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/docxology/markdown_decision_process.git
cd markdown_decision_process

uv sync --locked --extra dev
```

Follow the [test setup](tests/README.md#setup) to prepare the reviewed CMU
pronunciation dictionary and set `NLTK_DATA` before running the suite. The
[Sphinx build guide](docs/PUBLISHING.md#local-build) installs the four site
dependencies and runs `python docs/build_docs.py --clean` from the repository root.

### Code Style and Standards

**Python Code Style**:
- Line length: 88 characters (Black formatter)
- Docstring style: Google format
- Type hints: Required for all public functions
- Import sorting: isort

**Naming Conventions**:
- Modules: `snake_case`
- Classes: `PascalCase`
- Functions: `snake_case`
- Variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

**Comments**:
- Maintain the MDP theme in comments
- Each module should have at least one witty parallel to MDP/POMDP concepts
- Example: "The belief updater handles the partial observability of user intent"

### Testing Strategy

**Test-Driven Development**:
- Write tests before implementing features
- Aim for 80%+ code coverage
- Use pytest for all testing
- No mock methods - always use real data analysis

**Test Categories**:
1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test component interactions
3. **Property-Based Tests**: Test invariants with hypothesis
4. **Performance Tests**: Benchmark critical paths
5. **Snapshot Tests**: Ensure output consistency

After the [test setup](tests/README.md#setup), run from the repository root.

```bash
uv run --locked --no-sync python -m pytest --benchmark-disable tests/

# Specific test file
uv run --locked --no-sync python -m pytest tests/test_markchain.py -v

# With coverage
uv run --locked --no-sync python -m pytest --benchmark-disable --cov=src tests/

# Performance benchmarks
uv run --locked --no-sync python -m pytest tests/test_performance.py --benchmark-only
```

## Key Implementation Patterns

### 1. State Representation

```python
from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class DocumentState:
    """Represents a document state with rich metadata."""
    state_id: str
    state_type: str  # header, paragraph, list, code, etc.
    content: str
    line_number: int
    metadata: Dict[str, Any]
    features: Dict[str, float]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary representation."""
        return {
            'state_id': self.state_id,
            'state_type': self.state_type,
            'content': self.content,
            'line_number': self.line_number,
            'metadata': self.metadata,
            'features': self.features
        }
```

### 2. Markov Chain Pattern

```python
class MarkChain:
    """Markov chain for document generation."""
    
    def __init__(self, order: int = 1, smoothing: float = 0.01):
        self.order = order
        self.smoothing = smoothing
        self.transitions = defaultdict(Counter)
        self.is_trained = False
    
    def train(self, documents: List[str]) -> None:
        """Train on document corpus."""
        # Extract states and build transition counts
        # Apply smoothing for unseen transitions
        # Estimate transition probabilities
        pass
    
    def generate(self, length: int = 100) -> str:
        """Generate document using learned model."""
        # Sample from transition distribution
        # Maintain state history for higher-order models
        # Apply temperature-based exploration
        pass
```

### 3. Policy Optimization Pattern

```python
class PolicyOptimizer:
    """RL-based document optimization."""
    
    def __init__(self, state_space, reward_function, algorithm='value_iteration'):
        self.state_space = state_space
        self.reward_function = reward_function
        self.algorithm = algorithm
        self.value_function = {}
        self.policy = {}
    
    def optimize(self) -> OptimizationResult:
        """Optimize document structure."""
        if self.algorithm == 'value_iteration':
            return self._value_iteration()
        elif self.algorithm == 'policy_iteration':
            return self._policy_iteration()
        else:
            return self._q_learning()
```

### 4. Belief Update Pattern

```python
class BeliefUpdater:
    """Bayesian belief updating for semantic inference."""
    
    def __init__(self, semantic_classes: List[str]):
        self.semantic_classes = semantic_classes
        self.beliefs = {cls: 1.0/len(semantic_classes) 
                       for cls in semantic_classes}
        self.observation_model = {}
    
    def update_beliefs(self, observation: Dict[str, float]) -> None:
        """Update beliefs given new observation."""
        # Compute likelihoods P(o|c) for each class c
        # Apply Bayes' rule: P(c|o) ∝ P(o|c) * P(c)
        # Normalize to get posterior distribution
        pass
```

## Plugin Development

### Creating and registering a plugin

`PluginInterface` requires `get_transformations()` and `get_reward_functions()`
to return dictionaries of named callables. `BasePlugin` provides both dictionaries.
Register an instance and look up a callable by its qualified name.

```python
from mdp.plugin_interface import BasePlugin
from mdp.plugin_manager import PluginManager


class AcademicWritingPlugin(BasePlugin):
    """Prepare a draft and reward a leading title."""

    def __init__(self) -> None:
        super().__init__()
        self.register_transformation("trim", str.strip)
        self.register_reward_function("title", lambda text: float(text.startswith("# ")))


manager = PluginManager()
manager.register_plugin("academic", AcademicWritingPlugin())
trim = manager.get_transformation("academic.trim")
title_score = manager.get_reward_function("academic.title")
assert trim is not None and title_score is not None
assert title_score(trim("  # Research notes\n")) == 1.0
```

Use `get_all_transformations()` and `get_all_reward_functions()` to list the
registered operations. See the [formatting plugin](examples/plugins/README.md)
for configuration and lifecycle details.

## Visualization Best Practices

The plotting functions return Matplotlib figures. Pass a `Document` to
`plot_document_structure` or a trained `MarkChain` to `plot_transitions`.
Save figures in a writable output directory and close them when finished.

```python
import matplotlib.pyplot as plt
from mdp import Document
from mdp.visualization import plot_document_structure

document = Document(content="# Research notes\n\n## Methods\n\nObservations.")
figure = plot_document_structure(document)
figure.savefig("structure.png")
plt.close(figure)
```

## Common Tasks for AI Agents

### Task 1: Adding New State Types

1. Update `state_space.py` with new state classification logic
2. Extend `markchain.py` to handle new state transitions
3. Add parsing logic in `document.py`
4. Update tests in `test_state_space.py`
5. Add visualization support in `visualization.py`

### Task 2: Implementing New Reward Functions

1. Define a numeric reward callable for the input your plugin accepts.
2. Register it with `BasePlugin.register_reward_function`.
3. Retrieve it by qualified name from `PluginManager`.
4. Write tests with edge cases
5. Document in API reference

### Task 3: Adding Optimization Algorithms

1. Implement algorithm in `policy_optimizer.py`
2. Follow naming convention: `_algorithm_name_optimization()`
3. Return `OptimizationResult` dataclass
4. Add convergence criteria and early stopping
5. Benchmark against existing algorithms
6. Document complexity and use cases

### Task 4: Extending Documentation

1. Use Google-style docstrings
2. Include examples in docstrings
3. Add type hints for all parameters
4. Link to related functions/classes
5. Update API directives under `docs/reference/`

## Troubleshooting Guide

### Common Issues

**Issue**: Markov chain not converging
- **Solution**: Increase smoothing parameter, check for state space connectivity

**Issue**: Policy optimization timeout
- **Solution**: Reduce max_iterations, simplify state space, use approximation

**Issue**: Belief updates producing uniform distributions
- **Solution**: Check observation model likelihoods, verify feature extraction

**Issue**: Visualization out of memory
- **Solution**: Filter states before plotting, use sparse graph representations

## Performance Optimization

### Profiling

```python
# Profile with the standard library (the package ships no profiling helper)
import cProfile
import pstats

cProfile.run("expensive_operation()", "profile.out")
pstats.Stats("profile.out").sort_stats("cumulative").print_stats(10)
```

### Optimization Checklist

- [ ] Use sparse matrices for large transition matrices
- [ ] Cache expensive computations (centrality, embeddings)
- [ ] Vectorize operations with NumPy where possible
- [ ] Use Numba JIT compilation for hot paths
- [ ] Implement incremental updates instead of recomputation
- [ ] Profile before optimizing - measure, don't guess

## Documentation Standards

### Module Documentation

```python
"""Module for Markov chain document generation.

This module implements sophisticated Markov chain models for document
structure learning and generation. It treats Markdown elements as states
in a stochastic process, learning transition probabilities from training
corpora.

The MarkChain class supports:
- Higher-order Markov models (order 1-3)
- Additive smoothing for unseen transitions
- Temperature-based sampling for controlled randomness
- Domain adaptation through transfer learning

Example:
    >>> from mdp import MarkChain
    >>> chain = MarkChain(order=2, smoothing=0.01)
    >>> chain.train(documents)
    >>> generated = chain.generate(length=50)
    
The module maintains the MDP theme: documents are viewed as stochastic
processes where the "belief updater" would handle partial observability
of semantic intent.
"""
```

### Function Documentation

```python
def optimize_document(state_space: StateSpace,
                     reward_weights: Dict[str, float],
                     algorithm: str = 'value_iteration') -> OptimizedDocument:
    """Optimize document structure using reinforcement learning.
    
    Applies policy optimization to improve document quality according to
    user-specified reward functions. The optimization treats document
    editing as a Markov Decision Process where states are document
    configurations and actions are transformations.
    
    Args:
        state_space: Graph representation of document structure
        reward_weights: Dict mapping reward components to weights
        algorithm: Optimization algorithm ('value_iteration', 'policy_iteration', 'q_learning')
    
    Returns:
        OptimizedDocument containing improved structure and metadata
    
    Raises:
        ValueError: If state_space is empty or reward_weights don't sum to 1
        ConvergenceError: If optimization fails to converge within max_iterations
    
    Example:
        >>> state_space = StateSpace(document)
        >>> rewards = {'readability': 0.5, 'structure': 0.3, 'coherence': 0.2}
        >>> optimized = optimize_document(state_space, rewards)
        >>> print(f"Improvement: {optimized.quality_delta:.2%}")
    
    Note:
        The optimization uses value iteration by default, which provides
        optimal policies but may be slow for large state spaces (>5000 states).
        Consider 'q_learning' for faster but approximate results.
    """
    pass
```

## Contributing Guidelines

### Pull Request Process

1. **Branch Naming**: `feature/description` or `fix/description`
2. **Commit Messages**: Conventional commits format
3. **Tests**: All tests must pass, coverage must not decrease
4. **Documentation**: Update docstrings and API docs
5. **Review**: At least one maintainer approval required

### Code Review Checklist

- [ ] Follows MDP theme and terminology
- [ ] Includes comprehensive tests
- [ ] Has proper error handling
- [ ] Documented with examples
- [ ] Performance tested if applicable
- [ ] Backwards compatible (or documented breaking change)

## Research and Academic Use

### Citation

When using this framework in research:

```bibtex
@software{mdp_framework,
  title={Markdown Decision Process: A Framework for Probabilistic Document Analysis and Optimization},
  author={Friedman, Daniel Ari},
  year={2024},
  url={https://github.com/docxology/markdown_decision_process},
  doi={10.5281/zenodo.17244387}
}
```

### Paper Development

Edit the numbered sections in `docs/manuscript/`. Follow the [local Markdown
assembly steps](docs/manuscript-build.md#local-markdown-assembly) to generate the
heading figure before assembling the draft. The assembler omits the figure
when that generated file is missing. Use the [Template render
steps](docs/manuscript-build.md#pdf-and-html) for the PDF and HTML checks.

## Contact and Support

- **Repository**: https://github.com/docxology/markdown_decision_process
- **Issues**: Use GitHub Issues for bugs and feature requests
- **Discussions**: Use GitHub Discussions for questions
- **Email**: daniel@activeinference.institute

## Version History

Read the current development version from `pyproject.toml` and the dated
release entries from [the changelog](CHANGELOG.md). Preserve historical
version labels when adding a new calendar version.

- **v0.3.0**: Enhanced visualization and
  multi-objective optimization
- **v0.2.0** (unverified): Added POMDP belief updating and plugin system
- **v0.1.0** (unverified): Initial release with core MDP functionality

## Backlog

Open work and known doc-debt live in [backlog](docs/TODO.md) — the single
canonical backlog. Do not duplicate status numbers here; link instead.

---

*Remember: When in doubt, think of documents as Markov Decision Processes. The partial observability of semantic intent is handled by the belief updater, and policy optimization maximizes expected reward (document quality). Keep the theme alive! 🎲📄*

