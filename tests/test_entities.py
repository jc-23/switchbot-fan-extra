"""Test the entities and the commands they send."""

from bleak.exc import BleakError
import pytest
from pytest_homeassistant_custom_component.common import mock_restore_cache

from custom_components.switchbot_fan_extra.const import DOMAIN
from homeassistant.core import State
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import ADDRESS


async def _setup(hass, entry):
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _entity_id(hass, platform, key):
    entity_id = er.async_get(hass).async_get_entity_id(
        platform, DOMAIN, f"{ADDRESS}_{key}"
    )
    assert entity_id
    return entity_id


@pytest.mark.parametrize(
    ("key", "on", "off"),
    [
        ("vertical_oscillation", "570f410201ff01", "570f410201ff02"),
        ("child_lock", "570f410701", "570f410702"),
        ("display", "570f41050101FFFF", "570f41050102FFFF"),
        ("sound", "570f41060164", "570f41060100"),
        ("auto_recenter", "570f4102050101", "570f4102050202"),
    ],
)
async def test_switch(hass, entry, send_command, key, on, off):
    """Switches send the bytes that were confirmed on a real fan."""
    await _setup(hass, entry)
    entity_id = _entity_id(hass, "switch", key)
    assert hass.states.get(entity_id).state == "unknown"
    for service, command, state in (("turn_on", on, "on"), ("turn_off", off, "off")):
        send_command.reset_mock()
        await hass.services.async_call(
            "switch", service, {"entity_id": entity_id}, blocking=True
        )
        assert send_command.call_args_list[0].args[0].lower() == command.lower()
        assert hass.states.get(entity_id).state == state


@pytest.mark.parametrize(
    ("key", "option", "command"),
    [
        ("night_light", "off", "570f41050200FFFF"),
        ("night_light", "bright", "570f41050201FFFF"),
        ("night_light", "soft", "570f41050202FFFF"),
        ("horizontal_angle", "30", "570f4102021EFFFFFF"),
        ("horizontal_angle", "90", "570f4102025AFFFFFF"),
        ("vertical_angle", "60", "570f410202FFFF3CFF"),
        ("vertical_angle", "90", "570f410202FFFF5FFF"),
    ],
)
async def test_select(hass, entry, send_command, key, option, command):
    """Selects send the matching command and keep the option."""
    await _setup(hass, entry)
    entity_id = _entity_id(hass, "select", key)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": entity_id, "option": option},
        blocking=True,
    )
    assert send_command.call_args_list[0].args[0].lower() == command.lower()
    assert hass.states.get(entity_id).state == option


async def test_not_reachable(hass, entry, ble_device):
    """A fan out of range raises an error and leaves the state alone."""
    ble_device.return_value = None
    await _setup(hass, entry)
    entity_id = _entity_id(hass, "switch", "display")
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": entity_id}, blocking=True
        )
    assert err.value.translation_key == "not_reachable"
    assert hass.states.get(entity_id).state == "unknown"


@pytest.mark.parametrize(
    ("behavior", "key"),
    [
        ({"side_effect": BleakError("boom")}, "command_failed"),
        ({"return_value": b"\x05"}, "command_rejected"),
    ],
)
async def test_command_errors(hass, entry, send_command, behavior, key):
    """Failed and rejected commands raise an error."""
    send_command.configure_mock(**behavior)
    await _setup(hass, entry)
    entity_id = _entity_id(hass, "switch", "display")
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": entity_id}, blocking=True
        )
    assert err.value.translation_key == key
    assert hass.states.get(entity_id).state == "unknown"


async def test_existing_entity_ids_are_kept(hass, entry):
    """Entities from the old YAML setup keep their entity IDs and last state."""
    registry = er.async_get(hass)
    old = registry.async_get_or_create(
        "select", DOMAIN, f"{ADDRESS}_night_light", suggested_object_id="nachtlicht"
    )
    mock_restore_cache(hass, [State(old.entity_id, "bright")])
    await _setup(hass, entry)
    assert _entity_id(hass, "select", "night_light") == "select.nachtlicht"
    assert registry.async_get("select.nachtlicht").config_entry_id == entry.entry_id
    assert hass.states.get("select.nachtlicht").state == "bright"


async def test_old_option_is_not_restored(hass, entry):
    """An option that no longer exists is ignored."""
    old = er.async_get(hass).async_get_or_create(
        "select", DOMAIN, f"{ADDRESS}_night_light"
    )
    mock_restore_cache(hass, [State(old.entity_id, "hell")])
    await _setup(hass, entry)
    assert hass.states.get(old.entity_id).state == "unknown"


async def test_device_and_unload(hass, entry):
    """All entities share the Bluetooth device, and the entry unloads."""
    await _setup(hass, entry)
    registry = er.async_get(hass)
    device = dr.async_get(hass).async_get(
        registry.async_get(_entity_id(hass, "switch", "display")).device_id
    )
    assert device.connections == {(dr.CONNECTION_BLUETOOTH, ADDRESS)}
    entities = er.async_entries_for_device(registry, device.id)
    assert len(entities) == 8
    assert await hass.config_entries.async_unload(entry.entry_id)
