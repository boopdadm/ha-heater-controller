"""Setup for the Smart Heater Controller integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import HeaterControllerCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["climate"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Smart Heater Controller from a config entry."""
    _LOGGER.debug("Setting up heater controller entry: %s", entry.entry_id)

    try:
        # Initialize coordinator
        coordinator = HeaterControllerCoordinator(
            hass,
            entry.data["name"],
            entry.data["temperature_sensor"],
            entry.data["switch"],
            entry.data.get("power_sensor"),
            entry.data.get("weather_entity"),
        )

        # Store coordinator
        hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

        # Forward setup to climate platform
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

        entry.async_on_unload(entry.add_update_listener(_async_update_listener))

        return True
    except KeyError as err:
        _LOGGER.error("Missing required configuration key: %s", err)
        return False


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading heater controller entry: %s", entry.entry_id)

    # Unload platforms
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unloaded


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update."""
    _LOGGER.debug("Options updated, reloading: %s", entry.entry_id)
    await hass.config_entries.async_reload(entry.entry_id)
