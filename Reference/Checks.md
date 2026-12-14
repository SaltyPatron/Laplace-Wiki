# Checks

Every check that proves the built machine: the native golden tests, end-to-end database integrity proofs, the engine's own checks during ingest, the fingerprint comparison of `laplace status`, isolated DDL/lifecycle checks and live deployed-database checks, the operation benchmark, and the query benchmark.

## The three core proofs

System-wide verification is anchored on three real end-to-end proofs executed against the live `Laplace-Native` + `Laplace-postgres` + `Laplace-Engine` stack:

1. **Proof 1 — `db-roundtrip` (Decomposition → PostgreSQL → Byte-Exact Recomposition):** Decompose real multi-domain inputs (UTF-8 text, XML, TSV/CSV, JSON/JSONL, Turtle, CoNLL-U, PGN) bottom-up (**Leaf → Trunk**) on the client using `tier0.bin` and `highway.bin`, deduplicate top-down (**Trunk → Leaf**) against PostgreSQL, stage whole files in `UNLOGGED` `stage.*` tables, merge into `public.*`, and recompose 100% byte-for-byte from PostgreSQL alone while asserting all structural and geometric invariants.
2. **Proof 2 — The Linguistic Super Highway (`highway.bin` Perf-Cache & Crosswalk Hops):** Build the self-contained `highway.bin` perf-cache alongside `tier0.bin` without requiring raw corpus definitions on disk or a `.nodes` sidecar dump, and verify $O(1)$ 64-bit mask banks (`kind`, `upos`, `lexfile`, `deprel`, `vnrole`, `wnframe`) and cross-source identifier indexing, filtering, and interchange hops (`ili` ↔ `Synset` ↔ `vaframe` ↔ `pbroleset` ↔ `vnclass` ↔ `fnframe`).
3. **Proof 3 — Full Multi-Corpus Ingestion (`recipes/order`):** Ingest the full corpus suite on top of Proofs 1 and 2 with one source trunk and one witness per corpus, verifying cross-corpus convergence on highway identifier nodes, database-side `laplace_attest_series` folding into `consensus`, multi-hop translation, and containment provenance (`laplace_attested` / `laplace_attribution` / `laplace_source_attribution` → Fisher-information `share_bp` summing to `10000` basis points).

## The native tests

`ctest` in Laplace-Native, each executable against the tier 0 at `LAPLACE_TIER0`, both compilers:

| Test | Checks |
| --- | --- |
| `identity` | every codepoint's ID equals tier 0's; no duplicate codepoint IDs; `A` is `32684bfa28c0c84d6f210511aace0efc`; `Holmes` is `5b7e40e9a23ae55eaccd45646934977d` and equals the composition of its codepoints; one-child collapse; invalid UTF-8 rejected |
| `coord` | no tier-0 point outside the wall; every tier-0 Hilbert value recomputes; truncation toward zero; no overflow in the sum; the wall exact at its edge |
| `geometry` | every ID round-trips through the mantissas; every packed value in `[0.25, 0.5)`; a three-run path is `9 + 32·3` bytes with three vertices and run lengths 3, 1, 1; a pure repeat is one POINT ZM of 37 bytes with the run in M and type `0xC0000001` |
| `follows` | over random paths and phrases, the continuations found equal the expected, count and content; run across `LAPLACE_ISA` levels (`scalar`, `sse2`, `avx2`, `avxvnni`, `avx512`, `avx512vnni`) |
| `consensus` | Glickman's example gives `1464.06 / 151.52 / 0.05999`; trust 1 plays at deviation 0, 0 carries no information; negative trust equals flipping the outcome; `lp_attest_series` bounds single-witness ratings by `s_eff = 0.5 + \|t\|(score − 0.5)` and `lp_series` is strictly invariant to witness arrival order |
| `shape` | identical sequences: Fréchet 0, DTW 0 over N steps, EDR 0; a stray vertex sets Fréchet above 4, skipping it gives 0, one EDR edit, DTW adds its distance once; a repeat is nothing to Fréchet and DTW and one EDR edit; `outliers 0` equals Fréchet |
| `pull` | 5,000 entities reached; a dearer chain is not kept, a cheaper one is; the cheapest comes first; a closed entity stays closed; entities come out in cost order, every one once |
| `flags` | `A` is `Uppercase_Letter`, `a` `Lowercase_Letter`; scripts Latin, Greek, Han; alef `Right_To_Left`; `Alphabetic`, `White_Space`, `Emoji`; `U+10FFFF` `Unassigned`, `U+D800` `Surrogate`; values by short and long name |
| `text` | `[H,o,l,m,e,s]` a tier-1 word of 6 parts; `Sherlock Holmes` tier 2 of 3 parts in order, the space a codepoint, its coordinate the average and inside the wall; one codepoint is that codepoint; an ID that is no codepoint |
| `csharp_abi` | generated `Laplace.Native.Interop` P/Invoke signatures, struct sizes/offsets, and calls match the compiled `liblaplace` binary |
| `confidence` (in `consensus`) | 1774.3 / 93.3 reads 0.624 at *k* = 2 and 0.829 at *k* = 0; cost 0.472; copies counted once, 1.986 |

## Structural integrity invariants

Every loaded database must satisfy the canonical substrate invariants, verified against `tier0.bin` and the live four tables:

1. every stored composition has a matching physicality;
2. entity IDs are globally unique (never duplicated across tiers);
3. all 1,114,112 codepoints are deterministic in `tier0.bin` and present in `entity` when seeded;
4. nothing falls outside the wall, `Σ m² ≤ 2^106` in exact integer arithmetic over every entity;
5. pure repeats `[n, n, …]` sit exactly on `n`'s coordinate, for repeats of codepoints and of compositions;
6. IDs recompute bit-for-bit from children alone, repeats included;
7. tiers strictly increase along parent-child trajectory edges;
8. the depth law: each composition sits at least as deep in $B^4$ as its constituents' average;
9. arbitrary ingested documents recompose byte-for-byte from PostgreSQL alone, matching the original BLAKE3 digest;
10. re-ingesting identical content collides on the exact same content trunk and inserts zero duplicate entities.

