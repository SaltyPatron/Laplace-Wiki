# Repositories

Eight active repositories form Laplace: `Laplace-Native` (the shared C library), `Laplace-postgres` (the PostgreSQL 18 extension), `Laplace-Engine` (`laplace` CLI and `LaplaceEngine`), `Laplace-MCP` (`lpm` and `Laplace::http`), `Laplace-UCI` (UCI chess interface), `Laplace` (thin C# product host and unified `Laplace/web` UI), `Laplace-Operations` (build, deploy, and agent sync), and `Laplace-Wiki` (documentation).

## What each holds

| Repository | Version | Holds | Builds | Links |
| --- | --- | --- | --- | --- |
| Laplace-Native | 0.2.0 | `include/laplace/*.h` (eight public headers: `laplace.h`, `consensus.h`, `geometry.h`, `highway.h`, `json.h`, `linalg.h`, `perfcache.h`, `tier0.h`); `src/{codecs,consensus,core,geom,isa,linalg,os,text}/`; `manifest/` (`banks.tsv`, `trust_classes.toml`, `slots/*.tsv`, `maps/*.tsv`); `tools/csharp/` AST binding generator; `tests/`; `cmake/` | `Laplace::laplace_static` and `Laplace::laplace`, `Laplace::text` (ICU 78), `Laplace::model` (MKL and OpenMP), `Laplace::linalg` (Eigen and Spectra), `Laplace::math` (CORE-MATH), `Laplace.Native.Interop` NuGet, `laplace-tier0` | BLAKE3, CORE-MATH, libm, pthread |
| Laplace-postgres | the project version in `CMakeLists.txt`; the extension version is `default_version` in `laplace.control` | `src/*.c`; `manifest/function_bindings.tsv`; `sql/laplace.sql.in` with `sql/operations.sql`, `sql/api.sql` and `sql/path_set_match.sql`, from which the build generates the install script, the `laplace-storage:<hash>` stamp, and `laplace.reconcile.sql` for in-place routine updates; `laplace.control`; `bench/bench_queries.py` | `laplace.so` / `laplace.dll` into PostgreSQL's `pkglibdir`; the control, install, and reconcile SQL files into `sharedir/extension` | `LaplaceNative` package (`Laplace::laplace_static`, `Laplace::text`), PostgreSQL 18 headers, PostGIS geometry serialization |
| Laplace-Engine | 0.2.0 | `src/{chess,codecs,core,db,forward,ingest,model}/`; `recipes/`; `firmware/*.firmware`; `tools/build_grammars.sh` | `laplace` CLI executable and `LaplaceEngine` library | `LaplaceNative` (`Laplace::text`, `Laplace::laplace_static`, `Laplace::math`, `Laplace::model`), BLAKE3, the tree-sitter runtime, libpq, OpenMP, zlib, dl |
| Laplace-MCP | 0.2.0 | `native/*.c` | `lpm` and `Laplace::http` | `LaplaceNative`, libpq, `LaplaceEngine` |
| Laplace-UCI | 0.2.0 | UCI protocol adapter and Lichess connector | `laplace-uci` | `LaplaceNative`, `LaplaceEngine` |
| Laplace | product host | `app/Laplace.slnx` (thin C# `/v1/*` OpenAI API, auth, tenancy, billing/royalties), `db/schema/*.sql`, unified `web/` UI + Glome | .NET product host and unified `Laplace/web` UI | `Laplace.Native.Interop`, `LaplaceEngine`, PostgreSQL 18 (`laplace` + `app.*`) |
| Laplace-Operations | ops | `laplace.env`, `laplace.ps1`, `components.lock.tsv`, `setup.sh`, `build.sh`, `deploy.sh`, `ingest.sh`, `agents/` canonical rules + `sync.ps1`, CI workflows | build/deploy/verify orchestration | host toolchain |
| Laplace-Wiki | docs | canonical architecture, specification, operations, engineering, and reference documentation | documentation + `tools/check_wiki.py` | |

`Laplace-postgres`, `Laplace-Engine`, and `Laplace-MCP` consume `Laplace-Native` as an installed CMake/native package (`find_package(LaplaceNative CONFIG REQUIRED)`) and keep no copy of anything in it: every layer shares one native implementation of every semantic operation.

`SaltyPatron/Laplace` hosts the unified product surfaces (OpenAI-compatible `/v1/*` API, unified `Laplace/web` UI and 4D Glome explorer, Chess Lab, Foundry / Mold-a-Model synthesis and export, and `app.*` auth/billing/royalties) over the modular native substrate (`Laplace-Native`, `Laplace-postgres`, `Laplace-Engine`, `Laplace-MCP`, `Laplace-UCI`), replacing the retired `Laplace-MCP/web` UI and pre-modular substrate copies. `Laplace-Prototype` and `Laplace-Refactor` are historical/frozen archives, never active development surfaces.

## The artifact graph

```mermaid
flowchart LR
    UCD[Unicode data<br>$LAPLACE_UCD] --> T0[tier0.bin<br>laplace tier0]
    UCD --> FL[tier0.flags + .layout<br>laplace flags]
    BL[BLAKE3, CORE-MATH,<br>ICU 78, tree-sitter] --> NAT[liblaplace, liblaplace_text<br>Laplace-Native]
    NAT --> EXT[laplace.so, laplace--1.12.sql<br>Laplace-postgres]
    NAT --> ENG[laplace<br>Laplace-Engine]
    GR[grammar sources] -->|build_grammars.sh| SO[libtree-sitter-*.so<br>$LAPLACE_GRAMMARS]
    SO --> ENG
    EXT --> DB[(PostgreSQL 18 + PostGIS<br>laplace deploy)]
    T0 --> DB
    FL --> DB
    T0 --> ENG
    FL --> ENG
    MAN[banks.tsv, slots/, maps/<br>Laplace-Native manifest] -->|laplace highway| HW[tier0.highway + .layout, .keys]
    HW --> DB
    HW --> ENG
    REC[recipes/, order] --> ENG
    FW[program.firmware] --> ENG
    DATA[corpora<br>$LAPLACE_DATA] --> ENG
    ENG -->|COPY, set statements| DB
    DB -->|paths, standings| ENG
```

An arrow is a build-time or run-time dependency: the artifact at its tail must exist, at the version the head was built or configured for, before the head can run. Tier 0 and the flags are generated from the Unicode data by the engine and read by both the engine and the extension; the two must map the same file, which [`laplace status`](CLI.md#laplace-status) checks by fingerprint.

## Historical archives (`Laplace-Prototype`, `Laplace-Refactor`)

`Laplace-Prototype` established the initial golden Tier-0 IDs, coordinates, and Hilbert values reproduced by `Laplace-Native`'s CTest suites, and is kept strictly as a historical reference rather than an active test bench or schema authority. `Laplace-Refactor` is a frozen historical archive.
