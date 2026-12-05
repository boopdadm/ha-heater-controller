"""DataUpdateCoordinator for the Smart Heater Controller integration."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import async_get_platforms
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class HeaterControllerCoordinator(DataUpdateCoordinator[None]):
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
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{name}_coordinator",
            update_interval=timedelta(minutes=1),
        )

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

    async def _async_update_data(self) -> None:
        """Update data from sensors."""
        # This is a placeholder - actual sensor updates are handled via state events
        # The coordinator's main role is to store shared state for the climate entity
        pass

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info for the heater controller."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.switch_entity_id)},
            name=self.name,
            manufacturer="Custom",
            model="Smart Heater Controller",
            via_device=(DOMAIN, self.switch_entity_id) if self.switch_entity_id else None,
        )
