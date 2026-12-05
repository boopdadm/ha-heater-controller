"""DataUpdateCoordinator for the Smart Heater Controller integration."""

from __future__ import annotations

import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class HeaterControllerCoordinator:
    """Coordinator for managing heater controller state."""

    def __init__(
        self,
        hass: HomeAssistant,
        name: str,
        temp_sensor_entity_id: str,
        switch_entity_id: str,
        power_sensor_entity_id: str | None = None,
        weather_entity_id: str | None = None,
    ) -> None:
        """Initialize the coordinator."""
        self.hass = hass
        self.name = name
        self.temp_sensor_entity_id = temp_sensor_entity_id
        self.switch_entity_id = switch_entity_id
        self.power_sensor_entity_id = power_sensor_entity_id
        self.weather_entity_id = weather_entity_id

        self.current_temp: float | None = None
        self.target_temp: float | None = None
        self.heater_state: bool | None = None
        self.power_consumption: float | None = None
        self.weather_temp: float | None = None

    @property
    def device_info(self) -> DeviceInfo | None:
        """Return device info for the heater controller."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.switch_entity_id)},
            name=self.name,
            manufacturer="Custom",
            model="Smart Heater Controller",
        )
