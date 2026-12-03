# Runnable examples

Use the sample Markdown built into each script.

- Parse a document, inspect its graph, learn Markov transitions, and try structural edits in [basic usage](basic_usage.py).
- Configure graph rewards, compose transformations, and train a local Markdown agent in [advanced usage](advanced_usage.py).

Install the package using the [quick start](../guides/quickstart.md). Run the scripts from the repository root.

```sh
uv run --locked --no-sync python docs/examples/basic_usage.py
uv run --locked --no-sync python docs/examples/advanced_usage.py
```

The scripts print their results and use temporary files for examples that read or write Markdown.
