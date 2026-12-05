# Smart Heater Controller for Home Assistant

Custom [Home Assistant](https://www.home-assistant.io/) integration that controls heaters
connected to smart plugs, driven by temperature sensors.

It creates a native **Climate entity** per heater, so you get the standard thermostat UI
(set the target temperature, watch the current temperature, switch operating modes) without
any YAML automations.

## Features

- **Automatic temperature control** with configurable hysteresis (default ±0.5 °C)
- **Operating modes**: `heat` (auto), `on` (forced on), `off` (forced off), `vacation`
- **Freeze protection**: always active — turns the heater on below a configurable threshold,
  even in `off`/`vacation` mode
- **Window/door detection**: holds heating off while the room cools rapidly (open window)
- **Fireplace detection**: holds heating off while the room warms rapidly (fire going)
- **Multiple independent heaters**, each with its own sensor, plug, and settings
- **Power monitoring**: optionally displays the plug's power consumption
- French and English translations

## Requirements

- Home Assistant 2024.10 or newer
- A temperature sensor (e.g. a Zigbee temperature/humidity sensor)
- A smart plug exposed as a `switch` entity (e.g. a Zigbee plug)
- Optional: a power sensor (`sensor.*` with device class `power`) for the plug
- Optional: a weather entity (`weather.*`) for future forecast features

## Installation (via HACS)

1. In Home Assistant, open **HACS**
2. Go to **Integrations** (or "Custom Repositories" if not yet added) and add this repository:
   `https://github.com/boopdadm/ha-heater-controller`
3. Find **Smart Heater Controller** and click **Install**
4. Restart Home Assistant
5. Go to **Settings → Devices & Services → Add Integration** and search for
   "Smart Heater Controller"
6. Follow the wizard: name the heater, select its temperature sensor and smart plug,
   then tune the settings

## Installation (manual)

1. Copy the `custom_components/heater_controller/` directory into your
   Home Assistant configuration folder, i.e. `<config_dir>/custom_components/`
2. Restart Home Assistant
3. Add the integration from the UI (Settings → Devices & Services → Add Integration)

## How it works

For each new temperature reading from the configured sensor, the integration applies this
priority table:

| Priority | Condition                          | Action       |
|----------|------------------------------------|--------------|
| 1        | temp < freeze threshold            | heater ON    |
| 2        | mode is `off` or `vacation`        | heater OFF   |
| 3        | mode is `on`                       | heater ON    |
| 4        | mode is `heat`, window/fireplace detected | heater OFF (hold) |
| 5        | mode is `heat`, temp in [target−h, target+h] | keep state |
| 6        | mode is `heat`, temp < target−h    | heater ON    |
| 7        | mode is `heat`, temp > target+h    | heater OFF   |

`h` is the hysteresis. The hysteresis band prevents the heater from switching on/off
rapidly.

## Development

See [SPECIFICATION.md](SPECIFICATION.md) for the full specification and decisions log.

## License

MIT
