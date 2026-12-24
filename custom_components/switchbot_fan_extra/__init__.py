"""Extra controls for the SwitchBot Circulator Fan over Bluetooth."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant

from .device import FanConnection

PLATFORMS = [Platform.SELECT, Platform.SWITCH]

type FanExtraConfigEntry = ConfigEntry[FanConnection]


async def async_setup_entry(hass: HomeAssistant, entry: FanExtraConfigEntry) -> bool:
    """Set up a fan from a config entry."""
    entry.runtime_data = FanConnection(hass, entry.data[CONF_ADDRESS])
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FanExtraConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
