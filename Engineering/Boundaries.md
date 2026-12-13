# Architecture boundaries

Architecture boundaries state which layer owns which law: the native engine owns every semantic operation, and SQL and C# orchestrate generated typed bindings to it.

> [!IMPORTANT]
> These boundaries apply across every active Laplace repository (`Laplace-Native`, `Laplace-postgres`, `Laplace-Engine`, `Laplace-MCP`, `Laplace-UCI`, `Laplace-Operations`, and `Laplace`). `Laplace` (the product application) converges onto the modular `Laplace-Native` + `Laplace-postgres` + `Laplace-Engine` packages (`one-substrate`) so every semantic law has one native implementation.

## Authority flow

```text
 External callers (OpenAI /v1/*, Web/Glome, Chess Lab, Foundry, MCP, UCI, CLI)
               |                                      |
               v                                      v
 C# thin hosts (Laplace.Hosting/Data/Mcp)    Native CLI/HTTP/UCI (Laplace-Engine, lpm)
               |                                      |
               +-------------------+------------------+
                                   |
          +------------------------+------------------------+
          | (0 DB round-trips)                              | (indexed binary probes & stage COPY)
          v                                                 v
 In-process Laplace-Native C                       PostgreSQL 18 + PostGIS + Laplace-postgres
 + mmap'd ROMs (tier0, flags, highway, chess)      + same Laplace-Native C beside GIN/GiST/B-tree
                                                            |
                                                            v
                                                   4 canonical substrate tables
                                                   (entity, physicality, attestation, consensus)
                                                   + app.* operational/billing tables
```

SQL and C# are peer orchestrators working alongside PostgreSQL's indexed C/SPI set probes. Neither becomes a rival semantic engine in managed code or ad-hoc scripting. Modularity in Laplace is **compounding overlap in one shared space, never vertical feature silos**: every corpus, lexicon, repository, `.git` history, compiler symbol graph, PGN archive, media stream, and Safetensors/GGUF checkpoint decomposes into the same 16-byte BLAKE3 IDs across the same four tables, and one native C `Forward + Highway A* + Gödel` loop (`src/forward/program.c`) steered by detached `.firmware` profiles serves conversation, code construction, chess, and discovery without domain-specific engine forks.

## Pure C17 core (`Laplace-Native`)

`Laplace-Native` is pure C17 compiled with `icx` (`-fp-model=precise`, `-ffp-contract=off` at deterministic identity/placement/geometry boundaries), plus `src/linalg/linalg.cpp` wrapping vectorized Eigen and Spectra (`LP_ISA_PACKET128` 128-bit `Packet2d`, `EIGEN_NO_CPUID`, `EIGEN_DONT_PARALLELIZE`: `lp_eigenmap`, `lp_procrustes`, and `lp_gram_schmidt` Householder QR) behind a pure `extern "C"` ABI (`include/laplace/linalg.h`). It owns:

