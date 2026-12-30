"""Switches for every child: close the app (/kill), and the breaks (/eat and /dress).

App closed: on uses the 30 minute default, off opens it again.
Breaks: videos pause and show the break's screen until the switch is off. One break at a time.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import BREAKS, DEFAULT_KILL_MINUTES
from .entity import WatchServerEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    async_add_entities([WatchKillSwitch(coordinator), *(WatchBreakSwitch(coordinator, name) for name in BREAKS)])


class WatchKillSwitch(WatchServerEntity, SwitchEntity):
    _attr_translation_key = "app_closed"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "app_closed_switch")

    @property
    def is_on(self) -> bool | None:
        value = self.server.get("killed")
        return None if value is None else bool(value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_command("kill", minutes=DEFAULT_KILL_MINUTES)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_command("kill_off")


class WatchBreakSwitch(WatchServerEntity, SwitchEntity):
    def __init__(self, coordinator, name: str) -> None:
        super().__init__(coordinator, f"break_{name}")
        self._attr_translation_key = f"break_{name}"
        self._break = name

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.supports_breaks

    @property
    def is_on(self) -> bool:
        return self.server.get("break") == self._break

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_command("break_start", break_name=self._break)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_command("break_end", break_name=self._break)
