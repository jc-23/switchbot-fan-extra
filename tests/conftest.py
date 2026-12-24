"""Shared fixtures."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.switchbot_fan_extra.const import DOMAIN

ADDRESS = "AA:BB:CC:DD:EE:FF"
COMPONENT = "custom_components.switchbot_fan_extra"


@pytest.fixture(autouse=True)
def _integration(enable_custom_integrations, enable_bluetooth):
    """Load the integration from this repository with a mocked Bluetooth stack."""


@pytest.fixture
def entry(hass):
    """Return a config entry that is added but not set up."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Circulator Fan EEFF",
        unique_id=ADDRESS,
        data={"address": ADDRESS},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
def ble_device():
    """Put the fan in Bluetooth range."""
    with patch(
        f"{COMPONENT}.device.bluetooth.async_ble_device_from_address",
        return_value=MagicMock(),
    ) as mock:
        yield mock


@pytest.fixture
def send_command(ble_device):
    """Record the raw commands sent to the fan and acknowledge them."""
    with (
        patch(
            "switchbot.devices.fan.SwitchbotStandingFan._send_command",
            new=AsyncMock(return_value=b"\x01"),
        ) as mock,
        patch("switchbot.devices.fan.SwitchbotStandingFan.update", new=AsyncMock()),
    ):
        yield mock
