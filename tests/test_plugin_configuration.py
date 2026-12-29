"""Check plugin configuration against real packages and lifecycle hooks."""

import json
import sys

from mdp.plugin_interface import BasePlugin
from mdp.plugin_manager import PluginManager


def test_disabled_plugin_lifecycle(tmp_path, monkeypatch):
    """A disabled plugin stays inactive until explicitly enabled and reloaded."""
    package = "mdp_example_case_plugin"
    directory = tmp_path / package
    directory.mkdir()
    (directory / "__init__.py").write_text(
        """from mdp import plugin_interface

class CasePlugin(plugin_interface.BasePlugin):
    def __init__(self):
        super().__init__()
        self.events = []
        self.register_transformation("uppercase", str.upper)
        self.register_reward_function("length", len)

    def initialize(self):
        self.events.append("initialized")

    def configure(self, settings):
        self.events.append(settings["label"])

    def on_document_saved(self):
        self.events.append("saved")

    def cleanup(self):
        self.events.append("cleaned")
""",
        encoding="utf-8",
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    config = tmp_path / "plugins.json"
    manager = PluginManager(plugin_dir=str(tmp_path), config_path=str(config))

    def set_enabled(enabled):
        settings = {"enabled": enabled, "settings": {"label": "configured"}}
        config.write_text(
            json.dumps({"plugins": {package: settings}}), encoding="utf-8"
        )

    try:
        set_enabled(False)
        # Direct discovery must check enablement even before the first bulk load.
        assert manager.discover_plugins() == {}
        assert package not in sys.modules
        manager.load_plugins()
        assert package not in sys.modules
        assert package not in manager.plugins
        assert not manager.get_all_transformations()
        assert not manager.get_all_reward_functions()

        set_enabled(True)
        manager.load_plugins()
        plugin = manager.plugins[package]
        manager.trigger_event("document_saved")
        assert plugin.events == ["initialized", "configured", "saved"]
        assert manager.get_transformation(f"{package}.uppercase")("abc") == "ABC"
        assert manager.get_reward_function(f"{package}.length")("abc") == 3

        set_enabled(False)
        manager.configure_plugins()
        manager.trigger_event("document_saved")
        manager.load_plugins()
        assert plugin.events == ["initialized", "configured", "saved", "cleaned"]
        assert package not in manager.plugins
        assert manager.get_transformation(f"{package}.uppercase") is None
        assert manager.get_reward_function(f"{package}.length") is None
    finally:
        sys.modules.pop(package, None)


class CasePlugin(BasePlugin):
    """Expose an operation and record which lifecycle steps actually ran."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[str] = []
        self.register_transformation("uppercase", str.upper)
        self.register_reward_function("length", len)

    def get_transformations(self):
        self.calls.append("transformations")
        return super().get_transformations()

    def get_reward_functions(self):
        self.calls.append("rewards")
        return super().get_reward_functions()

    def initialize(self) -> None:
        self.calls.append("initialized")

    def configure(self, settings) -> None:
        self.calls.append(settings["label"])

    def on_document_saved(self) -> None:
        self.calls.append("saved")

    def cleanup(self) -> None:
        self.calls.append("cleaned")


def test_explicit_registration_honors_existing_config(tmp_path):
    """Disabled instances must receive no calls, even before configuration."""
    config = tmp_path / "plugins.json"
    settings = {
        "formatting": {"enabled": False},
        "editing": {"enabled": True, "settings": {"label": "configured"}},
    }
    config.write_text(json.dumps({"plugins": settings}), encoding="utf-8")
    manager = PluginManager(config_path=str(config))
    disabled, enabled = CasePlugin(), CasePlugin()

    manager.register_plugin("formatting", disabled)
    manager.register_plugin("editing", enabled)
    manager.initialize_plugins()
    manager.trigger_event("document_saved")
    assert manager.plugins == {"editing": enabled}
    assert manager.get_transformation("formatting.uppercase") is None
    assert manager.get_reward_function("formatting.length") is None
    assert manager.get_transformation("editing.uppercase")("abc") == "ABC"
    assert manager.get_reward_function("editing.length")("abc") == 3
    assert disabled.calls == []
    assert enabled.calls == ["transformations", "rewards", "initialized", "saved"]

    manager.configure_plugins()
    manager.trigger_event("document_saved")
    manager.cleanup_plugins()
    assert enabled.calls[-3:] == ["configured", "saved", "cleaned"]
    assert disabled.calls == []


def test_explicit_registration_without_config_does_not_create_one(tmp_path):
    """Registering a plugin alone has no configuration file side effects."""
    config = tmp_path / "settings" / "plugins.json"
    manager = PluginManager(config_path=str(config))
    manager.register_plugin("editing", CasePlugin())
    assert manager.get_reward_function("editing.length")("abc") == 3
    assert not config.parent.exists()
