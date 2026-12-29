"""Extending a restored graph must never reuse persisted state IDs."""

import pytest

from mdp import StateSpace


@pytest.mark.parametrize("suffix", [".json", ".gpickle"])
def test_parse_and_add_after_load(tmp_path, suffix):
    """A numeric suffix belongs to the entire graph, including sparse IDs."""
    path = tmp_path / f"states{suffix}"
    original = StateSpace()
    original.parse_markdown("# First\nText")
    for name in ("custom_kind_17", "custom_kind_other"):
        data = {"type": "custom_kind", "content": name}
        original.states[name] = data
        original.graph.add_node(name, **data)
    original.save(path)

    restored = StateSpace()
    restored.load(path)
    restored.parse_markdown("# Second\nMore")
    added = restored.add_state({"type": "header", "content": "# Third"})

    assert restored.states["header_0"]["content"] == "# First"
    assert restored.graph.nodes["paragraph_1"]["content"] == "Text"
    assert restored.transitions["header_0"]["paragraph_1"] == 1
    assert restored.states["header_18"]["content"] == "# Second"
    assert restored.graph.has_edge("header_18", "paragraph_19")
    assert added == "header_20"
    assert set(restored.graph) == set(restored.states)


@pytest.mark.parametrize("suffix", [".json", ".gpickle"])
def test_loading_empty_space_resets_previous_counter(tmp_path, suffix):
    """Replacing a populated space starts an empty graph at zero."""
    path = tmp_path / f"empty{suffix}"
    StateSpace().save(path)
    restored = StateSpace()
    restored.add_state({"type": "header", "content": "# Old"})
    restored.load(path)
    restored.parse_markdown("# New")
    assert list(restored.states) == ["header_0"]
    assert restored.state_metadata["header_0"]["count"] == 1
