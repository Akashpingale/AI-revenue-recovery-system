from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Protocol


class Clock(Protocol):
    def now(self) -> datetime: ...


class RealClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc).replace(tzinfo=None)


class SimulatedClock:
    def __init__(self, start: datetime) -> None:
        self._t = start

    def now(self) -> datetime:
        return self._t

    def set(self, t: datetime) -> None:
        if t < self._t:
            return
        self._t = t

    def advance(self, seconds: float = 0, minutes: float = 0, hours: float = 0) -> datetime:
        self._t = self._t + timedelta(seconds=seconds, minutes=minutes, hours=hours)
        return self._t
