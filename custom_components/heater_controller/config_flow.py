"""Config flow for the Smart Heater Controller integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.components.weather import DOMAIN as WEATHER_DOMAIN
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorOption,
)

from .const import (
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

# STEP_USER schema
STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NAME): selector.TextSelector(),
    }
)

# STEP_ENTITY schema
STEP_ENTITY_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_TEMP_SENSOR): EntitySelector(
            EntitySelectorConfig(domain=SENSOR_DOMAIN, device_class="temperature")
        ),
        vol.Required(CONF_SWITCH): EntitySelector(
            EntitySelectorConfig(domain=SWITCH_DOMAIN)
        ),
        vol.Optional(CONF_POWER_SENSOR): EntitySelector(
            EntitySelectorConfig(domain=SENSOR_DOMAIN, device_class="power")
        ),
        vol.Optional(CONF_WEATHER_ENTITY): EntitySelector(
            EntitySelectorConfig(domain=WEATHER_DOMAIN)
        ),
    }
)

# STEP_CLIMATE schema
STEP_CLIMATE_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_TARGET_TEMP, default=DEFAULT_TARGET_TEMP): NumberSelector(
            NumberSelectorConfig(
                min=5.0,
                max=30.0,
                step=0.5,
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_HYSTERESIS, default=DEFAULT_HYSTERESIS): NumberSelector(
            NumberSelectorConfig(
                min=0.1,
                max=2.0,
                step=0.1,
                mode=NumberSelectorMode.BOX,
            )
        ),
    }
)

# STEP_FREEZE schema
STEP_FREEZE_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_FREEZE_THRESHOLD, default=DEFAULT_FREEZE_THRESHOLD): NumberSelector(
            NumberSelectorConfig(
                min=0.0,
                max=10.0,
                step=0.5,
                mode=NumberSelectorMode.BOX,
            )
        ),
    }
)

# STEP_WINDOW schema
STEP_WINDOW_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_WINDOW_DETECTION_ENABLED, default=True): bool,
        vol.Required(CONF_WINDOW_THRESHOLD, default=DEFAULT_WINDOW_DETECTION_THRESHOLD): NumberSelector(
            NumberSelectorConfig(
                min=-5.0,
                max=-0.1,
                step=0.1,
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_WINDOW_WINDOW, default=DEFAULT_WINDOW_DETECTION_WINDOW): NumberSelector(
            NumberSelectorConfig(
                min=1,
                max=30,
                step=1,
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_WINDOW_RECOVERY, default=RECOVERY_AUTO): SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                    SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                ],
            )
        ),
    }
)

# STEP_FIREPLACE schema
STEP_FIREPLACE_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_FIREPLACE_DETECTION_ENABLED, default=False): bool,
        vol.Required(CONF_FIREPLACE_THRESHOLD, default=DEFAULT_FIREPLACE_DETECTION_THRESHOLD): NumberSelector(
            NumberSelectorConfig(
                min=0.1,
                max=5.0,
                step=0.1,
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_FIREPLACE_WINDOW, default=DEFAULT_FIREPLACE_DETECTION_WINDOW): NumberSelector(
            NumberSelectorConfig(
                min=1,
                max=30,
                step=1,
                mode=NumberSelectorMode.BOX,
            )
        ),
        vol.Required(CONF_FIREPLACE_RECOVERY, default=RECOVERY_AUTO): SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                    SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                ],
            )
        ),
    }
)


class HeaterControllerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Smart Heater Controller."""

    VERSION = 1
    MIN_VERSION = 1

    entry: config_entries.ConfigEntry | None = None
    data: dict[str, Any] = {}

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return HeaterControllerOptionsFlow(config_entry)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
        )

    async def async_step_entity(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle entity selection step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_climate()

        return self.async_show_form(
            step_id="entity",
            data_schema=STEP_ENTITY_DATA_SCHEMA,
        )

    async def async_step_climate(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle climate settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_freeze()

        return self.async_show_form(
            step_id="climate",
            data_schema=STEP_CLIMATE_DATA_SCHEMA,
        )

    async def async_step_freeze(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle freeze protection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_window()

        return self.async_show_form(
            step_id="freeze",
            data_schema=STEP_FREEZE_DATA_SCHEMA,
        )

    async def async_step_window(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle window detection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_fireplace()

        return self.async_show_form(
            step_id="window",
            data_schema=STEP_WINDOW_DATA_SCHEMA,
        )

    async def async_step_fireplace(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle fireplace detection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return self.async_create_entry(
                title=self.data[CONF_NAME],
                data=self.data,
            )

        return self.async_show_form(
            step_id="fireplace",
            data_schema=STEP_FIREPLACE_DATA_SCHEMA,
        )


class HeaterControllerOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Smart Heater Controller."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry
        self.data = dict(config_entry.data)

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        return await self.async_step_climate()

    async def async_step_climate(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle climate settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_freeze()

        return self.async_show_form(
            step_id="climate",
            data_schema=self._build_climate_schema(),
        )

    async def async_step_freeze(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle freeze protection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_window()

        return self.async_show_form(
            step_id="freeze",
            data_schema=self._build_freeze_schema(),
        )

    async def async_step_window(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle window detection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_fireplace()

        return self.async_show_form(
            step_id="window",
            data_schema=self._build_window_schema(),
        )

    async def async_step_fireplace(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle fireplace detection settings step."""
        if user_input is not None:
            self.data.update(user_input)
            return self.async_create_entry(title="", data=self.data)

        return self.async_show_form(
            step_id="fireplace",
            data_schema=self._build_fireplace_schema(),
        )

    def _build_climate_schema(self) -> vol.Schema:
        """Build climate schema."""
        return vol.Schema(
            {
                vol.Required(
                    CONF_TARGET_TEMP,
                    default=self.data.get(CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=5.0,
                        max=30.0,
                        step=0.5,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_HYSTERESIS,
                    default=self.data.get(CONF_HYSTERESIS, DEFAULT_HYSTERESIS),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.1,
                        max=2.0,
                        step=0.1,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
            }
        )

    def _build_freeze_schema(self) -> vol.Schema:
        """Build freeze schema."""
        return vol.Schema(
            {
                vol.Required(
                    CONF_FREEZE_THRESHOLD,
                    default=self.data.get(CONF_FREEZE_THRESHOLD, DEFAULT_FREEZE_THRESHOLD),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.0,
                        max=10.0,
                        step=0.5,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
            }
        )

    def _build_window_schema(self) -> vol.Schema:
        """Build window schema."""
        return vol.Schema(
            {
                vol.Required(
                    CONF_WINDOW_DETECTION_ENABLED,
                    default=self.data.get(CONF_WINDOW_DETECTION_ENABLED, True),
                ): bool,
                vol.Required(
                    CONF_WINDOW_THRESHOLD,
                    default=self.data.get(CONF_WINDOW_THRESHOLD, DEFAULT_WINDOW_DETECTION_THRESHOLD),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=-5.0,
                        max=-0.1,
                        step=0.1,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_WINDOW_WINDOW,
                    default=self.data.get(CONF_WINDOW_WINDOW, DEFAULT_WINDOW_DETECTION_WINDOW),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=1,
                        max=30,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_WINDOW_RECOVERY,
                    default=self.data.get(CONF_WINDOW_RECOVERY, RECOVERY_AUTO),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                            SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                        ],
                    )
                ),
            }
        )

    def _build_fireplace_schema(self) -> vol.Schema:
        """Build fireplace schema."""
        return vol.Schema(
            {
                vol.Required(
                    CONF_FIREPLACE_DETECTION_ENABLED,
                    default=self.data.get(CONF_FIREPLACE_DETECTION_ENABLED, False),
                ): bool,
                vol.Required(
                    CONF_FIREPLACE_THRESHOLD,
                    default=self.data.get(CONF_FIREPLACE_THRESHOLD, DEFAULT_FIREPLACE_DETECTION_THRESHOLD),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.1,
                        max=5.0,
                        step=0.1,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_FIREPLACE_WINDOW,
                    default=self.data.get(CONF_FIREPLACE_WINDOW, DEFAULT_FIREPLACE_DETECTION_WINDOW),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=1,
                        max=30,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_FIREPLACE_RECOVERY,
                    default=self.data.get(CONF_FIREPLACE_RECOVERY, RECOVERY_AUTO),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            SelectSelectorOption(label="Auto", value=RECOVERY_AUTO),
                            SelectSelectorOption(label="Manual", value=RECOVERY_MANUAL),
                        ],
                    )
                ),
            }
        )
