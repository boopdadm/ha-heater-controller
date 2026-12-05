"""Temperature change detection for window and fireplace detection."""

from __future__ import annotations

from collections import deque
import logging
import time

from homeassistant.core import HomeAssistant

from .const import RECOVERY_AUTO, RECOVERY_MANUAL

_LOGGER = logging.getLogger(__name__)

# Sample data structure: (timestamp, temperature)
Sample = tuple[float, float]


class TemperatureChangeDetector:
    """Detect rapid temperature changes (window open, fireplace active)."""

    def __init__(
        self,
        name: str,
        threshold_per_minute: float,
        window_minutes: int,
        recovery_mode: str,
    ) -> None:
        """Initialize the detector."""
        self.name = name
        self.threshold_per_minute = threshold_per_minute
        self.window_minutes = window_minutes
        self.recovery_mode = recovery_mode

        # Sliding window of samples: (timestamp, temperature)
        self._samples: deque[Sample] = deque()
        self._current_state = False  # False = normal, True = event detected

    def add_sample(self, temperature: float, timestamp: float | None = None) -> bool:
        """Add a temperature sample and return whether event is active."""
        if timestamp is None:
            timestamp = time.time()

        # Remove samples outside the detection window
        cutoff_time = timestamp - (self.window_minutes * 60)
        while self._samples and self._samples[0][0] < cutoff_time:
            self._samples.popleft()

        # Add new sample
        self._samples.append((timestamp, temperature))

        # Need at least 2 samples to calculate rate
        if len(self._samples) < 2:
            return self._current_state

        # Calculate rate of change (°C per minute)
        first_ts, first_temp = self._samples[0]
        last_ts, last_temp = self._samples[-1]

        time_diff_minutes = (last_ts - first_ts) / 60.0
        if time_diff_minutes <= 0:
            return self._current_state

        rate = (last_temp - first_temp) / time_diff_minutes

        # Determine state based on threshold
        # threshold_per_minute is negative for window (drop), positive for fireplace (rise)
        if self.threshold_per_minute < 0:
            # Window detection: rate must be below threshold (more negative)
            is_active = rate < self.threshold_per_minute
        else:
            # Fireplace detection: rate must be above threshold (more positive)
            is_active = rate > self.threshold_per_minute

        # Update current state
        if is_active:
            self._current_state = True
        elif self.recovery_mode == RECOVERY_AUTO:
            # Auto recovery: event deactivates when rate returns to normal
            self._current_state = False
        # Manual recovery: stays active until external reset

        return self._current_state

    def is_active(self) -> bool:
        """Return whether the event is currently active."""
        return self._current_state

    def reset(self) -> None:
        """Reset the detector (for manual recovery)."""
        self._current_state = False
        self._samples.clear()

    @property
    def rate_of_change(self) -> float | None:
        """Return the current rate of change (°C/minute)."""
        if len(self._samples) < 2:
            return None

        first_ts, first_temp = self._samples[0]
        last_ts, last_temp = self._samples[-1]

        time_diff_minutes = (last_ts - first_ts) / 60.0
        if time_diff_minutes <= 0:
            return None

        return (last_temp - first_temp) / time_diff_minutes

    def set_recovery_mode(self, mode: str) -> None:
        """Update recovery mode."""
        self.recovery_mode = mode
