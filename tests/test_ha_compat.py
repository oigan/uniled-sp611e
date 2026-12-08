"""Regression tests against real Home Assistant modules, not HA stubs."""

import importlib

import pytest
from homeassistant.components.light import ATTR_COLOR_TEMP_KELVIN


@pytest.mark.parametrize(
    "platform", ["button", "light", "number", "scene", "select", "sensor", "switch"]
)
def test_entity_platform_imports_on_supported_home_assistant(platform):
    """A removed HA export must not prevent an entity platform from loading."""
    module = importlib.import_module(f"custom_components.uniled.{platform}")
    assert callable(module.async_setup_entry)


def test_legacy_temperature_key_is_not_reinterpreted_as_kelvin():
    """The compatibility import must preserve mired versus Kelvin semantics."""
    light = importlib.import_module("custom_components.uniled.light")
    assert light.ATTR_COLOR_TEMP == "color_temp"
    assert ATTR_COLOR_TEMP_KELVIN == "color_temp_kelvin"
    assert light.ATTR_COLOR_TEMP != ATTR_COLOR_TEMP_KELVIN


def test_runtime_requirements_respect_target_home_assistant_constraints():
    """A manifest must not request a version HA's real installer will reject."""
    import importlib.metadata
    import json
    from pathlib import Path

    import homeassistant
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name

    constraints = {}
    path = Path(homeassistant.__file__).parent / "package_constraints.txt"
    for line in path.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            requirement = Requirement(line)
            constraints[canonicalize_name(requirement.name)] = requirement
    manifest = json.loads(
        (Path(__file__).parents[1] / "custom_components/uniled/manifest.json").read_text()
    )
    for text in manifest["requirements"]:
        requirement = Requirement(text)
        installed = importlib.metadata.version(requirement.name)
        assert installed in requirement.specifier
        if constraint := constraints.get(canonicalize_name(requirement.name)):
            assert installed in constraint.specifier, (
                f"{text} conflicts with HA constraint {constraint}"
            )


def test_manifest_does_not_redeclare_home_assistant_core_dependencies():
    """HA's custom-integration validator rejects core-managed dependencies."""
    import importlib.metadata
    import json
    from pathlib import Path

    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name

    core_names = {
        canonicalize_name(Requirement(text).name)
        for text in importlib.metadata.requires("homeassistant")
    }
    manifest = json.loads(
        (Path(__file__).parents[1] / "custom_components/uniled/manifest.json").read_text()
    )
    for text in manifest["requirements"]:
        assert canonicalize_name(Requirement(text).name) not in core_names, (
            f"{text} is already managed by HA core"
        )


def test_integration_declares_ui_only_setup(caplog):
    """The integration must report unsupported YAML via HA's native schema helper."""
    integration = importlib.import_module("custom_components.uniled")
    assert integration.CONFIG_SCHEMA({}) == {}
    integration.CONFIG_SCHEMA({"uniled": {"address": "00:11:22:33:44:55"}})
    assert "uniled integration does not support YAML setup" in caplog.text