- **Content identity (`lp_id`):** 16-byte BLAKE3-128 hashes (`uint8_t b[16]`) with zero domain byte, salt, tier prefix, or case folding; codepoint UTF-8 leaf hashing (`lp_id_codepoint`), singleton collapse (`n == 1` returns child `0`), and ordered $16n$-byte child composition (`lp_id_compose`, `lp_ref_compose`). `tier` has nothing to do with ID calculation and never exists on `entity`: `[2,5,5]` is one canonical tier-free `entity` handle (`id PRIMARY KEY`, range-partitioned 16 ways `entity_0`..`entity_f` by hex prefix) whether used as an IPv4 octet, pixel intensity, telemetry value, or word, and takes structural/modal shape only in `physicality` trajectories (`physicality_t0`..`physicality_t8plus`).
- **Memory-mapped fingerprinted ROMs:** `tier0.bin` (all 1,114,112 Unicode codepoints on the $S^3$ surface in DUCET/Super-Fibonacci order, stored sorted by 16-byte ID), `tier0.flags` (256-bit Unicode Character Database property records + `.layout`), `highway.bin` (shared concept/frame/bank slots and crosswalk edges generated from `manifest/` + `tier0.bin`), and `chess.bin` (canonical chess board, position, and transition tables).
- **Segmentation and compositional scalars:** Tailored UAX #29 grapheme/word/sentence/paragraph breakdown (`src/text/text.c`), adjacent identical-child run-length encoding in `M.run`, and universal compositional scalars (`255` $\rightarrow$ `['2','5','5']`) shared across prose, code literals, IPv4 octets, RGB(A) channels, PCM samples, and mathematical constants.
- **4D geometry and Hilbert locality:** Exact `__int128`-accumulated integer centroids ($m / 2^{53}$, truncated toward zero) strictly inside the 4-ball ($\sum_{d=0}^3 m_d^2 \le 2^{106}$, `lp_coord_inside`) and 64-bit 4D Skilling/BMI2 `pdep` Hilbert keys (`lp_hilbert4`, `lp_hilbert_key`).
- **Mantissa trajectory carriers and 64-bit bank masks:** Binary EWKB `POINT ZM` / `LINESTRING ZM` packing (`src/geom/geometry.c`), placing `43 + 43 + 42 = 128` child-ID bits plus `9 + 9 + 10 = 28` tagged spare bits (`4-bit tag + 24-bit payload`, such as `LP_SPARE_SCORE`) into IEEE-754 `binary64` X/Y/Z mantissas in `[0.25, 0.5)`, `53` exact integer metadata bits into `M` (`run30 / said3 / outcome2 / pos18`), and 64-bit `manifest/banks.tsv` carrier masks (`kind` 8@0 flags, `upos` 17@8 flags, `lexfile` 6@25 enum, `deprel` 6@31 enum, `vnrole` 6@37 enum, `wnframe` 6@43 enum).
- **Realized-curve 4D shape metrics:** Euclidean 4-ball chord distance, $S^3$ angular separation, discrete Fréchet (`lp_frechet4d` and outlier-tolerant Fréchet), Dynamic Time Warping (`lp_dtw4d`), Edit Distance on Real sequence (`lp_edr4d`), and Hausdorff distance (`lp_hausdorff4d`) over unpacked real `entity.coord` curves.
- **Consensus, lineage trust, and Fisher attribution:** Concave log-posterior Glicko-2 series solving (`lp_series`, `lp_series_update`, `lp_series_evaluate`, `lp_attest_series`) with bounded signed witness trust ($s_{\text{eff}} = 0.5 + t(s - 0.5)$), shared `dependence_root` precision saturation ($1/\omega_r^2$), and rooted Fisher information royalty attribution (`share_bp = 10000` integer conservation).
- **Realization, search, shared primitives, and SIMD dispatch:** Deterministic UTF-8 realization (`lp_realize`), best-first A* search frontier (`lp_frontier`), OS/buffer/JSON helpers (`Laplace::os`, `lp_buf_*`, `laplace/json.h`), hardware-accelerated MKL/Eigen/Spectra linear algebra, and one-time `cpuid`/`xgetbv` SIMD kernel selection (`src/core/cpu.c` over `scalar`, `sse2`, `avx2`, `avxvnni`, `avx512`, `avx512vnni`, capped by `LAPLACE_ISA` for parity testing).

## Client-determinism vs. in-database C/SQL split

Every semantic calculation lives once in `Laplace-Native` C, while execution pairs client RAM with PostgreSQL shared buffers according to **where the bytes already sit**:

- **In-process on the client (`0` DB round-trips):** `Laplace-Engine`, `Laplace-MCP`, `Laplace-UCI`, and C# (`Laplace.Native.Interop`) map `tier0.bin`, `tier0.flags`, `highway.bin`, and `chess.bin` directly into process memory and run pure deterministic operations locally — computing `lp_id`s, segmenting UAX #29 text, expanding `tier0.flags` case/property variants, computing 4D centroids and Hilbert keys, packing/unpacking EWKB path mantissas, encoding 64-bit `banks.tsv` masks, resolving highway slots and Syzygy tablebases, evaluating Fréchet/DTW/EDR on already-fetched curves, solving local Glicko-2 / Fisher math, and realizing UTF-8 (`lp_realize`) over cached paths. **Why:** because the ROMs are immutable and fingerprinted identically on client and server, crossing TCP, `libpq` framing, and the SQL executor for pure CPU/ROM math wastes round-trip latency and server cores while producing the exact same bits.
- **In-database in C and SQL/SPI (`Laplace-postgres`):** PostgreSQL (`laplace` DB) stores the four canonical substrate tables (`entity`, `physicality`, `attestation`, `consensus`) plus `app.*` operational schemas, and exposes C-backed set probes, relational SQL/SPI traversal operators, and bulk stage routines: B-tree frontier presence and batch fetches (`laplace_present_ids`, `laplace_entities`, `laplace_physicalities`, `laplace_standings`), GIN containment, role, and mask scans (`laplace_path_ops`, `laplace_mask_ops`, `laplace_holders`, `laplace_held_files`, `laplace_claims_each`, `laplace_couple`, `laplace_pull`, `laplace_forward`), 4D GiST box k-NN (`entity_coord` via `laplace_point4d_ops`; `laplace_angular4d_ops` is also provided as an extension operator class for angular k-NN) and Hilbert ball pruning (`laplace_hilbert_ball_ranges`), staged binary `COPY` merges and GIN pending-list cleanup (`laplace_merge_stage`, `laplace_enrich_stage`, `laplace_clean_stage`), cumulative series folding (`laplace_attest_series`), and containment royalty attribution (`laplace_attribution`, `laplace_source_attribution`). **Why:** these native C and SQL/SPI routines intersect posting lists, prune partitions, fold witness series, and execute indexed relational recursion directly next to PostgreSQL shared buffers rather than shipping gigabytes of raw tuples over TCP.

