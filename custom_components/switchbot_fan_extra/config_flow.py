"""Config flow for the SwitchBot Circulator Fan Extra integration."""

from __future__ import annotations

import re
from typing import Any

from switchbot import SwitchbotModel, parse_advertisement_data
import voluptuous as vol

from homeassistant.components.bluetooth import async_discovered_service_info
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DOMAIN

ADDRESS_PATTERN = re.compile(r"([0-9A-F]{2}:){5}[0-9A-F]{2}")


def _title(address: str) -> str:
    return f"Circulator Fan {address.replace(':', '')[-4:]}"


class FanExtraConfigFlow(ConfigFlow, domain=DOMAIN):
    """Let the user pick a fan or enter its Bluetooth address."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the only step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            address = user_input[CONF_ADDRESS].strip().upper().replace("-", ":")
            if ADDRESS_PATTERN.fullmatch(address):
                await self.async_set_unique_id(address)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=_title(address), data={CONF_ADDRESS: address}
                )
            errors[CONF_ADDRESS] = "invalid_address"

        schema = vol.Schema(
            {
                vol.Required(CONF_ADDRESS): SelectSelector(
                    SelectSelectorConfig(
                        options=self._discovered_fans(),
                        custom_value=True,
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                )
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    @callback
    def _discovered_fans(self) -> list[SelectOptionDict]:
        """Return the Circulator Fans in range that are not set up yet."""
        configured = self._async_current_ids()
        fans: dict[str, SelectOptionDict] = {}
        for info in async_discovered_service_info(self.hass, connectable=True):
            address = info.address.upper()
            if address in configured or address in fans:
                continue
            parsed = parse_advertisement_data(info.device, info.advertisement)
            if parsed and parsed.data.get("modelName") == SwitchbotModel.CIRCULATOR_FAN:
                fans[address] = SelectOptionDict(
                    value=address, label=f"{_title(address)} ({address})"
                )
        return list(fans.values())
