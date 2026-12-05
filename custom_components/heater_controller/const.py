"""Constants for the Smart Heater Controller integration."""

DOMAIN = "heater_controller"

# Default values
DEFAULT_TARGET_TEMP = 19.5
DEFAULT_HYSTERESIS = 0.5
DEFAULT_FREEZE_THRESHOLD = 5.0
DEFAULT_WINDOW_DETECTION_THRESHOLD = -0.4  # °C per minute
DEFAULT_WINDOW_DETECTION_WINDOW = 5  # minutes
DEFAULT_FIREPLACE_DETECTION_THRESHOLD = 0.6  # °C per minute
DEFAULT_FIREPLACE_DETECTION_WINDOW = 5  # minutes
FREEZE_RECOVERY_MARGIN = 1.0  # °C

# Operating modes
MODE_HEAT = "heat"
MODE_ON = "on"
MODE_OFF = "off"
MODE_VACATION = "vacation"

# Configuration keys
CONF_NAME = "name"
CONF_TEMP_SENSOR = "temperature_sensor"
CONF_SWITCH = "switch"
CONF_POWER_SENSOR = "power_sensor"
CONF_WEATHER_ENTITY = "weather_entity"
CONF_TARGET_TEMP = "target_temp"
CONF_HYSTERESIS = "hysteresis"
CONF_FREEZE_THRESHOLD = "freeze_threshold"
CONF_WINDOW_DETECTION_ENABLED = "window_detection_enabled"
CONF_WINDOW_THRESHOLD = "window_threshold"
CONF_WINDOW_WINDOW = "window_window"
CONF_WINDOW_RECOVERY = "window_recovery"
CONF_FIREPLACE_DETECTION_ENABLED = "fireplace_detection_enabled"
CONF_FIREPLACE_THRESHOLD = "fireplace_threshold"
CONF_FIREPLACE_WINDOW = "fireplace_window"
CONF_FIREPLACE_RECOVERY = "fireplace_recovery"

# Detection recovery options
RECOVERY_AUTO = "auto"
RECOVERY_MANUAL = "manual"

# Attributes
ATTR_FREEZE_PROTECTION_ACTIVE = "freeze_protection_active"
ATTR_WINDOW_OPEN = "window_open"
ATTR_FIREPLACE_ACTIVE = "fireplace_active"
ATTR_POWER_CONSUMPTION = "power_consumption"
