# Verification — markdown_decision_process

GitHub Actions is disabled. Verification is manual. The checked-in workflows
describe reference jobs, and pushes and pull requests do not trigger them.
Record the exact commit, interpreter, platform, commands, results and skips
for each candidate. Resolve failures before merging.

## Local checks

Start in a clean checkout. Follow the [test setup](../tests/README.md#setup)
to install locked development dependencies and export `NLTK_DATA`. It includes
an offline option for an existing CMU dictionary archive. See the
[platform notes](DEVELOPMENT_PROCESS.md#offline-validation-inputs) for Python
and native dependencies. Install Pandoc and `pdflatex` for the real metadata
and PDF tests. Report unavailable native checks explicitly.

```bash
git rev-parse HEAD
uv run --locked --no-sync python --version
uv run --locked --no-sync flake8 src --select=E9,F63,F7,F82 --show-source --statistics
uv run --locked --no-sync mypy src --ignore-missing-imports
uv run --locked --no-sync python -m pytest --benchmark-disable --cov=src -ra tests/
```

The manuscript validator additionally needs PyYAML. With that dependency
available, validate, render Markdown and check the resulting manifest in
the same output directory.

```bash
uv run --locked --no-sync --with pyyaml python scripts/render_manuscript.py --root . --validate-only
uv run --locked --no-sync --with pyyaml python scripts/render_manuscript.py --root . --formats md --output-dir output/manuscript
uv run --locked --no-sync --with pyyaml python scripts/render_manuscript.py --root . --check --output-dir output/manuscript
```

For the documentation site, follow the [local Sphinx build](PUBLISHING.md#local-build)
and inspect `docs/_build/html/index.html`. For timed benchmarks, use the
[separate benchmark command](../tests/README.md#run-tests).

| Surface | Verified by |
| --- | --- |
| Tests | Local pytest run above, including manuscript figure-link checks |
| Manuscript sources | 18 files listed in `docs/manuscript/config.yaml` exist, are non-empty, contain no unresolved placeholders, and resolve their relative image links to tracked source figures (`tests/test_manuscript_figure_links.py`) |
| Archive and documentation links | `tests/test_archive_doc_links.py` checks archived guide links; `scripts/render_manuscript.py` renders and verifies the manuscript manifest |
| Versioning | development version `2026.12.29` is consistent across metadata files |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
