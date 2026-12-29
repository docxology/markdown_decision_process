"""Smoke-test the example scripts and the plugin and plotting guides."""

import json
import re
import runpy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.py")), ids=lambda p: p.name)
def test_example_imports_without_running_main(path, tmp_path, monkeypatch):
    """Exercise top-level imports and type annotations without starting a CLI."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    namespace = runpy.run_path(str(path))
    assert namespace["__name__"] != "__main__"
    assert not any(tmp_path.iterdir())


def test_multi_document_policy_and_scores(tmp_path, monkeypatch):
    """Use a real transformation pipeline, optimizer and quality evaluator."""
    monkeypatch.setattr(sys, "path", sys.path.copy())
    example = runpy.run_path(str(EXAMPLES / "multi_document_optimization.py"))
    source = tmp_path / "sample.md"
    source.write_text("# Sample\n\nSome __bold__ text.", encoding="utf-8")
    original, optimized, output = example["optimize_document"](
        source, example["create_optimization_policy"](), tmp_path
    )
    assert "**bold**" in output.read_text(encoding="utf-8")
    report = json.loads((tmp_path / "sample_analysis.json").read_text(encoding="utf-8"))
    assert report["original"]["overall_score"] == original
    assert report["optimized"]["overall_score"] == optimized
    assert report["improvement"] == pytest.approx(optimized - original)


@pytest.mark.parametrize(
    "guide, start, end",
    [
        ("AGENTS.md", "## Plugin Development", "## Common Tasks"),
        ("examples/plugins/README.md", "### Usage", "### Creating Your Own Plugin"),
    ],
)
def test_plugin_and_visualization_snippets(guide, start, end, tmp_path, monkeypatch):
    """Execute the published examples in order, keeping figure output temporary."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.syspath_prepend(str(ROOT))
    page = (ROOT / guide).read_text(encoding="utf-8")
    text = page.split(start, 1)[1].split(end, 1)[0]
    snippets = re.findall(r"^```python\n(.*?)^```", text, re.M | re.S)
    assert snippets
    namespace = {}
    for snippet in snippets:
        exec(compile(snippet, guide, "exec"), namespace)
    if guide == "AGENTS.md":
        assert (tmp_path / "structure.png").read_bytes().startswith(b"\x89PNG")
    else:
        assert "- Item 1" in namespace["output_md"]
        assert 0 <= namespace["score"] <= 1


def test_example_chart_inputs_use_real_analysis(tmp_path, monkeypatch):
    """Plot section beliefs, quality scores and counts supplied by the package."""
    from mdp import Document, DocumentQuality
    from mdp.belief_updater import BeliefUpdater

    monkeypatch.setattr(sys, "path", sys.path.copy())
    source = tmp_path / "order_1_sample.md"
    source.write_text(
        "# Intro\n\nSome text.\n\n## Notes\n\nMore text.", encoding="utf-8"
    )
    semantics = runpy.run_path(str(EXAMPLES / "semantic_analysis_advanced.py"))
    analysis = BeliefUpdater().analyze_document_file(str(source))
    classes, beliefs = semantics["_section_beliefs"](analysis)
    assert classes == list(analysis["overall_belief"])
    assert beliefs.shape == (len(classes), len(analysis["sections"]))
    assert beliefs.shape[1] > 0
    assert beliefs.sum(axis=0).tolist() == pytest.approx([1] * beliefs.shape[1])

    pipeline = runpy.run_path(str(EXAMPLES / "document_optimization_pipeline.py"))
    metrics = pipeline["_document_metrics"](DocumentQuality(), Document(source))
    assert metrics["statistics"]["heading_count"] == 2
    assert metrics["statistics"]["paragraph_count"] > 0
    assert metrics["overall_score"] > 0

    order = runpy.run_path(str(EXAMPLES / "markchain_advanced.py"))
    scores = order["_order_scores"](tmp_path, [1])
    assert scores[1] == pytest.approx(metrics["overall_score"])
