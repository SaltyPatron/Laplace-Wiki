# Reference

Reference documents the machine as built, exactly: every artifact with its byte layout, every table as its DDL, every native function, SQL function, command, and file grammar with its contract, every configuration value with its default and its consumer, the pipeline as the engine runs it, and the checks that prove each part.

The specification pages say what Laplace is. The [Sequence](../Sequence/README.md) says the order it is built and operated in. Reference documents the built modular stack across all active repositories: `Laplace-Native` (the shared C library and generated `Laplace.Native.Interop` bindings), `Laplace-postgres` (`CREATE EXTENSION laplace` and `laplace.reconcile.sql`), `Laplace-Engine` (`laplace` CLI, compiled `.recipe` VM, `.firmware`, and `src/forward/program.c`), `Laplace-MCP` (`lpm` and `Laplace::http`), `Laplace-UCI`, `Laplace-Operations` (`components.lock.tsv`, build, deploy, and verification), and `SaltyPatron/Laplace` (thin C# product host for `/v1/*` OpenAI-compatible API, unified `Laplace/web` UI and Glome, Chess Lab, Foundry, and `app.*` auth/billing over the single `laplace` database). Where deployed code still differs from the canonical invention (such as `tier` remaining on `entity`), the page flags it explicitly as a defect to eliminate rather than normalizing drift.

Conventions. A name in fixed width is exact as it appears in a source or a file: `lp_id_compose`, `physicality_t2`, `LAPLACE_TIER0`. A byte layout is given in the order the bytes are written, little-endian unless stated. "Measured" values come from the reference machine in [Research: Engine Measurements](../Research/Engine.md) and name the operation they measured. [Monorepo: How it differs](Monorepo.md#how-it-differs-from-the-split-repositories) records the retired legacy monorepo differences.

- [Repositories](Repositories.md): what each active repository holds, what it builds, and the artifact graph between them.
- [Monorepo](Monorepo.md): `SaltyPatron/Laplace` product surfaces and retired legacy monorepo differences.
- [Environment](Environment.md): every variable and setting, its default, and who reads it.
- [Build](Build.md): the flags, presets, targets, scripts, and the tests that run after a build.
- [Formats](Formats.md): the byte layouts: IDs, the tier-0 record, the flags, coordinates, Hilbert values, packed paths, wire and COPY formats.
- [Schema](Schema.md): the tables, partitions, indexes, and settings, as DDL.
- [SQL](SQL.md): every type, operator, and function the extension installs.
- [Native](Native.md): every public header and function of the shared library, by module, with its contract.
- [CLI](CLI.md): all thirty-one commands of `laplace`, their options, inputs, outputs, and exit status.
- [Recipes](Recipes.md): the source, format, and recipe grammars, the compiled scanner/Tree-sitter VM, the stock recipes, and how a file becomes a trunk.
- [Firmware](Firmware.md): the firmware file grammar, its defaults, and `program.firmware`.
- [Ingest](Ingest.md): the ingest pipeline as the engine runs it, phase by phase, with its statements and its counters.
- [Reads](Reads.md): the read commands and 11-stage forward program, the statements each issues, and what is computed where.
- [Laplace-MCP](Laplace-MCP.md): `lpm` and `Laplace::http`, exposing the 25-tool HTTP and MCP surface over `Laplace-Native`, `Laplace-postgres`, and `Laplace-Engine`.
- [Checks](Checks.md): every check that proves the machine: native golden tests, structural integrity invariants, isolated DDL/lifecycle checks, live deployed-database checks, operation benchmarks, and query benchmarks.
- [Glossary](Glossary.md): the terms, each defined once.
- [Types, masks and the highway](Types.md): types are content and highway slots: perf-caches, values in vertices, 64-bit masks, layers, segmentation, repeats, the extension owning the schema.
