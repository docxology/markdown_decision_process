# API module guides

- [Document](document.md) for parsing, inspecting, and writing Markdown.
- [StateSpace](state_space.md) for building document graphs and inspecting states and transitions.
- [MarkChain](markchain.md) for training, sampling, and saving models.
- [PolicyOptimizer](policy_optimizer.md) for graph policies and structural edits.
- [MarkdownAgent](markdown_agent.md) for document analysis, generation, and editing.

## Editing paragraphs

Use `Document.get_paragraphs()` to choose a zero-based paragraph index.
`get_structure()` returns the heading tree. A split point counts characters
in the source paragraph, including its indentation. To undo a split at a
single space, pass the two resulting indices to `merge_paragraphs`. A
heading, list or code block between paragraphs prevents a merge.

See the [worked example](document.md) for `split_paragraph` and
`merge_paragraphs`. Check the [Document reference](../reference/document.rst)
and [transformation signatures](../reference/transformations.rst) for the
current API. The [local build guide](../PUBLISHING.md) explains how to
verify the generated reference.

```{toctree}
:hidden:

document
state_space
markchain
policy_optimizer
markdown_agent
```
