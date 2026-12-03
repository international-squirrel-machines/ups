# ISM UPS host telemetry

This increment defines a host contract for [#29](https://github.com/squirelworks/international-squirrel-machines/issues/29). It consumes status from a future low-voltage backup device upstream of the [Track A DC-side power supply](https://github.com/squirelworks/international-squirrel-machines/blob/98f5c515602d6a5f3428cb543b7c2596f46ca887/power-supply/README.md). The host contract assumes that the backup device reports whether it is sustaining the output. No battery capacity, switchover duration, charging topology, or physical connector has been selected.

Version 1 of the proposed payload is one complete snapshot. Transport and polling cadence are open. Unknown extra fields may be ignored. Missing fields, wrong types, and unsupported versions invalidate the snapshot.

```json
{"version": 1, "external_present": false, "output_good": true, "battery_low": false, "fault": false}
```

- `external_present` means the device has qualified its external source.
- `output_good` means the device reports output within its own qualified limits.
- `battery_low` means the device reports its low-energy threshold crossed. This flag does not specify runtime.
- `fault` means the device reports an active fault. The host never commands transfer or charging through this contract.

Store the receipt time from the host's monotonic clock. Classify missing or expired data as `unknown`. Otherwise report `fault` when the device reports a fault or output is unavailable. Report `external` when valid output is externally supplied; with external power absent, report `battery` or `critical` according to the low-energy flag. Keep the raw low-energy flag available even while on external power.

`telemetry.py` implements these rules for host applications without dependencies. A host can use `critical` and `fault` to offer a graceful shutdown policy. Keep missing telemetry distinct from actual device faults. Timeout and shutdown policy belong to the consuming application. A fresh valid snapshot can restore status after loss of communication.

## Validation boundary

The reference covers telemetry parsing and host state. A future transport needs a delivery cadence, stale-data timeout, and recovery behavior verified against captured snapshots. A physical implementation needs separate validation of output qualification, load limits, reserve energy, and fault signaling.

This standalone repository preserves the host-only scaffold from [the original UPS directory](https://github.com/squirelworks/international-squirrel-machines/tree/98f5c515602d6a5f3428cb543b7c2596f46ca887/ups). CI verifies exact telemetry source equivalence and records the host status outputs in `ups-telemetry-parity`. The source UPS directory contains no firmware, CAD, fabrication files, or mechanical designs.
