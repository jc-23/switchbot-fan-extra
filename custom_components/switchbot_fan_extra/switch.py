"""Switch entities for the SwitchBot Circulator Fan."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from switchbot.devices.fan import SwitchbotStandingFan

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FanExtraConfigEntry
from .entity import FanExtraEntity

PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class FanSwitchDescription(SwitchEntityDescription):
    """Describe a switch entity and the command behind it."""

    switch_fn: Callable[[SwitchbotStandingFan, bool], Awaitable[bool]]


SWITCHES = (
    FanSwitchDescription(
        key="vertical_oscillation",
        translation_key="vertical_oscillation",
        switch_fn=lambda fan, on: fan.set_vertical_oscillation(on),
    ),
    FanSwitchDescription(
        key="child_lock",
        translation_key="child_lock",
        switch_fn=lambda fan, on: fan.set_child_lock(on),
    ),
    FanSwitchDescription(
        key="display",
        translation_key="display",
        switch_fn=lambda fan, on: fan.set_display(on),
    ),
    FanSwitchDescription(
        key="sound",
        translation_key="sound",
        switch_fn=lambda fan, on: fan.set_sound(on),
    ),
    FanSwitchDescription(
        key="auto_recenter",
        translation_key="auto_recenter",
        switch_fn=lambda fan, on: fan.set_auto_recenter(on),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FanExtraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the switch entities."""
    async_add_entities(FanSwitch(entry, description) for description in SWITCHES)


class FanSwitch(FanExtraEntity, SwitchEntity):
    """A fan setting that is on or off."""

    entity_description: FanSwitchDescription
    _attr_is_on: bool | None = None

    async def async_added_to_hass(self) -> None:
        """Restore the last sent state."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in (STATE_ON, STATE_OFF):
            self._attr_is_on = last_state.state == STATE_ON

    async def _async_switch(self, on: bool) -> None:
        description = self.entity_description
        await self._connection.async_send(lambda fan: description.switch_fn(fan, on))
        self._attr_is_on = on
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the setting on."""
        await self._async_switch(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the setting off."""
        await self._async_switch(False)
