# Deployment

A Laplace database is created on first install and reconciled in place on existing installs by `deploy.sh` (`laplace.reconcile.sql`) without dropping data, using pre-built `tier0`, `flags`, and `highway` perf-caches, and filled by `ingest.sh`, both run by the role and never by root.

1. **Deploy:** `./deploy.sh` (`Laplace-Operations`, or `pwsh Laplace-Operations/laplace.ps1 deploy` on Windows), on a push by the Operations workflow, or by hand (`./deploy.sh as-is` deploys the local checkouts without fast-forwarding to upstream during unpushed local testing).
   - Verifies that pre-built `tier0.bin`, `tier0.flags` (and `.layout`), and `tier0.highway` (`highway.bin`) ROM artifacts are already present on disk or in `$LAPLACE_PREPARED_INPUTS` before touching the database (perf-cache generation is a separate `Laplace-Native` / `laplace tier0|flags|highway` qualification step, never regenerated inline from stale local corpora during deploy); runs `tune-pg.sh`, `build.sh install`, `tools/build_grammars.sh` (incrementally rebuilding changed grammars), and `laplace highway --fingerprint`.
   - `laplace deploy` (`--prepare` under modular release manifests, else `--configure-server-cache`): creates the database when missing, installs `postgis` and `laplace`, and on existing installs **reconciles replaceable C/SQL functions, operators, opclasses, casts, and indexes in place via `laplace.reconcile.sql` (`ALTER EXTENSION laplace UPDATE TO ...` + `laplace_restore_function_bindings()`)** without dropping data whenever `laplace-storage:<hash>` matches; recreates (`--recreate`) only when persistent table storage DDL changed, configures `laplace.tier0`, `laplace.flags`, `laplace.highway`, and `laplace.chess` when `--configure-server-cache` runs, ensures every index (`laplace_schema_indexes()`), and reports `laplace status`.
   - `laplace status`.
   - It holds a lock per database and leaves while an ingest of it runs. `./deploy.sh drop` drops the database first, through the role, and deploys it again, empty; the workflow does that when dispatched with `drop`.
   - Operations checks the installed extension version, tables, tier 0 and highway with `verify.sh deployment`, then exercises indexed reads with `verify.sh reads`. The component lock advances after both checks succeed. A component dispatch can include other main revisions whose CI deployment jobs succeeded. A failed or skipped sibling stays at the verified revision. The operator can explicitly select every main with `advance=true`.
   - To run the [deployed database suites](../Reference/Checks.md#the-database-checks) separately, use `gh workflow run operate.yml -R SaltyPatron/Laplace-Operations -f action=verify-deployed`. This selects the revisions in the staging receipt and runs the PostgreSQL, Engine and MCP suites without a redeploy. They hold shared access while exercising the installed database and can delay a pending installation.

2. **Schema:** made by `CREATE EXTENSION laplace` itself (Laplace-postgres's install script).
   - `entity` is the strictly tier-free canonical handle table (`id blake3 PRIMARY KEY`, range-partitioned 16 ways `entity_0`..`entity_f` by the first hex digit of `id` — `[2,5,5]` is one `entity` row whether used as an IPv4 octet, pixel intensity, telemetry value, or word, and takes structural/modal form only in `physicality` trajectories). `physicality` carries tier/structural trajectories across 9 tier range partitions (`physicality_t0`..`physicality_t8plus`), giving 57 substrate leaf partitions in total alongside `attestation` and `consensus`.
   - Attestations (`attestation`) and standings (`consensus`) are range-partitioned 16 ways by the first hex digit of the claim's ID (`0`..`f`).
   - The schema also applies the planning settings for paths from [Database](Database.md#planning).

3. **Ingest:** `./ingest.sh [source...]`, or the `Laplace-Ingest` workflow (dispatched, with the sources as its input).
   - `laplace ingest` takes the sources named, or every source in `recipes/order`; what is recorded is passed over by its trunk.
   - While it runs, the write-ahead log it makes is read each minute (`pg_walinspect`) and summed by table and index.
   - The profiling path runs `laplace status` and `laplace bench` and stores measurements under `$LAPLACE_WORK/logs/ingest-runs/<operation-id>`. The installed path (`ingest.sh --installed`) checks the deployed Engine against the local database, ingests the selected sources and reads status without resetting statement counters or running benchmarks.
   - Linux deployment and ingestion write structured run and step events through `logger -t laplace-ops`. Use `journalctl -t laplace-ops -o cat` to inspect them on a systemd host. Command output stays on the caller's streams. An exit code describes the operation. Verify source admission against the selected database.

4. **Indexes:** `laplace deploy` creates every index before any data is loaded, and all indexes stay live throughout every ingestion batch. Indexes are never dropped for bulk loads, and GIN pending lists are kept drained continuously per batch (`laplace_clean_stage` and responsive autovacuum) rather than deferred to end-of-source.
   - IDs: B-tree.
   - Hilbert values: B-tree.
   - Real coordinates: 4D GiST.
   - IDs decoded from paths: GIN, which finds containers.
   - Attestations by claim and by witness: B-tree.

5. **Measurement:**
   - `laplace bench` measures every native operation.
   - `bench/bench_queries.py` in Laplace-postgres runs each query cold and warm, and reports execution and round-trip time, buffers read and hit, and the partitions the plan touched. No script or workflow runs it.
