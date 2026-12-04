# Formal Lease and collect review

**HOLD. No real ADMITTED lease was issued and no formal collect was invoked.**

## Existing lifecycle

1. factor02_supervisor.monitor/monitor_arm validates the open wave and finite
   8-hour/arm deadlines, previous-arm result, exclusive claim and resource inventory.
2. LiveObservation.inspected enforces exact owned container IDs, configured images,
   isolation, APP run label and exact baseline business command.
3. Initial collect checks PG17 marker/system identifier/configuration/inventory,
   host/VHDX, stats, both cgroups, real process RSS, filesystems and executor evidence.
4. ResourceGuard.check(preflight=True) must pass before constructing the lease.
   Lease includes run/business/harness/App/PG/image identities and hard deadline;
   persisted samples precede renewal with a fresh observed_epoch.
5. Initial failure independently attempts REVOKED, wave.blocked and retained
   failure evidence; persistence failure remains UNCONFIRMED, never admitted.
6. Observation loop renews on valid samples. Failure closes the wave and preserves
   resources. Terminal path revokes, independently verifies exit/terminal metrics,
   then permits only the explicitly owned cleanup. No wave is reopened or retried.

## Early executor binding gap: confirmed by offline evidence

scripts/factor02_measurement.py::verify_lease checks run ID, ADMITTED state,
business SHA and 0–10-second age. It checks harness SHA and App/PG IDs for syntax,
not equality to an independently expected local identity. wait_for_supervisor
uses it before business_recalc_measure.py imports/physical DB verification.
owned_database later compares the lease harness to the actual Git HEAD before
CREATE, but the earlier verified_test_url connection has already occurred.
The reader does not independently compare App/PG IDs or image IDs to local values.

red-legacy-binding.json demonstrates three RAM-only fixtures: syntactically valid
wrong harness/App/PG identities are accepted by the existing reader. No actual
lease file or business import/call was used. This confirms a reader-level binding
gap, **not** an observed unauthorized execution or explanation of old failures.
External supervisor/container checks remain meaningful but do not prove that a
substituted lease cannot pass the earliest reader in isolation.

The new offline checker compares every identity and rejects those same fixtures,
missing/revoked/expired/wrong-run/wrong-SHA inputs. Its presence does not alter the
formal path. Task constraints prohibit changing the pinned measurement/supervisor
here; their exact SHA256 remains unchanged. Therefore the required formal-entry
negative proof is incomplete and final admission stays HOLD.

Minimal proposed follow-up: independently approve how expected App/PG/harness and
image identity reach the executor, then add an exact comparison before the first
DB connection and retain watchdog checks throughout. Do not trust expectations
copied from the same lease. This proposal is neither implemented nor authorized
for execution by this task.

## Full collect completeness and limits

The checker requires the fields actually produced by LiveObservation._collect:
stable VHDX identity/capacities/free space, host RAM, Docker RAM/CPU,
evidence/fallback space, DB size/state, both memory.current/peak/CPU/CLI values,
APP RSS, OOM, filesystems, runner/supervisor/cancel and root state. Every field
is individually tested for omission. It reuses the original ResourceGuard for
preflight floors, growth/budget/memory constraints; no thresholds are copied down
or relaxed. Unknown metrics are rejected rather than changed to zero.

Caller JSON is unauthenticated offline evidence. The checker cannot replace
physical identity, authoritative image policy, expected executor binding, fresh
lease or actual observation provenance. Its output never grants execution.

B proved the diagnostic sampling sequence and two lease rejection paths, not
this full lifecycle with the real APP, owned migrated DB and ADMITTED lease.
FULL_COLLECT_VERIFIED=NO; LIVE_EXECUTOR=NOT_RUN; samples=0/9. Subsequent real
validation needs independent review and new explicit owner authorization.
