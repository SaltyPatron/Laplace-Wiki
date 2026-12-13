# SQL

The extension installs one type, `blake3`, its operators and operator classes, and 246 extension routines: 236 C functions calling Laplace-Native, 6 SQL functions, 2 PL/pgSQL functions (`laplace_schema_indexes`, `laplace_ensure_stage`), one PL/pgSQL procedure (`laplace_measure_attestations`), and one aggregate; every pure function is `IMMUTABLE STRICT PARALLEL SAFE` unless stated, so a constant argument folds at plan time and a lookup by computed ID becomes an index lookup.

`sql/laplace.sql.in`, `sql/api.sql`, and `sql/operations.sql` declare them under the content-addressed extension version; `src/*.c` defines them. The extension is installed by the deployment (`laplace deploy`), and its regression cases run against the deployed database afterwards ([Checks](Checks.md#the-database-checks)); a script that does not install fails the deployment.

## The type

| Object | Definition |
| --- | --- |
| `blake3` | 16 fixed bytes, `INTERNALLENGTH = 16`, `ALIGNMENT = char`, `STORAGE = plain`; text form 32 hexadecimal digits (`blake3_in`, `blake3_out`); binary send and receive as the raw 16 bytes |
| `=`, `<>`, `<`, `<=`, `>`, `>=` | byte comparison (`memcmp`), with commutators, negators, and the standard selectivity estimators; `=` hashes and merges |
| `blake3_ops` | the default B-tree operator class, `blake3_cmp` |
| `blake3_hash_ops` | the default hash operator class: `blake3_hash` takes the first 4 bytes as the hash, `blake3_hash_extended` hashes all 16 with a seed |

## Identity

| Function | Returns | Computes | Native |
| --- | --- | --- | --- |
| `laplace_cp_id(integer)` | `blake3` | a codepoint's ID | `lp_id_codepoint` |
| `laplace_text_id(text)` | `blake3` | a text's codepoints composed directly as one word | `lp_id_codepoints_utf8` |
| `laplace_compose(blake3[])` | `blake3` | the composition of the given IDs in order | `lp_id_compose` |
| `laplace_id(text)` | `blake3` | the entity the engine records for the same text: `laplace_id('Sherlock Holmes')` is `[[S,h,e,r,l,o,c,k], ' ', [H,o,l,m,e,s]]` | `lp_text_decompose` over the mapped tier 0, composing without recording |
| `laplace_tier(text)` | `smallint` | that entity's tier | the same |
| `laplace_parts(text)` | `blake3[]` | its constituents in order, repeats included: candidate-set input for GIN filtering (`path @> laplace_parts('…')` filters unordered set containment; exact ordered phrase runs are verified by `laplace_follows` / SIMD vertex scan) | `lp_text_parts` |
| `laplace_codepoint(blake3)` | `integer` | the codepoint an atom is, or NULL | `lp_tier0_codepoint` |

## Paths

| Function | Returns | Computes | Native |
| --- | --- | --- | --- |
| `laplace_path_ewkb(blake3[])` | `bytea` | the EWKB path of these children | `lp_ewkb_path` |
| `laplace_path(blake3[])` | `geometry` | SQL: `ST_GeomFromEWKB(laplace_path_ewkb($1))` | |
| `laplace_vertex_ids(geometry)` | `blake3[]` | the distinct IDs a path holds, the GIN key; `COST 10000`, measured: at lower costs the planner scans the partition of whole books and decodes every one on every lookup, 90 ms of a 111 ms query | `lp_xyz_to_id` per vertex |
| `laplace_path_times(geometry, blake3[])` | `SETOF (id blake3, times bigint)` | how many times a path holds each given ID, runs included, only the IDs it holds; `COST 1000 ROWS 4`; one pass over the path with a binary search per vertex | `lp_m_run` |
| `laplace_follows(geometry, blake3[])` | `blake3[]` | the ID after every run of the phrase inside the path; `COST 1000` | `lp_follows` |
| `laplace_text(blake3)` | `text` | the entity recomposed to its text: paths read through SPI one level of the DAG at a time, the walk Native `lp_realize` (exact text; a record reads as its thing, its claims and voices left out); `STABLE` | `lp_realize`, `lp_tier0_codepoint`, `lp_ewkb_vertices` |

### Containment and the GIN

| Object | Definition |
| --- | --- |
| `path @> blake3[]` | `laplace_path_contains`: unordered set containment — whether the path contains every distinct ID in the given array (ignoring order and multiplicity); exact phrase order/repeats require a follow-up vertex scan (`laplace_follows` / `lp_follows`); `COST 10000` outside the index; `RESTRICT = laplace_path_sel, JOIN = laplace_path_joinsel` |
| `path && blake3[]` | `laplace_path_overlaps`: whether the path holds any of the given IDs; the same cost and selectivity estimators |
| `laplace_path_ops` | GIN operator class for `geometry`, `STORAGE bytea`: strategy 3 `&&`, strategy 7 `@>`, strategy 8 `^@`, strategy 9 `@^`; support 1 `byteacmp`, 2 `laplace_gin_extract_value` (the sorted distinct constituent IDs of the path), 3 `laplace_gin_extract_query`, 4 `laplace_gin_consistent` (exact for unordered set membership with `recheck = false` — callers needing exact sequence order or multiplicity must run `laplace_follows` / vertex verification), 6 `laplace_gin_triconsistent` |

## Geometry on real coordinates

| Function | Returns | Computes | Native |
| --- | --- | --- | --- |
| `laplace_distance4d(geometry, geometry)` | `float8` | Euclidean distance between two POINT ZM | `lp_distance4` |
| `laplace_hilbert4(geometry)` | `bigint` | the sign-flipped Hilbert key of a POINT ZM (`h ^ 0x8000000000000000`, matching `entity.hilbert` and `laplace_hilbert(text)`) | `lp_hilbert_key(lp_hilbert4)` |
| `laplace_inside(geometry)` | `boolean` | whether a POINT ZM is inside the wall, exactly | `lp_coord_inside` |
| `laplace_centroid4d_ewkb(geometry)` aggregate | `bytea` | the exact 4D centroid of POINT ZM values, as EWKB; `laplace_centroid4d_step` and `laplace_centroid4d_final` | `lp_centroid4_exact` |

## Shape measures

Each takes two paths' real-coordinate vertex sequences, POINT ZM or LINESTRING ZM, never packed paths:

| Function | Returns | Measure |
| --- | --- | --- |
| `laplace_frechet4d(geometry, geometry)` | `float8` | discrete Fréchet distance, `lp_frechet4` |
| `laplace_frechet4d(geometry, geometry, integer)` | `float8` | with up to *k* interior vertices of each skipped, 0 ≤ *k* ≤ 8, `lp_frechet4_outliers` |
| `laplace_dtw4d(geometry, geometry)` | `float8` | dynamic time warping, `lp_dtw4` |
| `laplace_edr4d(geometry, geometry, float8)` | `bigint` | edits, vertices within `eps` equal, `lp_edr4` |

## Tier 0 in place

Coordinates from the memory-mapped tier 0 at `laplace.tier0`, computed in the backend, so a constant expression folds at plan time into a direct B-tree or GiST index lookup:

| Function | Returns | Computes | Native |
| --- | --- | --- | --- |
| `laplace_text_coord_ewkb(text)` | `bytea` | the real coordinate of the text's word composition, as a POINT ZM | `lp_ref_compose` over atoms |
| `laplace_text_coord(text)` | `geometry` | SQL: `ST_GeomFromEWKB(laplace_text_coord_ewkb($1))` | |
| `laplace_text_hilbert(text)` | `bigint` | its sign-flipped Hilbert key (`h ^ 0x8000000000000000`, matching `laplace_hilbert4` and `entity.hilbert`) | `lp_hilbert_key(lp_hilbert4)` |
| `laplace_cp_coord_ewkb(integer)` | `bytea` | a codepoint's coordinate | the tier-0 record |
| `laplace_coord_ewkb(text)`, `laplace_coord(text)` | `bytea`, `geometry` | the real coordinate of the entity `laplace_id` names, by the one decomposition of text | `lp_text_decompose` |
| `laplace_hilbert(text)` | `bigint` | its Hilbert value | |
| `laplace_fingerprint()` | `text` | the BLAKE3-256 of the tier 0 the database computes with, 64 hex digits; `STABLE` | `lp_tier0_fingerprint` |

## The flags that go with tier 0

Read from the memory-mapped flags at `laplace.flags` by the standard's own names; no table is read. Names match by UAX #44's loose rule.

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_flags(integer)` | `bytea` | a codepoint's 256 bits |
| `laplace_said(integer, text)`, `laplace_said(blake3, text)` | `text` | what a property is of a codepoint or an atom: `laplace_said(65, 'General_Category')` is `Uppercase_Letter`; NULL when the entity is not an atom or the property is unknown |
| `laplace_is(integer, text, text)`, `laplace_is(blake3, text, text)` | `boolean` | whether a property has a value: `laplace_is(id, 'script', 'Greek')` |

## Consensus

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_confidence(rating float8, deviation float8, k float8 DEFAULT 2)` | `float8` | how hard a strand tugs back: the chance the claim beats the anchor, rating 1500, read *k* deviations below its rating, `lp_confidence` |

## The forward pass over a prompt

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_forward(ids blake3[], fan bigint)` | `SETOF (i integer, j integer, paths bigint, runs bigint, next blake3, times bigint)` | for contiguous segments `[i..j]` of the prompt's constituents (including single-codepoint words/morphemes in CJK, mathematics, and code, without arbitrary constituent caps): the observations holding its parts (claims left out), how many hold it as an ordered run, and what follows the run in each, counted, one row per continuation; a segment held by nothing returns one row with `next` null. `STABLE`, kept plan |
| `laplace_containers(parts blake3[], bits smallint[])` | `SETOF (entity blake3, path geometry, tier smallint, mask bigint)` | every path holding all of the parts, above them, with the bits asked for; with no bits, the mask takes no part in the statement (any of no bits would send the mask index over every row) |

## The web

Each plans its statement once per backend and keeps the plan; each call is one executor run over a set. A claim's tier is one above its highest part, so the claims holding an entity are read above the entity's tier only, through the container index, joined to the consensus. `bits` are the mask bits a row must have (`'{}'`: any row); `refuse` the predicates a firmware refuses, taken out before the fan (`'{}'`: none).

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_claims(parts blake3[], fan bigint, bits smallint[], refuse blake3[])` | `SETOF (entity blake3, path geometry, rating float8, deviation float8, volatility float8, matches bigint)` | the claims holding all of the parts, at most `fan` |
| `laplace_claims_each(ids blake3[], fan bigint, bits smallint[], refuse blake3[])` | `SETOF (i bigint, entity blake3, path geometry, rating float8, deviation float8, volatility float8, matches bigint)` | the same for each ID on its own, `i` its place in `ids` |
| `laplace_fills(keys blake3[])` | `SETOF (entity blake3, id blake3, times bigint, tier smallint)` | every path above the lowest key that holds any of them, and what follows each key in it, counted |
| `laplace_paths(ids blake3[])` | `SETOF (entity blake3, path geometry)` | the paths of a set of entities: one level of the DAG a call |
| `laplace_middle_any(geometry, blake3[])` | `boolean` | whether any of the IDs is held between a path's first vertex and its last: a refused predicate |
| `laplace_salience(occ blake3[], scope blake3[] DEFAULT NULL)` | `SETOF (ord integer, id blake3, tier smallint, df bigint, total bigint, info_bits float8, span_lift float8, loss_contrast float8, salience float8)` | microsecond GIN entry + bitmap contraction probe over `physicality_paths` (and optional `scope` witnesses): returns exact holder cardinality `df` (even above `fan`, eliminating binary `hub` blindness), continuous self-information $I(e) = -\log_2\frac{\text{df}+1}{N+1}$, local span/frame contraction `span_lift`, `WIN`/`LOSS` outcome contrast `loss_contrast`, and combined normalized `salience` |
| `laplace_couple(occ blake3[], fan bigint, refuse blake3[], shape smallint, shape_n float8, keep integer)` | `SETOF (entity blake3, occ integer, route smallint, rating float8, deviation float8, volatility float8, via blake3, rel blake3, tier smallint, distance float8, vertices blake3[])` | COUPLE as one native operator: route 0, every claim holding an occurrence (its other end); route 1, every observation holding an occurrence, at most `fan` each; route 2, the `keep` observed directed curves nearest the observation's own, nominated by GIN and **salience-weighted** 4D GiST query centroid ($\sum w_i x_i / \sum w_i$, never flat `1/N` over spaces/glue) and measured natively (`shape` -1 none, 0 Fréchet, 1 Fréchet with `shape_n` outliers, 2 DTW, 3 EDR within `shape_n`). `occ` in a row is the occurrence it answers, 1-based, 0 for shape |
| `laplace_roles_of(left_ids blake3[], right_ids blake3[], fan bigint DEFAULT NULL)` | `SETOF (ordinal bigint, entity blake3, path geometry)` | role-bearing compositions matching `left_ids` / `right_ids` |
| `laplace_roles_of(left_ids blake3[], right_ids blake3[], fan bigint, kinds smallint)` | `SETOF (ordinal bigint, entity blake3, path geometry)` | role-bearing compositions filtered by bitmask `kinds` (bit `0`: records, bit `1`: claims; default `3` = both); `STABLE PARALLEL SAFE` |
| `laplace_schema_indexes()` | `void` | every index of [Schema](Schema.md#the-indexes), each `IF NOT EXISTS`; PL/pgSQL |

## Direct-AM substrate reads and realization

Zero-SPI Direct-AM C functions inspect partitioned `entity`, `physicality`, `attestation`, and `consensus` partitions without SQL 256-partition `Append` planning or per-row round trips (`STABLE PARALLEL SAFE`):

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_present_mask(ids blake3[])` | `boolean[]` | presence boolean per ID via single-partition primary-key probe on `entity` |
| `laplace_known_files(ids blake3[])` | `SETOF (ordinal bigint, id blake3)` | subset of `ids` present in `entity`, with 1-based input ordinal |
| `laplace_attestation_games(ids blake3[])` | `SETOF (ordinal bigint, games bigint)` | witness game counts from `attestation` by trunk ID (`id`) |
| `laplace_standing_counts(ids blake3[])` | `(matched bigint, orphaned bigint)` | counts matched `consensus` standings and orphaned IDs across partitions |
| `laplace_attestation_count(target_witness blake3 DEFAULT NULL)` | `bigint` | total or per-witness claim testimony row count across `0..f` partitions (excluding `claim = witness` self-registration rows) |
| `laplace_nonempty()` | `(has_entities boolean, has_standings boolean)` | early-exit partition scan indicating whether any `entity` or `consensus` rows exist |
| `laplace_entity_tier_sample()` | `SETOF (tier smallint, estimated bigint)` | sampled structural tier distribution from non-empty `physicality` tier partitions (`physicality_t0`..`physicality_t8plus`) |
| `laplace_entity_tier_count(target_tier smallint)` | `bigint` | exact trajectory count at `target_tier` on `physicality` |
| `laplace_replay_export(include_files boolean DEFAULT false)` | `SETOF (claim blake3, trunk blake3, games float8, tokens float8, score float8, "position" integer)` | streams non-file (or all) `attestation` rows across `0..f` partitions for offline replay/evaluation |
| `laplace_label_text(id bytea, null_if_hex boolean DEFAULT false)` | `text` | single-entity realized label, returning `NULL` instead of hex fallback when `null_if_hex = true` |
| `laplace_label_array(ids bytea[], null_if_hex boolean DEFAULT false)` | `text[]` | batch realized labels matching `ids` order, returning `NULL` entries instead of hex fallback when `null_if_hex = true` |
| `laplace_hilbert_neighbors(anchor geometry, exclude_id blake3 DEFAULT NULL, k integer DEFAULT 16, target_tier smallint DEFAULT 0)` | `SETOF (id blake3, hilbert bigint, anchor_hilbert bigint)` | nearest entities by signed Hilbert distance on `entity_hilbert` (filtered to `physicality` `target_tier` when specified) |
| `laplace_constellation_sample(buckets integer DEFAULT 64)` | `SETOF (ord integer, id blake3, x float8, y float8, z float8, m float8, radius float8, path_len integer, hilbert bigint)` | stratified `entity` sample across Hilbert/partition buckets with realized 4D coordinates and radius |

## The highway and the banks

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_type(list text, value text)` | `integer` | a type's slot in a list, from its content |
| `laplace_type_key(list text, key text)` | `integer` | the slot a resource's key names, through the highway's `.keys` |
| `laplace_type_id(list text, slot integer)` | `blake3` | the ID of a slot's content |
| `laplace_type_edges(a text, slot integer, b text)` | `integer[]` | the slots of list `b` a slot of list `a` maps to |
| `laplace_highway_fingerprint()` | `text` | the highway's fingerprint; `STABLE` |
| `laplace_bank_bit(bank text, value text)` | `smallint` | a value's bit in a bank, its frozen slot; -1 when the bank does not hold it; an error for a bank that does not exist |
| `laplace_bank_of(blake3)` | `(bank text, grp text, carrier text, "bit" smallint)` | the bank a type is a value of, and its bit; nulls for none |
| `laplace_mask_has(bigint, smallint)`, `laplace_mask_has_all(bigint, smallint[])`, `laplace_mask_has_any(bigint, smallint[])` | `boolean` | the operators `?`, `?&` and `?\|` on flag-bank bits (`kind` 8@0, `upos` 17@8), with `laplace_mask_sel` / `laplace_mask_joinsel` selectivity; enum banks (`lexfile` 6@25, `deprel` 6@31, `vnrole` 6@37, `wnframe` 6@43) are matched as full discrete fields via `(mask & laplace_mask_field(bank)) = laplace_mask_slot(bank, value)` |
| `laplace_mask_ops` | GIN operator class for `bigint`, `STORAGE smallint` | strategies 1 `?`, 2 `?&`, 3 `?\|`: indexes flag-bank bits (`kind`, `upos`) by bit position; enum banks (`lexfile`, `deprel`, `vnrole`, `wnframe`) store discrete `slot + 1` integers rather than one-hot flags and require discrete field/bank-tagged keys rather than raw `__builtin_ctzll` bit extraction (current `gin_mask.c` extracting all 64 bits via `__builtin_ctzll` is a known bug for enum banks) |

## Settings

`laplace.tier0`, `laplace.flags` and `laplace.highway` name the perf-caches (`PGC_SUSET`); `laplace deploy` sets each on the database, and each backend maps the file on first use.

## Observability

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_isa()` | `text` | `cpu: …; dispatch: …`, the CPU's features and the level the dispatcher uses; `STABLE` |
| `laplace_estate_summary(exact boolean DEFAULT false)` | `jsonb` | substrate estate summary (`database`, `extversion`, partition/index counts, sizes, entity/physicality/attestation/standing counts); `exact = false` reads `pg_class` / syscache metadata with zero partition `table_open` or OS `stat()`, and `exact = true` skips 0-block partitions; `STABLE PARALLEL SAFE` |

## Provenance, scoped consensus, and attribution

`attested` in `Laplace-Engine/src/db/walk.c` calls `laplace_attested`. PostgreSQL reads recorded testimony and resolves unstored claims through containment in `Laplace-postgres/src/provenance.c`. The `trunk` column identifies the source or file. The boolean `witness` indicates whether that trunk is a registered witness.

`Laplace-postgres/src/attribution.c` computes shares per claim with `laplace_attribution` and across distinct claims with `laplace_source_attribution`. Only the two `laplace_source_*` functions below accept a source scope. An empty scope selects all sources. A nonempty scope restricts testimony before solving. Shares total 10,000 basis points for each group with positive information. Zero information earns zero shares.

| Function | Returns | Computes |
| --- | --- | --- |
| `laplace_register_witnesses(witnesses regclass)` | `bigint` | registers canonical witness self-registration rows `(claim = witness, games = 0, tokens = 0, score = 0, "position" IS NULL, trust NOT NULL)` carrying `(lineage, trust)` once per witness prior to parallel attestation publication (`VOLATILE STRICT`) |
| `laplace_attested(claims blake3[])` | `SETOF (claim blake3, trunk blake3, games float8, tokens float8, score float8, "position" integer, trust float8, witness boolean)` | rolls up testimony by claim and trunk |
| `laplace_attested(claims blake3[], include_files boolean)` | `SETOF (claim blake3, trunk blake3, games float8, tokens float8, score float8, "position" integer, trust float8, witness boolean)` | includes file trunks in the containment walk when `include_files` is true |
| `laplace_attested_series(claims blake3[])` | `SETOF (claim blake3, trunk blake3, games float8, tokens float8, score float8, "position" integer, trust float8, witness boolean, dependence_root blake3)` | returns individual series before source rollup, including explicit dependence roots when present |
| `laplace_attribution(claims blake3[])` | `SETOF (claim blake3, trunk blake3, games float8, tokens float8, score float8, trust float8, share_bp integer)` | assigns each witness trunk its share within each claim |
| `laplace_source_attribution(claims blake3[], scope blake3[] DEFAULT '{}')` | `SETOF (source_id blake3, claims_touched bigint, games bigint, fisher_weight float8, share_bp integer)` | sums Fisher information by source across the selected claims and allocates shares once across sources |
| `laplace_source_standings(claims blake3[], scope blake3[] DEFAULT '{}')` | `SETOF (claim blake3, rating float8, deviation float8, volatility float8, matches bigint)` | solves each selected claim from the scoped testimony and its dependence roots |

## How the engine calls the database

The engine never calls scalar helper functions in its hot paths; it computes IDs, coordinates, and paths itself with the same native code and asks the database only to find, fold, attribute, and write through coarse set-based operators. The statements it issues are listed under [Ingest](Ingest.md#the-statements) and [Reads](Reads.md). The query benchmark, MCP server, billing settlement, and interactive SQL use the functions above.
