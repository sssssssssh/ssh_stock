# Business database identity and migration review

**BUSINESS_DB_IDENTITY_SPEC: STATIC REVIEWED; live target NOT_VERIFIED.**

This phase made no connection, database, migration execution or Docker exec.
The retained diagnostic/failed PG instances and volumes are not formal targets.

## Identity specification

| Boundary | Required identity and source |
|---|---|
| Physical server | New owned PG17 container, fixed approved PG image, unique run/wave and exclusive new local volume; supervisor container/volume labels and no external mount |
| Control DB | factor02_control_test; dedicated factor02_owner, loopback-only APP connection in PG-shared isolated network |
| Physical proof | Version 17, UUID v14.test_instance marker and separately recorded pg_control_system system_identifier; scripts/v14_test_database.py::verified_test_url |
| PG configuration | shared_buffers 512MiB, work_mem 4MiB, max_connections 20, autovacuum on; supervisor LiveObservation._collect checks exact values |
| Inventory | Before create, only template0/template1/postgres/factor02_control_test; reject unexpected databases |
| Child DB | New random f02_<32 lowercase hex>_test; run identity, DB OID and actual owner recorded in exclusive db-intent/db-created evidence |
| Ownership | Expected owner factor02_owner; new identity must match reviewed marker/system identifier, PG ID and exclusive volume; old failure/diagnostic targets forbidden |
| Migration | Current version equals unique repository head, inside the new DB only, once separately authorized |

verified_test_url checks explicit test URL, backend PostgreSQL, loopback host,
_test suffix, UUID marker, PG17 and physical system identifier before business
settings imports. Loopback and a test suffix alone are not sufficient isolation.
Credentials are supplied privately; none are included in this specification.

## MIGRATION_COMPATIBILITY_REPORT

AST inspection of all 58 revision declarations found one complete linear chain,
no duplicate or missing parent, reaching unique head **0058_data_publication**.
This is a current repository result, not a copied old CI value. The latest file
is migrations/versions/20261018_0058_data_publication.py, parent 0057_data_queue.
It adds publication candidate/preimage/scope/source storage, constraints and
lookup indexes without rewriting prior published history. Revision/file SHA256
inventory is in the LOCAL_ONLY migration-chain.json.

scripts/factor02_measurement.py::owned_database verifies the lease and harness,
checks the physical test target, writes CREATE intent, creates a new UUID-named
database, records OID/owner and applies Alembic head within a transaction. It then
requires Alembic current=heads=[0058_data_publication]. Current live Alembic
current/heads were **NOT_RUN**, because this task forbids connecting/migrating.
No live schema/index equivalence is claimed from AST inspection alone.

## SYNTHETIC_DB_ISOLATION_REPORT

The driver seeds synthetic rows, binds both agent_db.SessionLocal and
job_worker.SessionLocal to the new database factory, and checks all optimization
flags off. It does not fetch TuShare data. owned_database does not DROP on either
success or failure; later supervisor cleanup requires independent exit/terminal
and owned-database identity proofs. This task did not call any cleanup path.

Remaining runtime evidence: new volume provenance, actual owner/OID/marker/system
identifier and migration current, resolved connection target and DB inventory.
These must be independently observed after separate authorization; a supplied
JSON match or reuse of historical proof cannot establish them. Static checker
negatives cover wrong DB identity, migration and non-synthetic purpose.
