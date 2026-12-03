"""Host-only decoder for version 1 ISM UPS status snapshots."""

from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    UNKNOWN = "unknown"
    FAULT = "fault"
    EXTERNAL = "external"
    BATTERY = "battery"
    CRITICAL = "critical"


@dataclass(frozen=True)
class Snapshot:
    external_present: bool
    output_good: bool
    battery_low: bool
    fault: bool


def decode(frame: dict) -> Snapshot:
    """Decode the proposed telemetry payload without guessing missing flags."""
    if not isinstance(frame, dict) or type(frame.get("version")) is not int or frame["version"] != 1:
        raise ValueError("UPS telemetry requires version 1")
    fields = ("external_present", "output_good", "battery_low", "fault")
    if any(type(frame.get(field)) is not bool for field in fields):
        raise ValueError("UPS telemetry flags must all be booleans")
    return Snapshot(**{field: frame[field] for field in fields})


def classify(snapshot: Snapshot | None, *, age_ms: int, expires_ms: int) -> Status:
    """Classify a snapshot using elapsed host-monotonic time."""
    if type(age_ms) is not int or age_ms < 0 or type(expires_ms) is not int or expires_ms <= 0:
        raise ValueError("age must be nonnegative and expiry must be positive")
    if snapshot is None or age_ms >= expires_ms:
        return Status.UNKNOWN
    if snapshot.fault or not snapshot.output_good:
        return Status.FAULT
    if snapshot.external_present:
        return Status.EXTERNAL
    return Status.CRITICAL if snapshot.battery_low else Status.BATTERY
