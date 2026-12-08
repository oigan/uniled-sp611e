"""SP611E protocol and entity regressions; no Bluetooth commands are sent.

The status frame is the SP611E example documented in upstream banlanx2.py,
wrapped in its five-byte notification header. It is not a captured live reply.
"""

import importlib

import pytest
from homeassistant.components.light import ColorMode

from custom_components.uniled.const import DOMAIN
from custom_components.uniled.lib.ble.banlanx2 import SP611E
from custom_components.uniled.lib.const import (
    ATTR_HA_BRIGHTNESS,
    ATTR_HA_COLOR_MODE,
    ATTR_HA_RGB_COLOR,
    ATTR_HA_SUPPORTED_COLOR_MODES,
)
from custom_components.uniled.lib.features import LightStripFeature

STATUS_FRAME = bytes.fromhex(
    "53 43 01 17 17 "
    "01 00 be 02 ff 0a 48 00 00 ff 00 10 09 04 0b 14 1a 32 37 50 53 73 00"
)


@pytest.mark.asyncio
async def test_sp611e_status_exposes_rgb_not_color_temperature(device, coordinator):
    """The shared compatibility repair must preserve SP611E's RGB capabilities."""
    assert SP611E.parse_notifications(device, 1, bytearray(STATUS_FRAME)) is True
    light = importlib.import_module("custom_components.uniled.light")
    entity = light.UniledLightEntity(coordinator, device.master, LightStripFeature())
    assert entity.is_on is True
    assert entity.brightness == 255
    assert entity.rgb_color == (0, 0, 255)
    assert entity.color_mode == ColorMode.RGB
    assert entity.supported_color_modes == {ColorMode.RGB}
    assert ColorMode.COLOR_TEMP not in entity.supported_color_modes


@pytest.mark.asyncio
async def test_existing_domain_and_unique_id_are_preserved(device, coordinator):
    """Installing the fork must identify the same existing light, not a duplicate."""
    light = importlib.import_module("custom_components.uniled.light")
    entity = light.UniledLightEntity(coordinator, device.master, LightStripFeature())
    assert DOMAIN == "uniled"
    assert device.model_name == "SP611E"
    assert entity.unique_id == "_00:11:22:33:44:55_strip"
    assert entity.device_info["identifiers"] == {("uniled", "test-entry")}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("power", "expected"),
    [(True, b"\xa0\x62\x01\x01"), (False, b"\xa0\x62\x01\x00")],
)
async def test_sp611e_power_packets_are_unchanged(device, power, expected):
    assert SP611E.build_onoff_command(device, device.master, power) == expected


@pytest.mark.asyncio
async def test_sp611e_rgb_packet_preserves_brightness(device):
    device.master.set("effect_number", 0xBE)
    device.master.set(ATTR_HA_BRIGHTNESS, 128)
    assert SP611E.build_rgb_color_command(device, device.master, (10, 20, 30)) == [
        b"\xa0\x69\x04\x0a\x14\x1e\x80"
    ]
    assert device.master.get(ATTR_HA_RGB_COLOR) == (10, 20, 30)


@pytest.mark.asyncio
async def test_sp611e_solid_effect_packet_selects_rgb(device):
    assert SP611E.build_effect_command(device, device.master, "Solid Color") == (
        b"\xa0\x63\x01\xbe"
    )
    assert device.master.get(ATTR_HA_COLOR_MODE) == "rgb"


@pytest.mark.asyncio
async def test_legacy_mired_state_still_converts_to_kelvin(device, coordinator):
    """250 mired must remain 4000 K, never be mistaken for 250 K."""
    device.master.status.replace({"color_temp": 250})
    light = importlib.import_module("custom_components.uniled.light")
    entity = light.UniledLightEntity(coordinator, device.master, LightStripFeature())
    assert entity.color_temp == 250
    assert entity.color_temp_kelvin == 4000


@pytest.mark.asyncio
async def test_kelvin_state_has_precedence_over_legacy_mired(device, coordinator):
    device.master.status.replace({"color_temp": 250, "color_temp_kelvin": 5000})
    light = importlib.import_module("custom_components.uniled.light")
    entity = light.UniledLightEntity(coordinator, device.master, LightStripFeature())
    assert entity.color_temp_kelvin == 5000


@pytest.mark.parametrize("model_code", [0x0B, 0x1A, 0x1C, 0x1D, 0x8E, 0x8F])
def test_app_sp611e_model_codes_are_discovered_as_sp611e(model_code):
    """Codes the BanlanX app routes to its SP611E page must resolve to SP611E only."""
    from bleak.backends.device import BLEDevice
    from bleak.backends.scanner import AdvertisementData

    from custom_components.uniled.lib.ble.device import BANLANX_MANUFACTURER_ID
    from custom_components.uniled.lib.ble.models import UNILED_BLE_MODELS

    advertisement = AdvertisementData(
        local_name="SP611E",
        manufacturer_data={BANLANX_MANUFACTURER_ID: bytes([model_code, 0x10])},
        service_data={},
        service_uuids=["0000ffe0-0000-1000-8000-00805f9b34fb"],
        tx_power=None,
        rssi=-60,
        platform_data=(),
    )
    ble_device = BLEDevice("00:11:22:33:44:55", "SP611E", {})
    matches = [
        model.model_name
        for model in UNILED_BLE_MODELS
        if model.match_ble_device(ble_device, advertisement)
    ]
    assert matches == ["SP611E"]
