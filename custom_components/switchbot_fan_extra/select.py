"""Select entities for the SwitchBot Circulator Fan."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import Enum

from switchbot.const.fan import (
    HorizontalOscillationAngle,
    NightLightState,
    VerticalOscillationAngle,
)
from switchbot.devices.fan import SwitchbotStandingFan

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import FanExtraConfigEntry
from .entity import FanExtraEntity

PARALLEL_UPDATES = 1


@dataclass(frozen=True, kw_only=True)
class FanSelectDescription(SelectEntityDescription):
    """Describe a select entity and the command behind it."""

    values: dict[str, Enum]
    select_fn: Callable[[SwitchbotStandingFan, Enum], Awaitable[bool]]


SELECTS = (
    FanSelectDescription(
        key="night_light",
        translation_key="night_light",
        # LEVEL_1 is the brighter level on this fan.
        values={
            "off": NightLightState.OFF,
            "soft": NightLightState.LEVEL_2,
            "bright": NightLightState.LEVEL_1,
        },
        select_fn=lambda fan, value: fan.set_night_light(value),
    ),
    FanSelectDescription(
        key="horizontal_angle",
        translation_key="horizontal_angle",
        values={
            "30": HorizontalOscillationAngle.ANGLE_30,
            "60": HorizontalOscillationAngle.ANGLE_60,
            "90": HorizontalOscillationAngle.ANGLE_90,
        },
        select_fn=lambda fan, value: fan.set_horizontal_oscillation_angle(value),
    ),
    FanSelectDescription(
        key="vertical_angle",
        translation_key="vertical_angle",
        values={
            "30": VerticalOscillationAngle.ANGLE_30,
            "60": VerticalOscillationAngle.ANGLE_60,
            "90": VerticalOscillationAngle.ANGLE_90,
        },
        select_fn=lambda fan, value: fan.set_vertical_oscillation_angle(value),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FanExtraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the select entities."""
    async_add_entities(FanSelect(entry, description) for description in SELECTS)


class FanSelect(FanExtraEntity, SelectEntity):
    """A fan setting with several options."""

    entity_description: FanSelectDescription
    _attr_current_option: str | None = None

    def __init__(
        self, entry: FanExtraConfigEntry, description: FanSelectDescription
    ) -> None:
        """Initialize the select entity."""
        super().__init__(entry, description)
        self._attr_options = list(description.values)

    async def async_added_to_hass(self) -> None:
        """Restore the last selected option."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in self.options:
            self._attr_current_option = last_state.state

    async def async_select_option(self, option: str) -> None:
        """Send the selected option to the fan."""
        description = self.entity_description
        value = description.values[option]
        await self._connection.async_send(lambda fan: description.select_fn(fan, value))
        self._attr_current_option = option
        self.async_write_ha_state()
