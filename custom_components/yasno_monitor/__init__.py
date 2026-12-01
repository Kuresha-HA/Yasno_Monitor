"""The Yasno Monitor integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import YasnoMonitorCoordinator

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CALENDAR,
    Platform.SENSOR,
]

type YasnoMonitorConfigEntry = ConfigEntry[YasnoMonitorCoordinator]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: YasnoMonitorConfigEntry,
) -> bool:
    """Set up Yasno Monitor from a config entry."""
    coordinator = YasnoMonitorCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(
    hass: HomeAssistant,
    entry: YasnoMonitorConfigEntry,
) -> None:
    """Reload integration when options or location change (skip background self-heal)."""
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is not None and coordinator.consume_reload_suppression():
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(
    hass: HomeAssistant,
    entry: YasnoMonitorConfigEntry,
) -> bool:
    """Unload a Yasno Monitor config entry."""
    entry.runtime_data.async_cancel_tick()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
