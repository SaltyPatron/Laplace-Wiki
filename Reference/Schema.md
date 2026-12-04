# Schema

`CREATE EXTENSION laplace` makes the schema: a database is a Laplace database by that statement alone, as PostGIS makes `spatial_ref_sys` by its own. `laplace deploy` creates the database if missing, installs the extensions, configures the database's `tier0`, `flags`, `highway`, and `chess` perf-caches, creates and verifies every index (`laplace_schema_indexes()`), and registers the highway's identifier entities directly from the mapped highway perf-cache. The leaf partitions' data goes with `pg_dump`.

## The four tables

| Table | Columns | Storage & keys |
| --- | --- | --- |
| `entity` | `id blake3`, `coord geometry(PointZM)` (the real 4D coordinate), `hilbert bigint`, `mask bigint` (`CHECK laplace_mask_valid`) | Canonical tier-independent content handles uniquely keyed by `id PRIMARY KEY`, range-partitioned 16 ways by the first hex digit of `id` (`entity_0`..`entity_f`, `RANGE (id)`). `tier` has nothing to do with ID calculation and does not belong on `entity`: `[2,5,5]` is one `entity` handle whether used as an IPv4 octet, pixel intensity, telemetry value, or word, taking structural/modal form only in `physicality` trajectories ([30. Conflicts](../Sequence/Conflicts.md) P4). |
| `physicality` | `entity blake3`, `tier smallint`, `path geometry` (the constituents' IDs in X/Y/Z; each vertex's M its run, role, outcome, and position: [Physicality](../Storage/Physicality.md#physicality)), `mask bigint` (`CHECK laplace_mask_valid`) | 9 tier range partitions (`physicality_t0`..`physicality_t8plus`, `RANGE (tier)`), referencing `entity(id) ON UPDATE CASCADE` |
| `attestation` | `claim blake3`, `witness blake3` (the source's trunk ID), `lineage blake3` (or NULL), `games bigint`, `tokens bigint`, `score double precision`, `"position" integer` (or NULL), `trust double precision` (nullable, `CHECK (trust IS NULL OR trust BETWEEN -1 AND 1)`) | 16 ways by the first hex digit of the claim's ID (`attestation_0`..`attestation_f`, `RANGE (claim)`), each with `fillfactor` 80; `UNIQUE NULLS NOT DISTINCT (claim, witness, lineage)`; `CHECK` constraint `attestation_row_shape` separating canonical witness self-registration rows `(claim = witness, games = 0, tokens = 0, score = 0, "position" IS NULL, trust IS NOT NULL)` (storing `(lineage, trust)` once per witness) from claim testimony rows `(claim <> witness, games > 0, tokens >= games)` (storing `lineage = NULL, trust = NULL` unless an explicit per-claim `LP_SAID_DEPENDENCE` override is present, hydrating `(lineage, trust)` from the self-registration row on read) |
| `consensus` | `claim blake3` (primary key), `rating double precision`, `deviation double precision`, `volatility double precision`, `matches bigint` | 16 ways by the first hex digit of the claim's ID (`consensus_0`..`consensus_f`, `RANGE (claim)`), each with `fillfactor` 80 (updated in place) |

An ID is the extension's type `blake3`: 16 bytes, the BLAKE3 hash. Hilbert values are stored with the top bit flipped (`h ^ 0x8000000000000000`) so signed `bigint` order is unsigned Hilbert order. `physicality.path` uses `STATISTICS 0` because histograms over bit-packed carrier doubles are meaningless; `enable_parallel_append` and per-partition `parallel_workers` remain under normal PostgreSQL planner control (see [Operations: Database](../Operations/Database.md#planning)). All leaf partitions (`relkind = 'r'`) are registered with `pg_extension_config_dump` so `pg_dump` includes partition data (registering only partitioned parent tables does not dump leaf partitions in PostgreSQL).

## The mask

Both `entity.mask` and `physicality.mask` are fixed 8-byte 64-bit carriers (`bigint`, [Claims: Masks](../Semantics/Claims.md#masks)) partitioned into disjoint fields by Laplace-Native's `manifest/banks.tsv` ([Types: Masks](Types.md#masks)):

- **Flag banks** (one true/false bit per slot, OR-combinable and GIN-indexed by bit position): `kind` (8 bits at offset 0: claim, record, tuple, file) and `upos` (17 bits at offset 8).
- **Enum banks** (storing `slot + 1`, `0` = absent, compared as discrete field values via `laplace_mask_field` / `laplace_mask_slot`): `lexfile` (6 bits at offset 25), `deprel` (6 bits at offset 31), `vnrole` (6 bits at offset 37), and `wnframe` (6 bits at offset 43). Bits `49..63` (15 bits) remain free.

Operators: flag-bank bit operators `mask ? bit`, `mask ?& bits`, `mask ?| bits` (`smallint` / `smallint[]`, `laplace_mask_has`, `_has_all`, `_has_any`), and exact enum-field comparison `(mask & laplace_mask_field(bank)) = laplace_mask_slot(bank, value)`. `laplace_bank_bit(bank text, value text) → smallint` returns a flag-bank bit position (and errors on enum banks). `laplace_bank_of(blake3) → (bank, grp, carrier, bit)` gives the bank a type's ID belongs to.

## The indexes

`laplace_schema_indexes()` (`sql/operations.sql`) creates and verifies every index on the partitioned parents during install and reconcile; all indexes remain live throughout ingestion and are never dropped for bulk loads:

- `entity_hilbert` on `entity (hilbert, id)`;
- `entity_mask` on `entity USING gin (mask laplace_mask_ops) WITH (gin_pending_list_limit = 32768)`;
- `entity_coord` on `entity USING gist (coord laplace_point4d_ops)` (32-byte outward-rounded `float32[8]` `laplace_box4d` keys with exact heap recheck; `laplace_angular4d_ops` is also provided as an extension operator class for angular k-NN without a redundant default index);
- `physicality_paths` on `physicality USING gin (path laplace_path_ops, mask laplace_mask_ops) WITH (gin_pending_list_limit = 32768)` — one composite GIN over decoded vertex IDs and mask fields, kept continuously drained per batch via `laplace_clean_stage` and responsive autovacuum;
- `physicality_assertions` partial GIN on `physicality USING gin (path laplace_path_ops) WITH (gin_pending_list_limit = 32768) WHERE laplace_path_has_roles(path, 6)`;
- `attestation_witness_reg` partial unique covering index on `attestation (claim) INCLUDE (lineage, trust) WHERE claim = witness` (~16 KB, covering canonical witness self-registration rows); per-witness retraction (`laplace forget <witness>`) additionally requires an index on `attestation (witness)` so deleting a witness does not sequentially scan all 16 claim partitions;
- `consensus_standing` on `consensus (laplace_confidence(rating, deviation, 2::double precision) DESC, matches DESC, claim) WHERE matches > 0`.

## The highway, in place

`laplace.highway` names the perf-cache; `laplace_type(list, value)` gives a type's slot from its content, `laplace_type_key(list, key)` the slot a resource's key names (through the `.keys` file), `laplace_type_id(list, slot)` the content's ID, `laplace_type_edges(a, slot, b)` the slots one type maps to in another list, `laplace_highway_fingerprint()` the fingerprint every install agrees on.

## Versions

`Laplace-postgres` hashes persistent storage DDL (`CREATE TYPE blake3` and the four table definitions in `sql/laplace.sql.in`) into `laplace-storage:<16-hex>` (`COMMENT ON TABLE entity`) separately from the full install script hash (`default_version` in `laplace.control`), and emits `laplace.reconcile.sql` for all replaceable C and SQL routines, casts, operators, opclasses, and indexes. When storage DDL is unchanged, `laplace deploy` prepares a transition script and runs `ALTER EXTENSION laplace UPDATE TO ...` in place while keeping all loaded rows and indexes intact; `laplace deploy --recreate` drops and recreates the database only when the persistent storage layout changes. Never run `DROP EXTENSION laplace CASCADE` in place: the tables' columns and indexes depend on the extension's types and functions.
