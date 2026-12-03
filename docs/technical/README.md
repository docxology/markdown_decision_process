# Technical notes

These pages explain how the prototype processes Markdown and computes graph and document scores.

- [Documents](document.md) and [state spaces](state_space.md) describe parsing and graph construction.
- [Markov chains](markchain.md) explain sampling from observed transitions.
- [Policy optimization](policy_optimization.md) describes graph algorithms and the structural search.
- [Belief updates](belief_updater.md) explain the heuristic semantic model.
- [Transformations](transformations.md) describe the edits and pipeline.

```{toctree}
:hidden:
markchain
policy_optimization
state_space
belief_updater
document
transformations
```
