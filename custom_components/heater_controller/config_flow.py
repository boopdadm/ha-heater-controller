"""Config flow for the Smart Heater Controller integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

import voluptuous as vol
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.components.weather import DOMAIN as WEATHER_DOMAIN
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector
from homeassistant.helpers.schema_config_entry_flow import (
    SchemaCommonFlowHandler,
    SchemaConfigFlowHandler,
    SchemaFlowError,
    SchemaFlowFormStep,
)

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

# Basic schema for user step
BASIC_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME): selector.TextSelector(),
        vol.Required(CONF_TEMP_SENSOR): selector.EntitySelector(
            selector.EntitySelectorConfig(
                domain=SENSOR_DOMAIN, device_class="temperature"
            )
        ),
        vol.Required(CONF_SWITCH): selector.EntitySelector(
            selector.EntitySelectorConfig(domain=SWITCH_DOMAIN)
        ),
        vol.Optional(CONF_POWER_SENSOR): selector.EntitySelector(
            selector.EntitySelectorConfig(domain=SENSOR_DOMAIN, device_class="power")
        ),
        vol.Optional(CONF_WEATHER_ENTITY): selector.EntitySelector(
            selector.EntitySelectorConfig(domain=WEATHER_DOMAIN)
        ),
    }
)

# Climate settings
CLIMATE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_TARGET_TEMP, default=DEFAULT_TARGET_TEMP): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=5.0,
                max=30.0,
                step=0.5,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_HYSTERESIS, default=DEFAULT_HYSTERESIS): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=0.1,
                max=2.0,
                step=0.1,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
    }
)

# Freeze protection
FREEZE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_FREEZE_THRESHOLD, default=DEFAULT_FREEZE_THRESHOLD): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=0.0,
                max=10.0,
                step=0.5,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
    }
)

# Window detection
WINDOW_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_WINDOW_DETECTION_ENABLED, default=True): selector.BooleanSelector(),
        vol.Required(CONF_WINDOW_THRESHOLD, default=DEFAULT_WINDOW_DETECTION_THRESHOLD): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=-5.0,
                max=-0.1,
                step=0.1,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_WINDOW_WINDOW, default=DEFAULT_WINDOW_DETECTION_WINDOW): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=1,
                max=30,
                step=1,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_WINDOW_RECOVERY, default=RECOVERY_AUTO): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                    selector.SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                ],
            )
        ),
    }
)

# Fireplace detection
FIREPLACE_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_FIREPLACE_DETECTION_ENABLED, default=False): selector.BooleanSelector(),
        vol.Required(CONF_FIREPLACE_THRESHOLD, default=DEFAULT_FIREPLACE_DETECTION_THRESHOLD): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=0.1,
                max=5.0,
                step=0.1,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_FIREPLACE_WINDOW, default=DEFAULT_FIREPLACE_DETECTION_WINDOW): selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=1,
                max=30,
                step=1,
                mode=selector.NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_FIREPLACE_RECOVERY, default=RECOVERY_AUTO): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[
                    selector.SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                    selector.SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                ],
            )
        ),
    }
)

# Define the config flow steps
CONFIG_FLOW = {
    "user": SchemaFlowFormStep(
        BASIC_SCHEMA,
        next_step="climate",
    ),
    "climate": SchemaFlowFormStep(
        CLIMATE_SCHEMA,
        next_step="freeze",
    ),
    "freeze": SchemaFlowFormStep(
        FREEZE_SCHEMA,
        next_step="window",
    ),
    "window": SchemaFlowFormStep(
        WINDOW_SCHEMA,
        next_step="fireplace",
    ),
    "fireplace": SchemaFlowFormStep(
        FIREPLACE_SCHEMA,
        next_step=None,  # Final step
    ),
}

OPTIONS_FLOW = {
    "init": SchemaFlowFormStep(
        BASIC_SCHEMA,
        next_step="climate",
    ),
    "climate": SchemaFlowFormStep(
        CLIMATE_SCHEMA,
        next_step="freeze",
    ),
    "freeze": SchemaFlowFormStep(
        FREEZE_SCHEMA,
        next_step="window",
    ),
    "window": SchemaFlowFormStep(
        WINDOW_SCHEMA,
        next_step="fireplace",
    ),
    "fireplace": SchemaFlowFormStep(
        FIREPLACE_SCHEMA,
        next_step=None,  # Final step
    ),
}


class HeaterControllerConfigFlow(SchemaConfigFlowHandler, domain=DOMAIN):
    """Handle a config or options flow for Smart Heater Controller."""

    config_flow = CONFIG_FLOW
    options_flow = OPTIONS_FLOW
    options_flow_reloads = True

    VERSION = 1

    def async_config_entry_title(self, options: Mapping[str, Any]) -> str:
        """Return config entry title."""
        return cast(str, options.get(CONF_NAME, ""))
