# Home Assistant Smart Heater Controller

## Overview

A custom Home Assistant integration that provides intelligent climate control for heaters connected via smart plugs. The integration creates native Climate entities that work with Home Assistant's built-in thermostat UI and automation system.

**Repository:** `github.com/boopdadm/ha-heater-controller`
**Distribution:** HACS (Home Assistant Community Store)
**License:** MIT

---

## Architecture

### Integration Type
- **Climate Platform** - Creates `climate.*` entities compatible with Home Assistant's native climate controls
- **Config Flow** - UI-based configuration stored in `config_entries`
- **YAML Support** - Optional YAML configuration for advanced users
- **No Auto-Discovery** - Users manually select entities during setup

### Entity Relationship
```
┌─────────────────────┐
│  Temperature Sensor │
│  (numeric sensor)   │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  climate.heater_xxx │ ← Custom Integration
│  (Climate Entity)   │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   Smart Plug        │
│   (switch.* entity) │
└─────────────────────┘
```

**Key Principle:** Each heater operates independently. One temperature sensor can control multiple heaters, but each heater has its own Climate entity with independent automation rules.

---

## Features

### Priority 1 (MVP - v0.1.0)

#### 1. Temperature-Based Climate Control
- User sets target temperature via HA UI
- Heater turns **ON** when temperature <= `target - hysteresis`
- Heater turns **OFF** when temperature >= `target + hysteresis`
- Hysteresis prevents rapid cycling (temperature-based, not time-based)

#### 2. Operating Modes
| Mode | Behavior |
|------|----------|
| `heat` (Auto) | Automatic temperature control based on target |
| `on` (Force On) | Heater always ON (override) |
| `off` (Force Off) | Heater always OFF (override) |
| `vacation` | Heater stays OFF; freeze protection remains active (see below) |

#### 3. Freeze Protection
- **Always active** - overrides all modes including `off` and `vacation`
- User-configurable threshold per heater (default: 5°C)
- When temperature drops below threshold, heater turns ON regardless of mode
- While in `vacation` mode, the heater runs ONLY for freeze protection (it turns off again once temperature rises back above the threshold + a small recovery margin, e.g. +1°C)

#### 4. Window/Door Open Detection
- Detects rapid temperature **drop** (rate of change, default: -0.4°C per minute, evaluated over a 5-minute sliding window)
- While a window-open event is active, the heater is held OFF in `heat` mode (pointless to heat with open window)
- User-configurable:
  - Enable/disable per heater
  - Temperature drop threshold (°C/minute)
  - Detection window (minutes, default: 5)
  - Recovery behavior: `auto` (resume heating when rate of drop subsides) or `manual` (requires user to switch the heater entity mode away and back)
- No notifications (by user decision)

#### 5. Fireplace Detection
- Detects rapid temperature **rise** (rate of change, default: +0.6°C per minute, evaluated over a 5-minute sliding window)
- While a fireplace event is active, the heater is held OFF in `heat` mode (room is heated by the fireplace)
- User-configurable:
  - Enable/disable per heater
  - Temperature rise threshold (°C/minute)
  - Detection window (minutes, default: 5)
  - Recovery behavior: `auto` or `manual` (same semantics as window detection)
- No notifications (by user decision)

#### 6. Multiple Independent Heaters
- Each heater configured separately via UI (separate config entry)
- Each heater has its own:
  - Temperature sensor association
  - Smart plug association
  - Target temperature
  - Hysteresis
  - Freeze protection threshold
  - Window/fireplace detection settings

### Priority 2 (Future)

#### 7. Data Logging & Visualization
- Home Assistant already records history of the temperature sensor, the plug switch state, and (if present) the power sensor — no extra logging needed in the integration
- **v0.2.0 approach**: recommended Lovelace cards using built-in cards (graph/history/statistics) over the existing entities
- **Later, if wanted**: a single combined custom card overlaying current temperature, target temperature, heater state, power consumption, and outdoor temperature forecast on one chart (decision deferred: built-in cards first, custom combined card only if the user wants one)

#### 8. Modes (Comfort/Eco)
- Pre-defined temperature profiles
- Quick switching between modes
- Skipped for now (by user decision)

#### 9. Weekly Schedule
- Hourly temperature targets / mode scheduling
- Skipped for now (by user decision)

#### 10. Presence Detection
- Auto-switch behavior when nobody home
- Skipped for now (by user decision)

#### 11. Weather Forecast Integration
- Pre-heating before cold snaps
- Skipped for now (by user decision); the weather entity is still stored in the config entry (optional field) for future use and for the forecast overlay in the graph

---

## Configuration

### UI Configuration (Config Flow)

Each heater instance is configured via a multi-step form:

**Step 1: Basic Information**
- Name (e.g., "Yourte Heater", "Bedroom Heater")

**Step 2: Entity Selection**
- Temperature sensor (required) - `sensor.*` with device class `temperature`
- Smart plug switch (required) - `switch.*`
- Power sensor (optional) - `sensor.*` with device class `power`
- Weather entity (optional) - `weather.*`

