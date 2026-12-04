# CP-D offline admission test report

Local standard-library unittest: **32 passed, 0 failed, 0 errors, 0 skipped**.
No host dependency was installed; no host pytest, live collect or Docker test
environment was started. Temporary test directories were confined to the new
task evidence root. Local Ruff is unavailable; Ruff and existing pytest/safety
contracts are required in the final commit's normal CI, pending at commit.

LOCAL_ONLY offline-tests.txt SHA256:
36251acdbc4f2fc5e6867e8348b44f86cd149602326e04f0fd045f217c1808f9.
LOCAL_ONLY migration-chain.json SHA256:
239af0ce4bd7e042987e57b023a4eb86276b5dfa94fd894aeb8d562f7d420175.
These are already captured artifacts, not runtime-generated expected source pins.

## RED / GREEN distinction

RED: actual unchanged verify_lease accepted three RAM-only wrong-identity fixtures
(harness SHA, App ID, PG ID), recorded in red-legacy-binding.json. This was an
expectation gap against the new exact-binding contract; no real lease was issued.

GREEN: the independent checker rejects those same fixtures. Existing reader
behavior remains explicitly tested/documented, so no formal runtime repair is
claimed. The checker is not wired into the pinned executor. HOLD remains.

## Required negative matrix

All cases are in tests/unit/test_factor02_cpd_admission.py::AdmissionTests.

| Required case | Test |
|---|---|
| Git SHA differs | test_git_mismatch |
| Unapproved working-tree change | test_dirty_worktree |
| Image digest differs | test_image_digest_mismatch |
| Missing image authority | test_no_authoritative_allowlist |
| Wrong DB physical identity | test_database_identity |
| Wrong migration version | test_migration_mismatch |
| Not a synthetic owned DB | test_database_not_synthetic |
| No fallback | test_missing_fallback |
| Same physical device | test_same_physical_disk |
| No executor binding | test_executor_missing |
| No ADMITTED lease | test_lease_missing |
| Revoked lease | test_lease_revoked |
| Expired lease | test_lease_expired |
| Wrong App or PG | test_container_identity_mismatch |
| Missing collect field | test_collect_missing_field; test_every_collect_field_is_required |

Each rejection checks HOLD, explicit false authorization and zero entry/root/
resource/sample counters. More substantively, it places spies/denials on the
Worker dispatch, subprocess, network and file-write boundaries and asserts none
were called. The checker imports no business module and accepts no executor
callback. Counts describe the comparator's lack of execution, not a successful
runtime business-entry test.

Additional tests cover wrong business/harness/image binding, missing image config,
future/NaN/Infinity/bool time, hard deadline, snapshot freshness, unknown metrics,
all collect fields, unchanged ResourceGuard floors/growth rejection, malformed
input, path traversal/reparse refusal, safe CLI failures and a non-authorizing
positive static fixture. ADMITTED is an offline test fixture only. The CLI
negative also serializes that nested fixture into a temporary facts JSON,
removed with its test directory. It is never issued to a supervisor, written
as an operational lease file, or consumed by a business runner.

## Existing-contract verification plan

The final new SHA must run the existing full CI route, including FACTOR-02's
239 pre-existing cases, R6, historical W04A/R1 pins and tamper negatives, governance
links/current-task checks, Worker/PG17/publication, Ruff, dependency/workflow
contracts, migrations/build/frontend where routed, and the aggregate gate.
No old assertion, skip, xfail, workflow or coverage threshold was modified.
The prior 6c7f3e23 CI is historical evidence only. Actual final run IDs, attempt,
step results and totals are supplied in the execution receipt, without amending
the tested commit just to insert its own SHA.

## Processing disclosure

Early read-only source navigation used a few nonexistent paths and Windows glob
arguments, producing non-sensitive tool errors and one Python FileNotFoundError
traceback. No credential, Docker stderr, environment or database output appeared.
Subsequent probes use fixed safe result projections. These processing deviations
are disclosed rather than described as a completely clean output history.
