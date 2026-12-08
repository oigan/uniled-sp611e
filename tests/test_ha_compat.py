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
