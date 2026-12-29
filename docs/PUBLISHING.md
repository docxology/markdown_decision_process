# Documentation build and publication

GitHub Actions is disabled. Build and inspect the site locally. The
checked-in Documentation workflow describes an optional GitHub Pages
deployment for a repository with Actions enabled and Pages configured.
It requires the `DOCS_PAGES_ENABLED` variable to be `true` and a push or
manual dispatch on `main`. Local builds produce no hosted artifact or deployment.

## Local build

Use the Python version selected by `.python-version` in an isolated environment.

```sh
python -m pip install -e ".[dev]"
python -m pip install sphinx sphinx-rtd-theme myst-parser sphinx-markdown-tables
python docs/build_docs.py --clean
```

Open `docs/_build/html/index.html` to inspect the result. Sphinx reads the maintained navigation in `docs/index.md` and the API directives under `docs/reference/`.
