# StateSpace API Reference

`StateSpace` represents nonempty Markdown lines as nodes in a directed graph.
Edges follow the retained lines in each input. The node's `content` removes
leading and trailing whitespace but keeps Markdown markers such as `##`.
`line` is the original zero-based line number within that input. Blank and
whitespace-only lines produce no state, including inside code fences.
Recognized fence delimiters and their nonblank contents have type `code`.

## Construct a state space

Pass a `Document` at construction or call `parse_markdown(content)` to add raw
text. Use `analyze(path)` for a Markdown file or the immediate `*.md` files in a
directory. Repeated calls accumulate nodes and transitions, with a new sequence
for each input.

```python
from mdp import Document, StateSpace

document = Document(content="# Introduction\n\nA paragraph.\n\n## Details")
space = StateSpace(document)

assert list(space.graph.nodes) == ["header_0", "paragraph_1", "header_2"]
assert space.get_state("header_2") == {
    "type": "header",
    "content": "## Details",
    "line": 4,
}
```

## Inspect states and transitions

`get_state(state_id)` returns a parsed state's `type`, `content`, and `line`
record, or `None` for an unknown ID. For parsed input, the ID is
`<type>_<counter>`. The counter starts at zero and advances across state
types and successive parses. Each new parse starts a separate edge
sequence.

`get_features(state_id)` returns `type`, `indegree`, and `outdegree`.
Header states add `level`. Code states add `language`, taken from a
backtick-prefixed state line with a language suffix and otherwise `plain`.
`get_successor_states(state_id)` returns the outgoing target IDs, or an
empty list when there are none. `calculate_transition_probabilities()`
returns `{source_id: {target_id: probability}}` for sources with positive
outgoing totals and updates the corresponding graph edge weights.

```python
from mdp import Document, StateSpace

space = StateSpace(Document(content="# Introduction\n\nA paragraph."))
assert space.get_successor_states("header_0") == ["paragraph_1"]
assert space.get_features("header_0")["level"] == 1
assert space.calculate_transition_probabilities()["header_0"]["paragraph_1"] == 1.0
```

`extract_structure()` returns an ordered list of dictionaries with `type`,
`content`, and `state`. Header entries add `level` and `header`, the heading
text with its leading hash markers removed. A nonempty `content` argument
uses a temporary state space. An omitted argument or the empty string uses
the stored states.

## Visualize a state space

`visualize(output_path, title)` saves a graph image if there are states.

```python
from mdp import Document, StateSpace

space = StateSpace(Document(content="# Title\n\nDocument content."))
space.visualize("state_space.png", title="Document State Space")
```

## Use with MarkChain

`MarkChain` learns text states from the Markdown input. Its `start_state`
uses the state string, such as `"# Title"`. The `StateSpace` IDs are a
separate representation. For a trained chain and positive `length`, the
initial state counts toward that length. The example therefore returns
exactly its supplied starting text. See [MarkChain sampling](markchain.md#training-and-generation).

```python
from mdp import Document, MarkChain

document = Document(content="# Title\n\nA paragraph.")
chain = MarkChain()
chain.train(document.get_content())
assert chain.sample(length=1, start_state="# Title") == "# Title"
```
