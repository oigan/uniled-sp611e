"""Offline fixtures: real UniLED models/entities without radio or network I/O."""

import socket
from types import MappingProxyType, SimpleNamespace

import pytest
import pytest_asyncio
from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData
from bleak_retry_connector import BleakClientWithServiceCache

from custom_components.uniled.lib.ble.device import UniledBleDevice


@pytest.fixture(autouse=True)
def prohibit_external_io(monkeypatch):
    """Fail closed if a regression test tries to reach a network or BLE device."""
    async def no_bluetooth(*args, **kwargs):
        raise AssertionError("Bluetooth I/O is forbidden in offline tests")

    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex

    def no_network(self, address):
        if self.family != socket.AF_UNIX:
            raise AssertionError("Network I/O is forbidden in offline tests")
        return original_connect(self, address)

    def no_network_ex(self, address):
        if self.family != socket.AF_UNIX:
            raise AssertionError("Network I/O is forbidden in offline tests")
        return original_connect_ex(self, address)

    monkeypatch.setattr(BleakClientWithServiceCache, "connect", no_bluetooth)
    monkeypatch.setattr(BleakScanner, "start", no_bluetooth)
    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.setattr(socket.socket, "connect_ex", no_network_ex)


@pytest_asyncio.fixture
async def device():
    """Construct the real SP611E implementation using metadata only."""
    return UniledBleDevice(
        MappingProxyType({}),
        BLEDevice("00:11:22:33:44:55", "SP611E", {}),
        AdvertisementData(
            local_name="SP611E",
            manufacturer_data={20563: b"\x04\x10"},
            service_data={},
            service_uuids=["0000ffe0-0000-1000-8000-00805f9b34fb"],
            tx_power=None,
            rssi=-60,
            platform_data=(),
        ),
        model_name="SP611E",
    )


@pytest.fixture
def coordinator(device):
    """Provide only the coordinator metadata needed to construct a real entity."""
    return SimpleNamespace(
        device=device,
        entry=SimpleNamespace(unique_id="00:11:22:33:44:55", entry_id="test-entry"),
        last_update_success=True,
    )
