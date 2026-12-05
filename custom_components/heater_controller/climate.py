"""Climate entity for the Smart Heater Controller integration."""

from __future__ import annotations

import logging
import time

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    ATTR_FIREPLACE_ACTIVE,
    ATTR_FREEZE_PROTECTION_ACTIVE,
    ATTR_POWER_CONSUMPTION,
    ATTR_WINDOW_OPEN,
    CONF_FIREPLACE_DETECTION_ENABLED,
    CONF_FIREPLACE_RECOVERY,
    CONF_FIREPLACE_THRESHOLD,
    CONF_FIREPLACE_WINDOW,
    CONF_FREEZE_THRESHOLD,
    CONF_HYSTERESIS,
    CONF_NAME,
    CONF_POWER_SENSOR,
    CONF_SWITCH,
    CONF_TEMP_SENSOR,
    CONF_TARGET_TEMP,
    CONF_WEATHER_ENTITY,
    CONF_WINDOW_DETECTION_ENABLED,
    CONF_WINDOW_RECOVERY,
    CONF_WINDOW_THRESHOLD,
    CONF_WINDOW_WINDOW,
    DEFAULT_FREEZE_THRESHOLD,
    DEFAULT_HYSTERESIS,
    DEFAULT_TARGET_TEMP,
    DOMAIN,
    FREEZE_RECOVERY_MARGIN,
    MODE_HEAT,
    MODE_OFF,
    MODE_ON,
    MODE_VACATION,
    RECOVERY_AUTO,
)
from .coordinator import HeaterControllerCoordinator
from .detection import TemperatureChangeDetector

_LOGGER = logging.getLogger(__name__)

