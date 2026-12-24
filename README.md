# SwitchBot Circulator Fan Extra

<img src="custom_components/switchbot_fan_extra/brand/icon.png" alt="Fan icon with a plus sign" width="128">

A Home Assistant integration that adds the SwitchBot Circulator Fan controls
missing from the official
[SwitchBot Bluetooth integration](https://www.home-assistant.io/integrations/switchbot).
It talks to the fan directly over Bluetooth. No hub and no cloud account are
needed.

This is an unofficial project and is not affiliated with SwitchBot.

## What you get

| Entity | Type | Options |
| --- | --- | --- |
| Night light | Select | Off, soft, bright |
| Horizontal angle | Select | 30°, 60°, 90° |
| Vertical angle | Select | 30°, 60°, 90° |
| Vertical oscillation | Switch | On, off |
| Child lock | Switch | On, off |
| Display | Switch | On, off |
| Button sound | Switch | On, off |
| Auto-recenter | Switch | On, off |

Power, speed, modes and horizontal oscillation are not included. Use the
official integration for those; both can run side by side.

## Requirements

- Home Assistant 2026.10.4 or newer
- A Bluetooth adapter or a
  [Bluetooth proxy](https://www.home-assistant.io/integrations/bluetooth/#remote-adapters-bluetooth-proxies)
  that supports active connections, within range of the fan
- A SwitchBot Circulator Fan. The Circulator Fan Pro uses an encrypted protocol
  and is not supported.

## Installation

### HACS / Marketplace

1. Open the menu (**⋮**) and choose **Custom repositories**.
2. Add `https://github.com/jc-23/switchbot-fan-extra` with the type
   **Integration**.
3. Download **SwitchBot Circulator Fan Extra** and restart Home Assistant.

### Manual

Copy `custom_components/switchbot_fan_extra` into the `custom_components`
folder of your Home Assistant configuration and restart Home Assistant.

## Setup

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **SwitchBot Circulator Fan Extra**.
3. Pick your fan. If it is not listed, enter its Bluetooth address. The
   SwitchBot app shows it in the device information.

## Good to know

- **States are assumed.** The integration sends commands but does not read the
  fan's settings. Changes made with the remote or the app do not show up in
  Home Assistant. The last value sent is kept across restarts.
- **One Bluetooth connection at a time.** If a command fails while the SwitchBot
  app is open, close the app and try again.
- **Out of range or without power,** a command fails with an error message and
  the entity keeps its previous state.

## Development

The tests need Python 3.14:

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest
ruff check . && ruff format --check .
```

## Credits

The Bluetooth protocol comes from
[pySwitchbot](https://github.com/sblibs/pySwitchbot).

## Related projects

- [home-assistant](https://github.com/jc-23/home-assistant): blueprints for DWD
  weather warnings on AWTRIX displays
- [ha-addons](https://github.com/jc-23/ha-addons): Home Assistant add-ons,
  including a bridge for MAX! thermostats
- [MaraX_HomeAssistant](https://github.com/jc-23/MaraX_HomeAssistant): shot
  timer and monitor for the Lelit MaraX

## License

[MIT](LICENSE)
