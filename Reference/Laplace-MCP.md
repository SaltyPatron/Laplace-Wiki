# Laplace-MCP

Laplace-MCP (`SaltyPatron/Laplace-MCP`) builds `lpm` and `Laplace::http`, exposing the modular C core, the `laplace` database, and `Laplace-Engine` over authenticated HTTP (`/v1/*`, `/mcp`) and stdio MCP without adding commands to `laplace`.

`lpm` links `Laplace-Native` (`find_package(LaplaceNative CONFIG REQUIRED)`), memory-maps `tier0.bin` and `highway.bin`, decomposes text locally with `lp_text_parts` / `lpm_identify`, queries PostgreSQL through `Laplace-postgres` set functions (`laplace_held_files`, `laplace_holders`, `laplace_containers`, `laplace_claims*`, `laplace_forward`, `laplace_frechet4d`, `laplace_attested`, `laplace_paths`), and invokes `laplace` for full-pipeline CLI operations (`ingest`, `hop`, `translate`, `degrees`, `pull`, `turn`).

## Modes and authentication

- `lpm check`: verifies `tier0.bin` mapping, `Holmes` (`5b7e40e9a23ae55eaccd45646934977d`) and `A` (`32684bfa28c0c84d6f210511aace0efc`) golden IDs, and wall bounds.
- `lpm id STRING` and `lpm text STRING`: offline client-side entity identification and UAX #29 tree inspection.
- `lpm mcp`: JSON-RPC 2.0 MCP server (`initialize`, `ping`, `tools/list`, `tools/call`) over standard input/output for local process callers.
- `lpm serve [HOST [PORT]]`: HTTP listener (`LAPLACE_MCP_HOST`, `LAPLACE_MCP_PORT`). Configured bearer tokens (`LAPLACE_MCP_TOKEN` or `LAPLACE_MCP_TOKEN_FILE`) are verified in constant time via `Authorization: Bearer <token>` on every request except `GET /health` (remote/non-loopback bindings require authentication without imposing an arbitrary 32-character secret floor on local loopback use).

## HTTP routes and MCP discovery

`POST /mcp` accepts both standard JSON-RPC 2.0 MCP envelopes (`tools/list`, `tools/call`) and `{ "op": "<name>", ... }` dispatch onto the `/v1/*` handlers; `GET /v1/surface` and `GET /v1/schema` report the live endpoint, 64-bit mask-bank, vertex-role, and tool schemas, while `GET /health` (liveness) and `GET /health/ready` (DB + `laplace` extension readiness) serve probes.

| Group | Tools / `/v1/<name>` routes | Contract |
| --- | --- | --- |
| Installed database | `api`, `op` | Discover exact signatures in the installed Laplace extension and invoke eligible read functions in the request snapshot. Only extension members with executable permissions and supported input types are eligible. |
| Engine | `describe`, `engine` | Discover the local CLI catalog and its effects. The `callable` field indicates eligibility through the generic read adapter. Use server-configured database, firmware, and file settings. |
| Chess | `chess_position`, `chess_game_openings`, `chess_tablebase`, `chess_players`, `chess_player`, `chess_games`, `chess_game` | Read positions, trajectories, endgame information, players and stored records. |
| Native schema | `schema` | Inspect the mapped highway, mask banks, roles, and tool inputs. |
| Substrate & catalog | `library`, `catalog`, `provenance`, `sources`, `ingest_status`, `recipe_plan`, `recipe_catalog`, `ingest`, `reindex` | Cursor-paginated source/file trunks via `kind` mask (`library`), exact table counts and read-only status (`catalog`), bounded containment DAG ancestry (`provenance`), witness trunks and trust (`sources`, `ingest_status`), `laplace ingest --plan` / `--catalog` (`recipe_plan`, `recipe_catalog`), and live file/workspace admission (`ingest`, `reindex`) |
| Code intelligence | `code_search`, `code_where`, `code_callers`, `code_callees`, `file_outline` | File and unit retrieval over stored containment, with BM25 from occurrence counts, unit length and the source's file frequencies (`code_search`), exact span/symbol containment and enclosing declarations (`code_where`), caller/callee graphs (`code_callers`, `code_callees`), and ordered declaration outlines (`file_outline`) |
| Geometry & ranking | `text`, `embeddings`, `shape`, `rerank` | Offline entity ID/4D coordinate/constituents (`text`, OpenAI-compatible 4D `embeddings`), stored-constituent 4D discrete Fréchet (`shape`), and native C containment-salience + 4D Fréchet document reranking (`rerank`) |
| Web & forward pass | `search`, `forward`, `hop`, `translate`, `degrees`, `pull`, `turn` | Entity discovery, containers, and claims (`search`, `hop`), trajectory continuations (`forward`), concept-bridged translation (`translate`), rated shortest-path distance (`degrees`), single-pass pull (`pull`), and the 11-stage stateful forward program (`turn`, defaulting to `--read` when `session` is omitted) |

### Operation arguments

Read `tools/list` on the selected server. Native `GET /v1/surface` lists the routes produced by that same tool table. Its `database_catalog` and `engine_catalog` link to the running catalogs. Older builds have static lists. The managed hosted MCP interface has its own tool definitions and access checks.

- Query `api` with `{"filter":"constituents"}`. Copy the complete signature into `op` and give every positional input in `args`, including any defaulted arguments. An array parameter occupies one slot. Use `{"signature":"laplace_text_id(text)","args":["A"]}` to obtain an ID. Geometry values use hex EWKB. Optional `max_rows` limits the response and sets `truncated` when more rows exist.
- Query `engine` with `{"operation":"firmware","options":{"operation":"pull"}}`. Supply positional text in `operands` and named flags in `options`. The service binds values against `describe`. Server paths and connection settings cannot be overridden through this tool.
- Use `code_search` with `{"query":"salience attestation consensus","scope":"docs","match":"all"}` for same-file intersections. Scope filters by file format. Use `data` for structured data and `all` for the combined search. `incomplete` reports an excluded hub or an unfinished traversal. `truncated` reports a shorter response. Each result names the file, unit and matched term IDs. A file can contain both a declaration and a reference. Inspect `laplace_constituents` and `laplace_testimony` for the individual claims and witnesses.
- The native reader uses the configured database role. A bearer token authenticates access to that service. Per-principal delegation, billing and evidence restrictions must be verified separately on a hosted deployment.

The read-only workspace evidence check in `Laplace-MCP/tests/workspace-evidence.py` compares tool discovery over stdio and authenticated loopback HTTP, stored source bytes, occurrence claims, scoped testimony and rank stability. It requires a registered workspace. A source plan alone cannot supply those results.

Earlier reference measurements named `Sherlock Holmes` (`d91895c654f33a108a63bb64f10ca69f`) in under a millisecond from mapped `tier0.bin`. `laplace_containers` took 3.96 ms. Fréchet distance to itself was `0` and to `Holmes` was `0.221`. Ingesting a 43-byte file took 0.2 s and returned the file trunk as an exact container. Measure the selected build and corpus before relying on those timings.
