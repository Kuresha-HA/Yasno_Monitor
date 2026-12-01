"""Calendar platform for Yasno Monitor."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import YasnoMonitorConfigEntry
from .coordinator import YasnoMonitorCoordinator
from .entity import YasnoMonitorEntity
from .models import OutageEvent


def _to_calendar_event(event: OutageEvent, summary: str, description: str) -> CalendarEvent:
    return CalendarEvent(
        summary=summary,
        start=event.start,
        end=event.end,
        description=description,
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: YasnoMonitorConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Yasno Monitor calendars."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            YasnoPlannedCalendar(coordinator),
            YasnoProbableCalendar(coordinator),
        ]
    )


class YasnoPlannedCalendar(YasnoMonitorEntity, CalendarEntity):
    """Calendar of confirmed planned outage intervals."""

    _attr_translation_key = "planned_outages"

    def __init__(self, coordinator: YasnoMonitorCoordinator) -> None:
        super().__init__(coordinator, "planned_outages")

    @property
    def event(self) -> CalendarEvent | None:
        data = self.coordinator.data
        if data is None:
            return None
        now = dt_util.utcnow()
        target = data.current_planned_event
        if target is None:
            upcoming = [ev for ev in data.planned_events if ev.end > now]
            target = upcoming[0] if upcoming else None
        if target is None:
            return None
        return _to_calendar_event(
            target,
            f"Відключення світла (Черга {data.group})",
            f"Планове відключення • {self.coordinator.formatted_address}",
        )

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        events = self.coordinator.get_planned_events_between(start_date, end_date)
        return [
            _to_calendar_event(
                ev,
                f"Відключення світла (Черга {self.coordinator.group})",
                f"Планове відключення • {self.coordinator.formatted_address}",
            )
            for ev in events
        ]


class YasnoProbableCalendar(YasnoMonitorEntity, CalendarEntity):
    """Calendar of weekly probable outage intervals."""

    _attr_translation_key = "probable_outages"

    def __init__(self, coordinator: YasnoMonitorCoordinator) -> None:
        super().__init__(coordinator, "probable_outages")

    @property
    def event(self) -> CalendarEvent | None:
        data = self.coordinator.data
        if data is None:
            return None
        now = dt_util.utcnow()
        target = data.current_probable_event
        if target is None:
            upcoming = [ev for ev in data.probable_events_sample if ev.end > now]
            target = upcoming[0] if upcoming else None
        if target is None:
            return None
        return _to_calendar_event(
            target,
            f"Можливе відключення (Черга {data.group})",
            f"Можливе відключення за тижневим графіком • {self.coordinator.formatted_address}",
        )

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        events = self.coordinator.get_probable_events_between(start_date, end_date)
        return [
            _to_calendar_event(
                ev,
                f"Можливе відключення (Черга {self.coordinator.group})",
                f"Можливе відключення за тижневим графіком • {self.coordinator.formatted_address}",
            )
            for ev in events
        ]
