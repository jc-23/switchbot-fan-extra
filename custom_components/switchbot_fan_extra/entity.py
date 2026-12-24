"""Base entity for the SwitchBot Circulator Fan Extra integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.restore_state import RestoreEntity

from . import FanExtraConfigEntry


class FanExtraEntity(RestoreEntity):
    """An entity that remembers the last value it sent.

    The fan's own state is not read back, so the state is always assumed.
    """

    _attr_assumed_state = True
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self, entry: FanExtraConfigEntry, description: EntityDescription
    ) -> None:
        """Initialize the entity."""
        self.entity_description = description
        self._connection = entry.runtime_data
        address = self._connection.address
        self._attr_unique_id = f"{address}_{description.key}"
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, address)},
            manufacturer="SwitchBot",
            model="Circulator Fan",
            name=entry.title,
        )
