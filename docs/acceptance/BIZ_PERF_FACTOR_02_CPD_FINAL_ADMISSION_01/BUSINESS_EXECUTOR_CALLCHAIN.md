# Formal business executor call chain

**Source review complete; live executor NOT_RUN.** A diagnostic APP and a mock
fixture do not constitute execution of this chain.

Submission → Worker claim → business execution → owned DB/session → factor
calculation → candidate writes → atomic publication → terminal job status.

| Step | Real source/function | Existing verification |
|---|---|---|
| User/CLI submission | backend/app/cli.py::recalculate enqueues the full pipeline; services/recalculation.py::create_recalculation_job delegates to job_guard.create_queued_ingestion_job | tests/unit/test_job_worker.py::test_api_enqueue_handlers_no_longer_accept_background_tasks; queue/Worker integration tests |
| Production Worker startup | backend/app/cli.py::worker → services/job_worker.py::run_worker → _run_worker_with_source → _run_worker_loop | test_worker_reconnects_after_database_error_without_replaying_job and test_worker_non_database_error_propagates_without_reconnect |
| Claim | job_worker.claim_next_job: data-lane advisory lock, queue/dependency filters, head and owner/execution token | test_worker_claim_waits_for_head_and_sets_ownership; tests/integration/test_business_worker_02_pg17.py |
| Dispatch | job_worker.execute_claimed_job: expected worker/token, checkpoint/heartbeat, frozen ExecutionPolicy, PublicationWorkspace.open, then run_recalculation | test_worker_recalculation_does_not_construct_provider; tests/integration/test_factor02_measurement.py::test_actual_worker_instrumentation_keeps_business_and_finally |
| Database | scripts/factor02_measurement.py::owned_database; explicit verified physical test URL, new owned DB and migration; driver binds both worker and agent SessionLocal | FACTOR-02 offline ownership/lifecycle tests; actual CI integration fixture is separate from nine-arm measurements |
| Calculation | services/recalculation.py::run_recalculation: raw prerequisites, trade status, 250-trading-day warmup/chunks, FactorService.recalc, market/sector/theme/trend/opportunity and quality | tests/unit/test_recalculation_quality_gate.py; tests/unit/test_factor_engine.py; existing business-recalc PG17 integration |
| Engine/input | services/factors/service.py::FactorService.recalc reads 430 natural days and calls factors/engine.py::calculate_stock_factors through run_calculation, with checkpoint even when optimizations are off | Existing factor engine/offline tests and policy/Worker PG17 coverage |
| Candidate write | FactorService.recalc → replace_slice_rows → PublicationWorkspace routing/upsert/_lookup_batch/_store_batch; stage commits remain private candidates | tests/unit/test_factor_candidate_write.py; tests/integration/test_publication_lookup_equality.py; tests/integration/test_data_publication.py |
| Atomic publish | recalculation.update_job(SUCCESS) → repositories/job_run.py::_update_owned_data_job → data_publication.finish_publication; preimage, quality, owner/token, cancel, configuration and budget checks; PUBLISHED and terminal CAS committed together | test_successful_candidate_publishes_all_tables_and_stable_signal_id; test_failed_or_cancelled_candidate_never_replaces_a; test_publish_fails_closed_without_changing_a |
| Finally/exit | Worker context and PublicationWorkspace.close; evidence.freeze_root after execute_claimed_job returns; independent JobRun SUCCESS / ledger PUBLISHED and executor-final metrics | test_actual_worker_instrumentation_keeps_business_and_finally; FACTOR-02 exit tests |

## Measurement-driver relationship

scripts/business_recalc_measure.py::main is the formal measured APP command,
not the diagnostic idle APP. It waits for the supervisor lease before physical
PG verification/business imports; checks clean committed harness and frozen
backend/config/migration source identity; creates/migrates/seeds its owned DB;
installs Evidence; records root-start; then calls create_recalculation_job,
claim_next_job and execute_claimed_job directly with expected ownership.

This exercises the real Worker dispatch/service/finally in the driver process;
it does **not** start the perpetual production Worker polling daemon. A future
report must retain this distinction rather than claiming daemon qualification.
Heartbeat/checkpoint sessions use the same new test factory. The driver's final
sample accepts only SUCCESS/PUBLISHED and keeps failures/evidence visible.

## Failure, rollback and cancellation

run_recalculation rolls back a failed transaction before failure recording, and
preserves uncertain disconnects. Earlier candidate-stage commits are not claimed
to roll back retroactively. Publication exposes them only at the terminal CAS;
FAILED/CANCELLED aborts the ledger. Worker ownership loss/cancellation rolls back;
unknown database execution is held rather than replayed. Cancellation checkpoints
remain inside calculations and candidate batches. Evidence.watch_supervisor
requests cancellation after lease loss and enforces the finite watchdog.

Relevant tests: tests/integration/test_recalculation_disconnect.py;
tests/integration/test_publication_cancel_v13.py; unit test_worker_reconnects_after_
database_error_without_replaying_job; FACTOR-02 test_lost_supervisor_forces_only_
own_executor_within_ten_seconds and exit/cleanup contract cases. These are source
references, not a claim that this review itself ran a business root.

Driver SHA256: bc09e383722c7a9b3b3909c711964468153774fb54bcefeb24b0498aa3a36fa7.
The full backend/config/migrations Git identity equals the frozen business commit.
See [Lease and collect](FORMAL_LEASE_COLLECT_REVIEW.md) for the remaining early
binding gap, which this call-chain review does not conceal.
