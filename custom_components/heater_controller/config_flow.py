"""Config flow for the Smart Heater Controller integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.components.weather import DOMAIN as WEATHER_DOMAIN
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector

from .const import (
    CONF_FIREPLACE_DETECTION_ENABLED,
    CONF_FIREPLACE_RECOVERY,
    CONF_FIREPLACE_THRESHOLD,
    CONF_FIREPLACE_WINDOW,
    CONF_FREEZE_THRESHOLD,
    CONF_HYSTERESIS,
    CONF_POWER_SENSOR,
    CONF_SWITCH,
    CONF_TEMP_SENSOR,
    CONF_TARGET_TEMP,
    CONF_WEATHER_ENTITY,
    CONF_WINDOW_DETECTION_ENABLED,
    CONF_WINDOW_RECOVERY,
    CONF_WINDOW_THRESHOLD,
    CONF_WINDOW_WINDOW,
    DEFAULT_FIREPLACE_DETECTION_THRESHOLD,
    DEFAULT_FIREPLACE_DETECTION_WINDOW,
    DEFAULT_FREEZE_THRESHOLD,
    DEFAULT_HYSTERESIS,
    DEFAULT_TARGET_TEMP,
    DEFAULT_WINDOW_DETECTION_THRESHOLD,
    DEFAULT_WINDOW_DETECTION_WINDOW,
    DOMAIN,
    RECOVERY_AUTO,
    RECOVERY_MANUAL,
)


class HeaterControllerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Smart Heater Controller."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            # Store user input and proceed to next step
            return self.async_create_entry(
                title=user_input["name"],
                data=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {
                        vol.Required("name"): selector.TextSelector(),
                        vol.Required(CONF_TEMP_SENSOR): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=SENSOR_DOMAIN, device_class="temperature"
                            )
                        ),
                        vol.Required(CONF_SWITCH): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain=SWITCH_DOMAIN)
                        ),
                        vol.Optional(CONF_POWER_SENSOR): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=SENSOR_DOMAIN, device_class="power"
                            )
                        ),
                        vol.Optional(CONF_WEATHER_ENTITY): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain=WEATHER_DOMAIN)
                        ),
                    }
                ),
            ),
        )
