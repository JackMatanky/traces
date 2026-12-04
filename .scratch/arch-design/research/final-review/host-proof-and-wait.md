# Host proof and request wait review

## Background proof

[Overlay consistency](../../tickets/28-live-buffer-and-persisted-index-consistency.md) says admission runs the scan first. [Index freshness](../../tickets/25-index-freshness-and-invalidation.md) repeats that rule. The approved [host decision](../../tickets/33-workspace-host-and-composition.md) puts proof in the background. Its B8 row still calls the complete check synchronous.

Schedule eligible proof work at admission. Combine duplicate work. Keep the complete check on the proof path. Start proof only if `scan_start >= proof_time + 2 s` on the monotonic clock. Read and compare bytes on proof paths.

The owner checks that the result still applies. It installs the base and retires proved snapshots in one step. Failed, incomplete or obsolete results retire nothing. A scan that finds no change can still prove a snapshot. In-memory proof does not imply durable storage.

A synchronous scan puts full vault I/O on the editor path. Reconsider only if a named operation cannot use the retained view.

## Position selection

The overlay decision gives selection 250 ms. The host decision sets one monotonic request deadline from receipt. Restore both in the [specification](../../spec.md).

Capture the exact session and version before queueing. Wait for at most the smaller of 250 ms and the time left. A wake does not reset the budget. Check eligibility when the runtime gets the pin. Never substitute a newer version.

Selection expiry or an invalid target gives `Stale`. Queue, epoch and pin waits give `Busy` at their active limits. Trust refusal gives `NotAdmitted`. Disk age and scan eligibility start no position wait.

Test queue time that leaves less than 250 ms. Test repeated wakes and an epoch change. Test close and reopen under pin pressure.

## Mandatory proof

A full source check gates close-proof publication and the disk index batch. It does not gate ordinary host reads. The [index transaction](../../tickets/24-index-read-model-and-query-execution.md) checks base identity, revision and policy. [Coverage](../../tickets/36-reconcile-decisions-and-audit-coverage.md) defines CLI recovery and defers multi-note MCP mutations.

A checked template write can use the pinned overlay. Its write checks still apply. They do not wait for close proof.

Remove the generic foreground proof wait. On proof failure, retain the last eligible saved snapshot. Retry on the next eligible trigger. Do not publish an invalid index batch. A CLI read can parse fresh. Explicit index persistence fails if it cannot write the store.

A generic wait can use the request deadline. But no current caller needs it. If a future operation needs proof, name its latency bound and its failure outcome before enabling it.

No probe or benchmark ran for this note. Measure request latency, proof lag and peak memory on a representative vault. Include slow and failed scans.
