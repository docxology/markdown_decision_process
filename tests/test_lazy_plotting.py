"""Keep text-only graph analysis independent of the plotting imports."""

import os
from pathlib import Path
import subprocess
import sys


def test_public_plotting_exports_load_on_request() -> None:
    root = Path(__file__).resolve().parents[1]
    environment = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join(
            filter(None, (str(root / "src"), os.environ.get("PYTHONPATH")))
        ),
    )
    subprocess.run(
        [
            sys.executable,
            "-c",
            r"""
import sys
import mdp
from mdp import Document, StateSpace

graph = StateSpace(Document(content="# Heading\n\nA paragraph.")).graph
assert graph.number_of_nodes() == 2
assert "matplotlib.pyplot" not in sys.modules
assert {"visualization", "animations", *mdp.__all__} <= set(dir(mdp))
assert mdp.visualization.__name__ == "mdp.visualization"
from mdp import *
assert plot_document_structure is mdp.visualization.plot_document_structure
assert MarkChainGenerationAnimator is mdp.animations.MarkChainGenerationAnimator
assert "matplotlib.pyplot" in sys.modules
""",
        ],
        check=True,
        env=environment,
        cwd=root,
    )
