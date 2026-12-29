# Testing

GitHub Actions is disabled. Follow the [test setup](../../tests/README.md#setup)
to install the development extra and prepare the CMU dictionary. From the
repository root, run the full suite locally.

```bash
uv run --locked --no-sync python -m pytest --benchmark-disable tests/
```

Keep tests deterministic, offline and based on real files or crafted temporary
fixtures. Record the tested commit, results and skips as described in
[verification](../verification.md).
