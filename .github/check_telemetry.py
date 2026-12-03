"""Record all host statuses and check transport expiry in the UPS scaffold."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from telemetry import classify, decode


cases = {
    "external": (True, True, False, False),
    "battery": (False, True, False, False),
    "critical": (False, True, True, False),
    "reported_fault": (True, True, False, True),
    "bad_output": (True, False, False, False),
}
fields = ("external_present", "output_good", "battery_low", "fault")
statuses = {}
for name, flags in cases.items():
    snapshot = decode({"version": 1, **dict(zip(fields, flags, strict=True))})
    statuses[name] = classify(snapshot, age_ms=0, expires_ms=1000).value
    statuses[f"{name}_expired"] = classify(snapshot, age_ms=1000, expires_ms=1000).value
statuses["missing"] = classify(None, age_ms=0, expires_ms=1000).value

expected = {"missing": "unknown"}
for name in cases:
    expected[name] = "fault" if name in {"reported_fault", "bad_output"} else name
    expected[f"{name}_expired"] = "unknown"
if statuses != expected:
    raise SystemExit(f"Unexpected UPS statuses: {statuses}")
print(json.dumps(statuses, indent=2, sort_keys=True))
