"""Bluetooth access to the fan."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

from bleak.exc import BleakError
from switchbot import SwitchbotOperationError
from switchbot.devices.fan import SwitchbotStandingFan

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN

type FanCommand = Callable[[SwitchbotStandingFan], Awaitable[bool]]


class FanConnection:
    """Send commands to one fan, one at a time.

    PySwitchbot only offers the extra commands on its Standing Fan class. The
    Circulator Fan accepts the same commands, so that class is used here.
    """

    def __init__(self, hass: HomeAssistant, address: str) -> None:
        """Initialize the connection."""
        self._hass = hass
        self._lock = asyncio.Lock()
        self.address = address

    async def async_send(self, command: FanCommand) -> None:
        """Run a command on the fan and raise if it did not succeed."""
        async with self._lock:
            # Looked up for every command, so that a stale Bluetooth device is
            # never used after a long pause.
            ble_device = bluetooth.async_ble_device_from_address(
                self._hass, self.address, connectable=True
            )
            if ble_device is None:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="not_reachable",
                    translation_placeholders={"address": self.address},
                )
            try:
                success = await command(SwitchbotStandingFan(ble_device))
            except (SwitchbotOperationError, BleakError, TimeoutError) as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="command_failed",
                    translation_placeholders={"error": str(err)},
                ) from err
        if not success:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="command_rejected"
            )