**Step 3: Climate Settings**
- Target temperature (default: 19.5°C)
- Hysteresis (default: 0.5°C)
- Min/Max target temperature limits

**Step 4: Safety Settings**
- Freeze protection threshold (default: 5°C)

**Step 5: Detection Settings**
- Window open detection: enabled (default on) + threshold + window + recovery
- Fireplace detection: enabled (default off) + threshold + window + recovery

### YAML Configuration (Optional)

```yaml
# configuration.yaml
heater_controller:
  heaters:
    - name: "Yourte Heater"
      temperature_sensor: sensor.sonoff_snzb_02d_temperature_2
      switch: switch.sonoff_s60zbtpf_2
      power_sensor: sensor.sonoff_s60zbtpf_2_power  # optional
      weather_entity: weather.home  # optional
      target_temp: 19.5
      hysteresis: 0.5
      freeze_threshold: 5.0
      window_detection:
        enabled: true
        threshold: -0.4   # °C per minute
        window: 5         # minutes
        recovery: auto
      fireplace_detection:
        enabled: false
        threshold: 0.6    # °C per minute
        window: 5
        recovery: auto
```

---

## Technical Implementation

### File Structure

```
ha-heater-controller/
├── custom_components/
│   └── heater_controller/
│       ├── __init__.py          # Integration setup
│       ├── climate.py           # Climate entity implementation
│       ├── config_flow.py       # UI configuration flow
│       ├── manifest.json        # Integration metadata
│       ├── const.py             # Constants
│       ├── coordinator.py       # DataUpdateCoordinator (sensor polling, detection state)
│       ├── detection.py         # Temperature rate-of-change detection
│       └── translations/
│           ├── en.json
│           └── fr.json
├── hacs.json                    # HACS configuration
├── README.md                    # Installation & usage guide
└── .github/
    └── workflows/
        └── validate.yaml        # HACS validation workflow
```

### Key Classes

#### `HeaterControllerClimateEntity`
Main climate entity class that:
- Extends `ClimateEntity` from Home Assistant
- Modes: `heat`, `on`, `off`, `vacation`
- Manages heater state based on temperature readings
- Implements hysteresis logic
- Monitors freeze protection (always active)
- Processes window/fireplace detection
- Exposes extra attributes: current sensor temperature, freeze protection state, window/fireplace detection state, power consumption (if sensor configured)

#### `TemperatureChangeDetector`
Helper class for detecting rapid temperature changes:
- Keeps a sliding window of (timestamp, temperature) samples
- Calculates rate of change (°C/minute)
- Flags `window_open` when rate < -threshold, `fireplace` when rate > +threshold
- Events deactivate when the rate of change subsides (for `auto` recovery)

#### `HeaterCoordinator`
DataUpdateCoordinator that:
- Subscribes to state changes of the temperature sensor (no fixed polling)
- Feeds samples into the detectors
- Updates the climate entity attributes
- Re-evaluates heater on/off decision on each new sample

### Control Logic (per new temperature sample)

```
target = configured target temperature
h = hysteresis
freeze_on = temp < freeze_threshold
freeze_off = freeze_on and temp >= freeze_threshold + RECOVERY_MARGIN (1°C)

if freeze_on:                       # highest priority, always
    heater -> ON
elif mode == off:
    heater -> OFF
elif mode == vacation:
    heater -> OFF                   # only freeze protection can turn it on
elif mode == on:
    heater -> ON
elif mode == heat:
    if window_open_active:          # hold off while window open
        heater -> OFF
    elif fireplace_active:          # hold off while fireplace active
        heater -> OFF
    elif temp <= target - h:
        heater -> ON
    elif temp >= target + h:
        heater -> OFF
    # else: keep current state (hysteresis band)
```

### State / Priority Summary

| Priority | Condition | Result |
|----------|-----------|--------|
| 1 | temp < freeze_threshold | ON (all modes) |
| 2 | mode = off or vacation | OFF |
| 3 | mode = on | ON |
| 4 | mode = heat, window/fireplace active | OFF (hold) |
| 5 | mode = heat, temp in [target-h, target+h] | keep current state |
| 6 | mode = heat, temp < target-h | ON |
| 7 | mode = heat, temp > target+h | OFF |

---

## Dashboard Integration

### Native Climate Card
The integration works with Home Assistant's built-in climate card:

```yaml
type: thermostat
entity: climate.yourte_heater
```

The `vacation` mode will appear as an additional preset/operation mode in the thermostat card.

### Suggested Dashboard (built-in cards only)

```yaml
type: vertical-stack
cards:
  - type: thermostat
    entity: climate.yourte_heater
  - type: graph
    entities:
      - sensor.sonoff_snzb_02d_temperature_2
      - switch.sonoff_s60zbtpf_2
      - sensor.sonoff_s60zbtpf_2_power   # if available
  - type: weather-forecast
    entity: weather.home
```

