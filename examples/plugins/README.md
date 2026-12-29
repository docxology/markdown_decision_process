# MDP Plugins

This directory contains example plugins for the Markdown Decision Process (MDP) framework.

## Formatting Plugin

The `FormattingPlugin` demonstrates how to create a plugin that provides formatting transformations and reward functions for Markdown documents.

### Features

- **Heading Standardization**: Convert between ATX style (`#`) and underline style (`===` / `---`) headings
- **List Marker Standardization**: Ensure consistent list markers (`-`, `*`, or `+`)
- **Link Style Standardization**: Convert between inline links and reference links
- **Consistency Scoring**: Calculate a document's formatting consistency score

### Usage

Run this example from the repository root after the [development setup](../../tests/README.md#setup).
The formatting plugin accepts Markdown strings and returns a string or a numeric score.

```python
from examples.plugins.formatting_plugin import FormattingPlugin
from mdp.plugin_manager import PluginManager

manager = PluginManager()
plugin = FormattingPlugin()
manager.register_plugin("formatting", plugin)
if "formatting" not in manager.plugins:
    raise RuntimeError("The formatting plugin is disabled in plugins.json")
manager.initialize_plugins()
try:
    plugin.configure({"heading_style": "#", "list_style": "-", "link_style": "inline"})
    output_md = "# Title\n\n* Item 1\n+ Item 2\n\nHere is a [link](https://example.com)."
    for name in ("fix_headings", "fix_lists", "standardize_links"):
        transform = manager.get_transformation(f"formatting.{name}")
        assert transform is not None
        output_md = transform(output_md)

    reward = manager.get_reward_function("formatting.consistency_score")
    assert reward is not None
    score = reward(output_md)
    print(output_md, score)
finally:
    manager.unregister_plugin("formatting")
```

### Creating Your Own Plugin

Subclass `mdp.plugin_interface.BasePlugin` and register named callables in
`__init__`, or implement `PluginInterface` and return dictionaries of callables.
The [custom plugin example](../../AGENTS.md#plugin-development) uses the first
approach. [FormattingPlugin](formatting_plugin.py) extends `mdp.plugins.MDPPlugin`,
a subclass of `BasePlugin`, and supplies its own dictionaries.

The manager reads an existing configuration before it imports a discovered
package or registers an instance. For example,
`{"plugins": {"formatting": {"enabled": false}}}` prevents the manager from
calling the instance above or publishing its operations. Explicit registration
alone leaves a missing configuration file untouched.

Use `PluginManager(plugin_dir=..., config_path=...)` and `load_plugins()` for
package discovery. Call `configure_plugins()` to reread settings and unregister
newly disabled plugins. To enable a plugin again, reload packages with
`load_plugins()` or register the instance again after `configure_plugins()`.
