# Database

PostgreSQL's defaults suit small general-purpose servers; Laplace tunes memory, I/O, and planning to its hardware and to the way it uses geometry and indexes.

`sudo ./setup.sh settings` makes every setting here with `ALTER SYSTEM`, from the declaration at the top of `setup.sh`, and restarts the server itself when one marked *restart* changed; while an ingest is running, the restart waits for the next run of `setup.sh`. The values in the examples are the reference machine's, with 125 GB of RAM, 12 threads, and an NVMe heap.

## Memory

| Setting | Rule | Example |
| --- | --- | --- |
| `shared_buffers` | about a quarter of RAM, sized to fit the reserved huge pages; *restart* | 31 GB on 16,744 huge pages of 2 MB |
| `huge_pages` | `on`, failing fast if reserved huge pages are unavailable rather than silently falling back; verify `huge_pages_status` is `on` | |
| `effective_cache_size` | the memory the page cache can use | 88 GB |
| `work_mem` | generous: Laplace runs few, heavy sessions | 256 MB |
| `maintenance_work_mem` | large: GIN index builds use it all | 8 GB |

`SHOW shared_memory_size_in_huge_pages` gives the number of huge pages the server needs. `setup.sh` (part `kernel`) writes `vm.nr_hugepages` to `/etc/sysctl.d/60-laplace.conf`: that need, or the declared buffers' if larger, and 3% over.

## I/O

| Setting | Rule | Example |
| --- | --- | --- |
| `io_method` | `worker`, unless `io_uring` passes a cold-read stress test on the running kernel; *restart* | `worker` |
| `io_workers` | about two thirds of the cores | 8 |
| `effective_io_concurrency`, `maintenance_io_concurrency` | high on SSDs | 256 |
| `random_page_cost` | 1.1 on SSDs | |
| `default_toast_compression` | `lz4`: long paths are compressed and decompressed often | |

The stress test drops the operating system's page cache and PostgreSQL's buffers before every round, so that every read goes to disk. Each round then runs a parallel index build and a parallel scan. On Linux 5.15, `io_uring` failed 1 of 12 parallel index builds with "could not read blocks: Operation canceled", while `worker` failed none and ran 5–10% faster.

## Write-ahead log

| Setting | Rule | Example |
| --- | --- | --- |
| `max_wal_size` / `min_wal_size` | three eighths of the log's volume, read from the volume (setup.sh): the log runs past it under load while a checkpoint catches up, and a checkpoint a whole cycle late still leaves a quarter free. At 64 GB on a 64 GB volume it filled the volume and stopped the server. `max_slot_wal_keep_size` is held to the same bound | 24 GB / 4 GB |
| `wal_buffers` | large enough that a bulk load's backends do not fill it; *restart* | 256 MB |
| `wal_compression` | `zstd`: a load's log is mostly full-page images of random-key indexes. **Measured** on 23,450 of ConceptNet's B-tree images: 3,781 bytes a page against lz4's 4,711 (-20%), at 57 µs a page against 17, about a quarter of one core at 6,500 images a second | |
| `checkpoint_timeout` | 15–30 min (bounded crash-recovery window; keep WAL volume bounded through batched set merges rather than stretching checkpoints to an hour) | 20 min |
| `checkpoint_completion_target` | 0.9 | |
| `bgwriter_lru_maxpages` | high, so the background writer cleans buffers before backends must | 1000 |

Every page a checkpoint has not yet seen modified goes into the log whole the first time it changes (a full-page image), and each is compressed by the backend that writes it. Keep standard durable ACID WAL settings (`wal_level = replica`, `synchronous_commit = on`) so point-in-time recovery and replication remain intact; bound WAL write amplification through Hilbert-ordered batched merges and properly sized `wal_buffers` / `max_wal_size` rather than disabling durability or stretching checkpoints to an hour.

Each batch streams novel entities and paths via binary `COPY` into `UNLOGGED` `stage.lp_*` tables (`stage.lp_entity_*`, `stage.lp_physicality_*`) and merges them set-wise in Hilbert order into the partitioned `public.*` tables (`laplace_merge_stage`, `laplace_enrich_stage`), folding per-witness `(claim, games, score)` series into `public.attestation` and `public.consensus` through `laplace_attest_series` incrementally per batch rather than deferring consensus until source end. Two-phase commit (`PREPARE TRANSACTION`) across per-partition connections is retired:

| Setting | Rule | Example |
| --- | --- | --- |
| `max_prepared_transactions` | `0`: bulk staging uses `UNLOGGED` `stage.lp_*` binary `COPY` and set-wise merge rather than cross-connection `PREPARE TRANSACTION`; *restart* | `0` |

## Planning

PostgreSQL and PostGIS assume that a geometry's coordinates are positions and that a function in an index is cheap. A Laplace path's coordinates are packed IDs, and its index key decodes a whole trajectory, so the defaults misjudge both:

