"""Test the config flow."""

from unittest.mock import MagicMock, patch

from switchbot import SwitchbotModel

from custom_components.switchbot_fan_extra.const import DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType

from .conftest import ADDRESS, COMPONENT


async def _start(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )


async def test_manual_address(hass):
    """An invalid address is refused, a valid one creates the entry."""
    result = await _start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"address": "nonsense"}
    )
    assert result["errors"] == {"address": "invalid_address"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"address": ADDRESS.lower()}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Circulator Fan EEFF"
    assert result["data"] == {"address": ADDRESS}


async def test_already_configured(hass, entry):
    """The same fan cannot be added twice."""
    result = await _start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"address": ADDRESS}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_only_circulator_fans_are_listed(hass):
    """Other SwitchBot devices do not show up in the list."""
    fan = MagicMock(address=ADDRESS)
    meter = MagicMock(address="11:22:33:44:55:66")

    def parse(device, advertisement):
        is_fan = device is fan.device
        model = SwitchbotModel.CIRCULATOR_FAN if is_fan else SwitchbotModel.METER
        return MagicMock(data={"modelName": model})

    with (
        patch(
            f"{COMPONENT}.config_flow.async_discovered_service_info",
            return_value=[fan, meter],
        ),
        patch(f"{COMPONENT}.config_flow.parse_advertisement_data", side_effect=parse),
    ):
        result = await _start(hass)
    options = result["data_schema"].schema["address"].config["options"]
    assert [option["value"] for option in options] == [ADDRESS]
