"""Base entity for Yasno Monitor."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MODE_ADDRESS, NAME
from .coordinator import YasnoMonitorCoordinator


class YasnoMonitorEntity(CoordinatorEntity[YasnoMonitorCoordinator]):
    """Common base class with group-independent unique_id."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: YasnoMonitorCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        # Intentionally exclude group number from unique_id so automatic group
        # migrations never orphan entities or create _2 duplicates.
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title or NAME,
            manufacturer="YASNO",
            model=(
                f"{coordinator.provider_name} (За адресою)"
                if coordinator.mode == MODE_ADDRESS
                else f"{coordinator.provider_name} (Черга {coordinator.group})"
            ),
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://static.yasno.ua/kyiv/outages",
        )