| Setting | Value | Why |
| --- | --- | --- |
| Cost of `laplace_vertex_ids` | 10,000 | At lower costs the planner scans the partition of whole books and decodes every one on every lookup. |
| Statistics on `physicality.path` | 0 | Histograms of packed IDs mean nothing: `ANALYZE` took 332 s with them and 2.5 s without. |
| `enable_parallel_append` | `on` (PostgreSQL default) | Cross-partition scans benefit heavily from parallel append (**measured** on `laplace_containers` of Sherlock Holmes, 101 rows: 573 ms with `on` vs. 3,780 ms with `off` — a 6.6× speedup), while selective single-key lookups already skip worker launch via normal planner cost thresholds. |
| `parallel_workers` on physicality partitions | default (planner-chosen) | Let PostgreSQL decide parallel workers per partition from relation size and query cost instead of hardcoding `0`. |
| `gin_pending_list_limit` on the container index (each partition) | 32 MB | A search reads the pending list. At the default 4 MB the list spilled every few thousand paths; at 256 MB one containment read 4,731 buffers and took 22.8 ms versus 9 buffers and 0.17 ms when drained. Keep pending lists small and drained continuously during ingest via `laplace_clean_stage` and responsive autovacuum. |
| `jit` | `on` (with PostgreSQL's `jit_above_cost` threshold) | Short indexed lookups already stay below `jit_above_cost` and skip JIT automatically, while large analytical scans keep JIT compilation available. |
| `max_parallel_maintenance_workers` | about half the cores | Index builds, including GIN, run in parallel. |
| `max_worker_processes`, `max_parallel_workers`, `max_parallel_workers_per_gather` | the cores and four; the cores; half the cores | |
| `temp_tablespaces` | `pgtemp`, on its own volume | |

## Vacuum

PostgreSQL's autovacuum defaults do not drain a GIN pending list during a load. The cost limit is 200, shared by every worker, and each worker sleeps 2 ms when it reaches that. Insert-triggered vacuum waits until the table has grown by 20%. A pending list then sits until something else merges it, and every containment scans it.

| Setting | Value | Why |
| --- | --- | --- |
| `autovacuum_vacuum_cost_delay` | 0 | The heap is on NVMe. Manual `VACUUM` is already unthrottled. |
| `autovacuum_vacuum_cost_limit` | 2000 | The default 200 is the whole budget, split across the workers. |
| `autovacuum_max_workers` | half the cores | Same width as index builds. `autovacuum_worker_slots` is already 16, so this does not restart. |
| `autovacuum_naptime` | 10 s | The 57 substrate leaf partitions (`16` hex range partitions on `entity`, `9` tier range partitions on `physicality`, `16 + 16` hex range partitions on `attestation` and `consensus`) are not visited promptly on a 60 s nap during a load. |
| `autovacuum_vacuum_scale_factor` | 0.05 | The default 0.2 waits for a fifth of a large partition to die. |
| `autovacuum_analyze_scale_factor` | 0.02 | |
| `autovacuum_vacuum_insert_scale_factor` | 0.01 | Insert-only vacuum is what reaches a GIN pending list. The default waits for 20% growth. |
| `autovacuum_work_mem` | 1 GB | At -1 each worker takes `maintenance_work_mem`, which is 8 GB. |

## Observability

| Setting | Value |
| --- | --- |
| `shared_preload_libraries` | `pg_stat_statements, auto_explain`; *restart* |
| `pg_stat_statements.track` | `all` |
| `auto_explain.log_min_duration` | 5 s |
| `track_io_timing`, `track_wal_io_timing` | on |

`ALTER SYSTEM SET shared_preload_libraries` takes an unquoted list. A quoted `'a,b'` is stored as one library named `a,b`, and the server then does not start. `ALTER SYSTEM` also rejects values the running binary does not know, such as `io_uring` before a server built with liburing runs.

## Access

`setup.sh` (part `access`) writes the whole of `pg_hba.conf`, never a line added to what is there, and listens on every address with `ssl` on, `port` 5432, and `max_connections` 100:

| Who | How |
| --- | --- |
| `postgres` over the socket | peer |
| `laplace` over the socket | peer, through the map `laplace`: the members of the shared group, the runners' user, the server's user |
| `laplace` and `postgres` from this host | scram-sha-256 |
| `laplace` and `postgres` from `$LAPLACE_LAN` | scram-sha-256 over TLS only |
| anything else without TLS | rejected |

The runtime role `laplace` is `LOGIN NOSUPERUSER` with ownership/privileges scoped to the `laplace` database and extension maintenance functions (cluster-wide superuser operations remain restricted to `postgres` during privileged host setup). Its password is kept in `/etc/laplace/pgpass` and copied into each operator's `~/.pgpass`. The firewall allows the port from `$LAPLACE_LAN`.