Historical note: `Laplace-Prototype` established the initial golden Tier-0 hashes and prototype checks, but all active qualification runs against the real built `Laplace-Native` / `Laplace-postgres` / `Laplace-Engine` schema.

## The engine's checks

- **During ingest**: every non-curated file recomposed from the node table and compared with its bytes, a mismatch exiting 1; a part not read whole reported and exiting 1; `nodes` reported against `reused`; a recipe that does not load stopping its source.
- **`laplace status`**: the database's `laplace_fingerprint()` against this engine's `lp_tier0_fingerprint`, reporting the same or **DIFFERS**; the counts by tier; the semantics counts; the indexes present.
- **`laplace deploy`**: every statement's success, and `laplace status` after.
- **`laplace ingest --no-load`**: the whole decomposition and the recompose check without writing.

## The database checks

Database verification has two distinct, complementary layers:

1. **Isolated fresh-DB DDL and destructive lifecycle tests in CI:** component CI may spin up an isolated fresh PostgreSQL 18 database to verify `CREATE EXTENSION laplace`, in-place `laplace.reconcile.sql` upgrades, `laplace deploy --prepare` / `--configure-server-cache`, `load()`, `projection`, `replay`, and destructive `forget`/`sweep` edge cases without risking live data. Isolated fresh-DB tests verify DDL and destructive mechanics — they never substitute for live populated qualification.
2. **Live deployed-database qualification** runs on explicit request. On `hart-server` the Operations action `verify-deployed` runs `verify.sh tests` against the populated PostgreSQL 18 `laplace` database through the installed extension, `laplace` and `lpm`. The following suites exercise that installation.

| Component | Runner | What runs |
| --- | --- | --- |
| Laplace-postgres | `tests/deployed.sh` | the regression cases of `tests/regression_cases.txt` through `pg_regress --use-existing`, each case in a rolled-back transaction; every extension C function bound to the installed module; ingestion writer privileges; `tests/stage-lifecycle.py` and `stage_overlap` isolation spec |
| Laplace-Engine | `tests/deployed/run.sh` | deployed integration suites (`reader_depth`, `presence_frontier`, `pg_plan_lifecycle`, forward pass, model assimilation/export, chess) |
| Laplace-MCP | `tests/deployed/run.sh` | `code-where`, `read-snapshot`, `chess-games` through the release's `lpm` (`lpm mcp` / `lpm serve`) |

Checks running against the shared deployed database never damage live data:

- Deployed integration checks use isolated `check-*` witness trunks (`Laplace check ...`), assert only on their own witness trunks and composed IDs, and retract their test witnesses cleanly with `laplace forget`.
- SQL regression cases run inside rolled-back transactions.

## The operation benchmark

`laplace bench`, one line per operation; the reference machine's values, one core:

| Operation | Reference |
| --- | --- |
| wall check | 296 M/s |
| exact centroid | 211 M points/s |
| ID into and out of the mantissas | 104 M/s |
| 4D Hilbert value | 12 M/s, 83 ns |
| codepoint ID | 8 to 12 M/s |
| Glicko-2 matchup | 7.8 M/s |
| vertex scan | 14.2 GB/s scalar, 15.0 GB/s AVX2 |
| 4D squared distances | 1.1 G/s scalar, 1.4 G/s AVX2 |
| discrete Fréchet 1,000 × 1,000 | 3.8 ms |

## The query benchmark

`Laplace-postgres/bench/bench_queries.py [conninfo] [warm_runs] [setting=value …]`: ten queries, each once cold with PostgreSQL's buffers evicted and then `warm_runs` times, reporting the server's execution time from `EXPLAIN (ANALYZE, BUFFERS)`, the client round trip, buffers read and hit, the partitions the plan touched, and the first rows. The queries compute their IDs and coordinates in place with the `IMMUTABLE` functions, so the database is only asked to find and count:

| Query | Reference, warm | Partitions |
| --- | --- | --- |
| a word by computed ID, every partition | 0.08 ms | 14 |
| a word by computed ID and tier | 0.02 ms | 1 |
| `Sherlock Holmes` by the ID of its own tree | | 1 |
| a word never recorded | 0.01 ms | 1 |
| every container of `Holmes`, GIN | 0.80 ms | 52 |
| the run `Sherlock Holmes` inside containers | 1.76 ms | 52 |
| what follows "the capital of " | 24.7 ms | 52 |
| what fills `[Captain, ' ', ?]` | 9.2 ms | 52 |
| the 16 word segments nearest `king` in 4D, GiST | 7.7 ms | 16 |
| everything attested about `dog` with its confidence | | |

Query benchmarks execute against the four canonical tables (`entity`, `physicality`, `attestation`, `consensus`) with `EXPLAIN (ANALYZE, BUFFERS)` verifying index usage and partition pruning on populated corpora.

## Live P5 qualification coverage

End-to-end qualification against populated PostgreSQL 18 verifies: real CLI/HTTP multi-turn chat (`laplace turn` and `/v1/chat/completions`), external `llama.cpp` execution of Mold-a-Model exported checkpoints, real compiler/test repair via Gödel/OODA, `fastchess` Elo ladder for substrate chess, tenant/authority isolation, exact `SUM(share_bp) = 10000` royalty attribution, and real browser walkthroughs of the unified `Laplace/web` UI.