# ClimateEntityFeature
SUPPORT_FEATURES = ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the climate entity from a config entry."""
    _LOGGER.debug("Setting up climate entity from config entry: %s", entry.entry_id)

    data = entry.data
    _LOGGER.debug("Config data: %s", data)

    coordinator = HeaterControllerCoordinator(
        hass,
        data[CONF_NAME],
        data[CONF_TEMP_SENSOR],
        data[CONF_SWITCH],
        data.get(CONF_POWER_SENSOR),
        data.get(CONF_WEATHER_ENTITY),
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    entity = HeaterControllerClimateEntity(
        entry.entry_id,
        data,
        coordinator,
    )
    _LOGGER.debug("Creating climate entity: %s", entity.entity_id)
    async_add_entities([entity])


class HeaterControllerClimateEntity(ClimateEntity, RestoreEntity):
    """Represents a Smart Heater Controller climate entity."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_supported_features = SUPPORT_FEATURES | ClimateEntityFeature.PRESET_MODE
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.HEAT, HVACMode.OFF]
    _attr_preset_modes = [MODE_ON, MODE_OFF, MODE_VACATION, "none"]
    _attr_hvac_mode = HVACMode.OFF
    _attr_preset_mode = "none"
    _attr_min_temp = 5.0
    _attr_max_temp = 30.0
    _attr_target_temperature_step = 0.5

    def __init__(
        self,
        entry_id: str,
        config: dict,
        coordinator: HeaterControllerCoordinator,
    ) -> None:
        """Initialize the climate entity."""
        self.entry_id = entry_id
        self._config = config
        self.coordinator = coordinator
        self._mode = MODE_HEAT  # Default to auto/heat mode

        # Configuration values
        self._temp_sensor = config[CONF_TEMP_SENSOR]
        self._switch = config[CONF_SWITCH]
        self._power_sensor = config.get(CONF_POWER_SENSOR)
        self._weather_entity = config.get(CONF_WEATHER_ENTITY)

        self._target_temp = config.get(CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP)
        self._hysteresis = config.get(CONF_HYSTERESIS, DEFAULT_HYSTERESIS)
        self._freeze_threshold = config.get(CONF_FREEZE_THRESHOLD, DEFAULT_FREEZE_THRESHOLD)

        # Detection settings
        self._window_enabled = config.get(CONF_WINDOW_DETECTION_ENABLED, True)
        self._window_threshold = config.get(CONF_WINDOW_THRESHOLD, -0.4)
        self._window_window = config.get(CONF_WINDOW_WINDOW, 5)
        self._window_recovery = config.get(CONF_WINDOW_RECOVERY, RECOVERY_AUTO)

        self._fireplace_enabled = config.get(CONF_FIREPLACE_DETECTION_ENABLED, False)
        self._fireplace_threshold = config.get(CONF_FIREPLACE_THRESHOLD, 0.6)
        self._fireplace_window = config.get(CONF_FIREPLACE_WINDOW, 5)
        self._fireplace_recovery = config.get(CONF_FIREPLACE_RECOVERY, RECOVERY_AUTO)

        # Set unique ID for entity management
        self._attr_unique_id = f"{entry_id}_heater"

        # Detectors
        self._window_detector = TemperatureChangeDetector(
            f"{self._config[CONF_NAME]}_window",
            self._window_threshold,
            self._window_window,
            self._window_recovery,
        )
        self._fireplace_detector = TemperatureChangeDetector(
            f"{self._config[CONF_NAME]}_fireplace",
            self._fireplace_threshold,
            self._fireplace_window,
            self._fireplace_recovery,
        )

        # Internal state
        self._current_temp: float | None = None
        self._heater_state: bool = False
        self._freeze_active: bool = False
        self._window_active: bool = False
        self._fireplace_active: bool = False
        self._mode = MODE_HEAT  # Default to heat/auto mode
        self._current_temp: float | None = None
        self._heater_state: bool = False
        self._freeze_active: bool = False
        self._window_active: bool = False
        self._fireplace_active: bool = False
        self._mode = MODE_HEAT  # Default to heat mode

    async def async_added_to_hass(self) -> None:
        """Called when entity is added to hass."""
        await super().async_added_to_hass()

        # Track temperature sensor changes
        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                self._temp_sensor,
                self._async_temp_changed,
            )
        )

        # Track switch state changes
        self.async_on_remove(
            async_track_state_change_event(
                self.hass,
                self._switch,
                self._async_switch_changed,
            )
        )

        # Optionally track power sensor
        if self._power_sensor:
            self.async_on_remove(
                async_track_state_change_event(
                    self.hass,
                    self._power_sensor,
                    self._async_power_changed,
                )
            )

        # Restore state if available
        if last_state := await self.async_get_last_state():
            if last_state.attributes.get(ATTR_TEMPERATURE):
                self._target_temp = float(last_state.attributes[ATTR_TEMPERATURE])
            if last_state.state in [HVACMode.HEAT.value, HVACMode.OFF.value]:
                self._attr_hvac_mode = last_state.state

    @callback
    def _async_temp_changed(self, event) -> None:
        """Handle temperature sensor changes."""
        new_state = event.data.get("new_state")
        if new_state is None or new_state.state is None:
            return

        try:
            temp = float(new_state.state)
        except (ValueError, TypeError):
            _LOGGER.warning("Invalid temperature from sensor: %s", new_state.state)
            return

        self._current_temp = temp

        # Update detectors
        self._window_active = self._window_enabled and self._window_detector.add_sample(temp)
        if self._fireplace_enabled:
            self._fireplace_active = self._fireplace_detector.add_sample(temp)
        else:
            self._fireplace_active = False

        # Check freeze protection
        self._freeze_active = temp < self._freeze_threshold

        # Update heater state
        self._update_heater_state()

        self.async_write_ha_state()

    @callback
    def _async_switch_changed(self, event) -> None:
        """Handle switch state changes."""
        new_state = event.data.get("new_state")
        if new_state is None:
            return

        self._heater_state = new_state.state == "on"

    @callback
    def _async_power_changed(self, event) -> None:
        """Handle power sensor changes."""
        new_state = event.data.get("new_state")
        if new_state is None or new_state.state is None:
            return

        try:
            power = float(new_state.state)
        except (ValueError, TypeError):
            return

        self.coordinator.power_consumption = power

    def _update_heater_state(self) -> None:
        """Update the heater state based on current conditions."""
        # Priority 1: Freeze protection (always active)
        if self._freeze_active:
            self._heater_state = True
            self._mode = "freeze_protect"
            return

        # Priority 2: Mode override
        if self._mode == MODE_OFF or self._mode == MODE_VACATION:
            self._heater_state = False
            return

        if self._mode == MODE_ON:
            self._heater_state = True
            return

        # Priority 3: Heat mode with detection
        if self._mode == MODE_HEAT:
            if self._window_active or self._fireplace_active:
                self._heater_state = False
                return

            # Hysteresis band: [target - hysteresis, target + hysteresis]
            if self._current_temp is not None:
                if self._current_temp <= self._target_temp - self._hysteresis:
                    self._heater_state = True
                elif self._current_temp >= self._target_temp + self._hysteresis:
                    self._heater_state = False
                # else: keep current state

        self._mode = MODE_HEAT

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode."""
        if hvac_mode == HVACMode.HEAT:
            self._mode = MODE_HEAT
        else:
            self._mode = MODE_OFF

        # Update state immediately
        self._update_heater_state()
        self.async_write_ha_state()

        # Apply the state to the switch
        await self._apply_heater_state()

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        if preset_mode not in [MODE_ON, MODE_OFF, MODE_VACATION]:
            _LOGGER.warning("Invalid preset mode: %s", preset_mode)
            return

        self._mode = preset_mode
        self._update_heater_state()
        self.async_write_ha_state()
        await self._apply_heater_state()

    async def async_set_temperature(self, **kwargs) -> None:
        """Set new target temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return

        self._target_temp = temperature
        self._update_heater_state()
        self.async_write_ha_state()
        await self._apply_heater_state()

    async def _apply_heater_state(self) -> None:
        """Apply the desired heater state to the switch."""
        if self._heater_state:
            await self.hass.services.async_call(
                SWITCH_DOMAIN,
                "turn_on",
                {"entity_id": self._switch},
                blocking=True,
            )
        else:
            await self.hass.services.async_call(
                SWITCH_DOMAIN,
                "turn_off",
                {"entity_id": self._switch},
                blocking=True,
            )

    @property
    def native_current_temperature(self) -> float | None:
        """Return the current temperature."""
        return self._current_temp

    @property
    def native_target_temperature(self) -> float | None:
        """Return the target temperature."""
        return self._target_temp

    @property
    def current_temperature(self) -> float | None:
        """Return the current temperature (legacy property)."""
        return self._current_temp

    @property
    def target_temperature(self) -> float | None:
        """Return the target temperature (legacy property)."""
        return self._target_temp

    @property
    def hvac_mode(self) -> HVACMode:
        """Return the current HVAC mode."""
        if self._mode == MODE_VACATION:
            return HVACMode.OFF
        if self._mode == MODE_ON:
            return HVACMode.HEAT
        if self._mode == MODE_OFF:
            return HVACMode.OFF
        if self._mode in [MODE_HEAT, "freeze_protect"]:
            return HVACMode.HEAT
        return HVACMode.OFF

    @property
    def preset_mode(self) -> str | None:
        """Return the current preset mode."""
        if self._mode == MODE_VACATION:
            return MODE_VACATION
        if self._mode == MODE_ON:
            return MODE_ON
        if self._mode == MODE_OFF:
            return MODE_OFF
        return "none"  # Auto/heat mode

    @property
    def extra_state_attributes(self) -> dict:
        """Return device specific state attributes."""
        return {
            ATTR_FREEZE_PROTECTION_ACTIVE: self._freeze_active,
            ATTR_WINDOW_OPEN: self._window_active,
            ATTR_FIREPLACE_ACTIVE: self._fireplace_active,
            ATTR_POWER_CONSUMPTION: self.coordinator.power_consumption,
        }