## Engine, HTTP, and MCP (`Laplace-Engine`, `Laplace-MCP`, `Laplace-UCI`)

- **`Laplace-Engine` (`laplace` CLI and `LaplaceEngine` `reader.h`):** Owns ROM generation (`tier0`, `flags`, `highway`, `chess`), in-place database deployment and extension reconciliation (`src/db/deploy.c` + `laplace.reconcile.sql`), the generic codec/Tree-sitter + compiled `.recipe` ingest VM (`src/ingest/`, `src/codecs/`, lock-free `src/core/table.c`, batched `stage.lp_*` binary `COPY`, per-witness `forget` and `sweep`), the single C `Forward + Highway A* + Gödel/OODA` loop (`src/forward/program.c`, `src/forward/pull.c`, `src/forward/forward.c`, `src/forward/ooda.c`) steered by detached `.firmware` files (`program.firmware`, `deductive.firmware`..`adversarial.firmware`, `chess.firmware`), shape-driven Safetensors/GGUF model assimilation (`raw_weight_bytes_retained = 0`) and native CPU Mold-a-Model `laplace-blake3-v1` checkpoint synthesis (`src/model/model.c`, `src/model/mold.c`), and PGN/Syzygy/trajectory chess pipelines (`src/chess/`).
- **`Laplace-MCP` (`lpm` + `Laplace::http`) and `Laplace-UCI`:** Thin native HTTP/MCP and UCI protocol shells calling `Laplace-Native` and `LaplaceEngine` directly without duplicating substrate, retrieval, or search logic.

## C# product orchestration (`Laplace`)

Managed code in `Laplace` consists of thin host and transport assemblies (`Laplace.Hosting`, `Laplace.Data`, `Laplace.Mcp`, `Laplace.Native.Interop`) that own:

- **HTTP and OpenAI-compatible API (`/v1/*`):** Cleanly maps standard request fields (`messages[]`, `system`, `max_tokens`, `temperature`, `stop`, and `seed`) onto typed session/turn trajectories, `.firmware` selection, and compute envelopes executed by the native Forward loop, returning response text alongside proof/attribution metadata without C# prompt concatenation or managed token sampling.
- **Interactive product surfaces:** Unified Web UI (`Laplace/web`) and 4D Glome explorer (always unpacking real `entity.coord` positions, never plotting raw `physicality.path` carrier mantissas), Chess Lab and Lichess bot streaming, and Foundry / Recipe Studio.
- **Tenancy, auth, and royalty accounting (`app.*`):** OIDC and API-key authentication, Knowledge Authority Package scoping, machine-cost Compute Envelopes, Patreon external entitlement witnessing, and `app.*` operational/billing tables (`app.billing_royalties` enforcing exact integer `SUM(share_bp) = 10000` conservation).

C# never computes BLAKE3 content IDs, segments or chunks text/code, case-folds strings, maintains per-format C# decomposers, blends heuristic search scores, or holds handwritten P/Invoke copies.

## Generated contracts

Cross-layer interfaces are generated deterministically from `Laplace-Native` headers and manifests and checked in CI so layers cannot drift:

- **Canonical C headers and manifests:** `Laplace-Native/include/laplace/*.h` and `Laplace-Native/manifest/{banks.tsv, slots/*.tsv, trust_classes.toml}` define all fixed-width ABI structs, `LP_API` entry points, 64-bit mask banks, highway slot vocabularies, and append-only witness trust priors.
- **PostgreSQL extension bindings:** `Laplace-postgres/manifest/function_bindings.tsv` (verified against `sql/*.sql*` and C exports by `Laplace-postgres/tools/check-function-bindings.mjs`) binds SQL functions and operator classes to `Laplace-Native` symbols and emits `laplace.reconcile.sql`.
- **Engine SQL contract:** `Laplace-Engine/src/db/pg_contract.h` and `Laplace-Engine/src/db/pg_contract.c` (verified against `Laplace-postgres` by `Laplace-Engine/tests/sql-contract-gate.py`) bind every `libpq` binary prepared call to the extension's exact signature.
- **C# native interop (`Laplace.Native.Interop`):** `Laplace-Native/tools/csharp/generate.mjs` parses Clang's JSON AST (`-Xclang -ast-dump=json`) of the public headers to generate `LaplaceNative.g.cs` (`[LibraryImport("laplace")]` declarations, structs, and enum constants) plus `abi.g.c` and `Abi.g.cs` (verified by `csharp_abi` for exact struct size and field-offset parity on `win-x64` and `linux-x64`, rejecting platform-varying C types such as `long`, unions, or bit-fields), while `ReadPathArchitectureGateTests` enforces one-substrate read/write routing in `Laplace`.