A custom combined card (temp + target + power + outdoor forecast in one chart) remains a later option; built-in cards are the v0.2.0 default.

---

## User Permissions

- Relies on Home Assistant's native user/admin permissions
- No custom permission system
- All users with access to the entity can control it
- Admin-only settings can be enforced via HA user groups

---

## Installation

### Via HACS (Recommended)

1. Open HACS in Home Assistant
2. Click "Custom Repositories"
3. Add repository: `https://github.com/boopdadm/ha-heater-controller`
4. Category: "Integration"
5. Install
6. Restart Home Assistant
7. Settings -> Devices & Services -> Add Integration -> "Smart Heater Controller"

### Manual Installation

1. Copy `custom_components/heater_controller/` to `<config_dir>/custom_components/`
2. Restart Home Assistant
3. Configure via UI or YAML

---

## Testing Requirements

### Unit Tests
- Control logic priority table (freeze > off/vacation > on > heat)
- Hysteresis logic (on/off thresholds, keep-state in band)
- Freeze protection override (including vacation mode)
- Window detection algorithm (rate threshold, window, auto/manual recovery)
- Fireplace detection algorithm

### Integration Tests
- End-to-end climate control loop with a mocked sensor/switch
- Config flow validation (entity selection, defaults)

### Manual Testing Checklist
- [ ] Temperature-based on/off cycling around target
- [ ] Manual mode override (on/off)
- [ ] Vacation mode (off except freeze)
- [ ] Freeze protection activation
- [ ] Window detection trigger & recovery
- [ ] Fireplace detection trigger & recovery
- [ ] Multiple independent heaters
- [ ] Power sensor attribute display
- [ ] French translations

---

## Future Enhancements (Backlog)

1. **Comfort/Eco Modes** - Pre-defined temperature profiles
2. **Weekly Schedule** - Time-based target temperatures
3. **Presence Detection** - Auto-eco when away
4. **Weather Integration** - Pre-heat before cold snaps
5. **Energy Monitoring** - Cost tracking, efficiency reports
6. **Combined visualization card** - single chart with temp/target/power/outdoor forecast
7. **Machine Learning** - Learn thermal characteristics of room
8. **Mobile Notifications** - (explicitly deferred by user; may be revisited)

---

## Decisions Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-12-05 | Climate platform integration | Native HA UI, modes, thermostat card |
| 2026-12-05 | Temperature-based hysteresis (not time-based) | User choice; simpler and sufficient |
| 2026-12-05 | No coupling between heaters | Each heater controlled independently |
| 2026-12-05 | Freeze protection overrides all modes | Safety first |
| 2026-12-05 | Skip Comfort/Eco modes, weekly schedule, presence, weather preheat for now | Defer to later versions |
| 2026-12-05 | No notifications | User decision |
| 2026-12-05 | Vacation mode added (freeze protection only) | User request |
| 2026-12-05 | Power graph via built-in cards first | Simpler; custom combined card deferred |
| 2026-12-05 | HACS distribution, public repo, no auto-discovery | User choices |
| 2026-12-05 | UI config flow + optional YAML | Both requested |

## Implementation Log

| Date | File | Status | Notes |
|------|------|--------|-------|
| 2026-12-05 | `manifest.json` | ✅ | Integration metadata |
| 2026-12-05 | `const.py` | ✅ | Constants and defaults |
| 2026-12-05 | `config_flow.py` | ✅ | UI wizard for config and options |
| 2026-12-05 | `coordinator.py` | ✅ | DataUpdateCoordinator skeleton |
| 2026-12-05 | `detection.py` | ✅ | TemperatureChangeDetector class |
| 2026-12-05 | `climate.py` | ✅ | HeaterControllerClimateEntity with priority table |
| 2026-12-05 | `__init__.py` | ✅ | Entry point, setup/teardown |
| 2026-12-05 | `translations/en.json` | ✅ | English strings |
| 2026-12-05 | `translations/fr.json` | ✅ | French strings |
| 2026-12-05 | `hacs.json` | ✅ | HACS distribution metadata |
| 2026-12-05 | `.github/workflows/validate.yaml` | ✅ | HACS validation workflow |
| 2026-12-05 | `.github/workflows/deploy.yaml` | ✅ | Deploy via rsync (placeholder) |
| 2026-12-05 | `README.md` | ✅ | Installation and usage guide |
| 2026-12-05 | `SPECIFICATION.md` | ✅ | Full feature spec with decisions log |

---

## References

- [Home Assistant Climate Platform](https://developers.home-assistant.io/docs/core/integration/)
- [Home Assistant Config Flow](https://developers.home-assistant.io/docs/async_detailed_GUIDE_config_entries_config_flow_handler/)
- [HACS Documentation](https://hacs.xyz/docs/publish/start)
- [Home Assistant Integration Architecture](https://developers.home-assistant.io/docs/architecture_index/)
