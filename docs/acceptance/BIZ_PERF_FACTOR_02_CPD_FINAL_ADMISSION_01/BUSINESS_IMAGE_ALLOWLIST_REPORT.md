# Business image allowlist report

**HOLD: image identity observed; formal launch policy not approved.**

Read-only docker image inspect was used, with a five-second timeout and in-memory
safe projection. No pull/build/tag, container operation or raw environment output.

| Role | Task-specified candidate image ID | Observed |
|---|---|---|
| APP | sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696 | Exact match, linux/amd64, WorkingDir /workspace |
| PG | sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536 | Exact match, linux/amd64, declared data volume only |

Both image configs lack an explicit User and Healthcheck. PG WorkingDir is absent.
APP Entrypoint is absent, its default Cmd has two elements; PG Entrypoint is the
Docker entrypoint and Cmd is postgres. Missing image defaults may be valid with
an approved container override, but no such complete formal approval was found.
The repository Dockerfile uses /app and appuser, whereas this fixed APP uses
/workspace; that Dockerfile alone cannot establish this image's build provenance.
Local image IDs are not independently verified registry manifest digests or
proof of dependency/source contents. No RepoDigest equivalence is asserted.

## Existing formal checks

scripts/factor02_supervisor.py::container checks the inspected immutable Image ID
against config[app_image/pg_image], exact container IDs, wave labels, CPU/memory,
swap, restart, namespaces, mounts and network boundaries. LiveObservation.inspected
additionally requires the APP run label, empty Entrypoint, /workspace, the exact
business_recalc_measure baseline command and network sharing with the exact PG.
These are useful substitution defenses against a configured identity; they do
not restrict the configured image to an authoritative built-in allowlist.

The current task explicitly fixes two candidate IDs. That is the source of
TASK_IMAGE_CANDIDATES in the new checker, not permission to invent missing image
configuration approval. APPROVED_IMAGE_ALLOWLIST remains None. No historical
manifest was changed and no current hash was promoted to historical trust.

## Minimal proposal for independent review

Approve a small, explicit launch policy for these exact image IDs, including
build/dependency provenance, architecture, approved runtime user override,
working directory, exact APP/PG commands, readiness/health requirements and
mount/network constraints. Absence of HEALTHCHECK must be an explicit policy
decision with the existing physical PG/readiness verification, not silent PASS.
Then bind that policy to the actual launcher/supervisor configuration before
any lease. This proposal is not implemented as operational authorization here.

Offline negatives reject digest substitution, missing authority and missing
configuration evidence. Safe command/config hashes are in image-inspection.json
under the local evidence root; no environment or raw launch arguments are stored.
