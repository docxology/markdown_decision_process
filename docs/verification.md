# Verification — markdown_decision_process

Run these checks from a clean checkout:

```bash
uv sync --locked --extra dev
uv run --locked --no-sync pytest -q
uv run --locked --no-sync python scripts/render_manuscript.py --root . --validate-only
```

`scripts/render_manuscript.py` also supports the CI path with a lightweight
PyYAML install: render to a temporary output directory with `--formats md` and
verify the deterministic manifest with `--check`.

| Surface | Verified by |
| --- | --- |
| Tests | `uv run --locked --no-sync pytest -q` (CI runs the full suite, including manuscript figure-link checks) |
| Manuscript sources | 18 files listed in `docs/manuscript/config.yaml` exist, are non-empty, contain no unresolved placeholders, and resolve their relative image links to tracked source figures (`tests/test_manuscript_figure_links.py`) |
| Archive and documentation links | `tests/test_archive_doc_links.py` checks archived guide links; `scripts/render_manuscript.py` renders and verifies the manuscript manifest |
| Versioning | version `0.3.0` is consistent across metadata files |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
