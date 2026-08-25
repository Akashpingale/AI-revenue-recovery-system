from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from ..domain.enums import FailureCode, Rail


@dataclass(frozen=True)
class Outage:
    gateway: str
    rail: Rail
    start: datetime
    duration_min: int
    failure_code: FailureCode = FailureCode.GATEWAY_DEGRADED
    severity: float = 0.78
    ramp_min: int = 2
    partial: bool = False

    @property
    def end(self) -> datetime:
        return self.start + timedelta(minutes=self.duration_min)

    def intensity(self, at: datetime) -> float:
        if at < self.start or at >= self.end:
            return 0.0
        elapsed = (at - self.start).total_seconds() / 60.0
        remaining = (self.end - at).total_seconds() / 60.0
        ramp = 1.0
        if self.ramp_min > 0:
            ramp = min(1.0, elapsed / self.ramp_min, max(0.0, remaining / self.ramp_min))
        base = self.severity * (0.55 if self.partial else 1.0)
        return max(0.0, min(1.0, base * ramp))


class OutageSchedule:
    def __init__(self, outages: list[Outage]) -> None:
        self.outages = list(outages)

    def intensity(self, gateway: str, rail: str | Rail, at: datetime) -> tuple[float, Outage | None]:
        rail_value = rail.value if isinstance(rail, Rail) else str(rail)
        best = 0.0
        winner: Outage | None = None
        for o in self.outages:
            if o.gateway != gateway or o.rail.value != rail_value:
                continue
            i = o.intensity(at)
            if i > best:
                best = i
                winner = o
        return best, winner

    def active(self, at: datetime) -> list[Outage]:
        return [o for o in self.outages if o.intensity(at) > 0]

    def to_json(self) -> list[dict[str, object]]:
        return [
            {
                "gateway": o.gateway,
                "rail": o.rail.value,
                "start": o.start.isoformat(),
                "duration_min": o.duration_min,
                "failure_code": o.failure_code.value,
                "severity": o.severity,
                "ramp_min": o.ramp_min,
                "partial": o.partial,
            }
            for o in self.outages
        ]

    @staticmethod
    def from_json(rows: list[dict[str, object]]) -> "OutageSchedule":
        return OutageSchedule(
            [
                Outage(
                    gateway=str(r["gateway"]),
                    rail=Rail(str(r["rail"])),
                    start=datetime.fromisoformat(str(r["start"])),
                    duration_min=int(r["duration_min"]),  # type: ignore[arg-type]
                    failure_code=FailureCode(str(r["failure_code"])),
                    severity=float(r["severity"]),  # type: ignore[arg-type]
                    ramp_min=int(r["ramp_min"]),  # type: ignore[arg-type]
                    partial=bool(r["partial"]),
                )
                for r in rows
            ]
        )
