# Games

The Engine reads PGN collections through its compiled chess grammar and Lichess opening tables through a TSV recipe with injected PGN move text.

## Sources

[`recipes/order`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/order) admits five PGN and opening sources ahead of `syzygy` ([Syzygy](Syzygy.md)):

| Source | Witness & trust class | Packaging | Recipe |
| --- | --- | --- | --- |
| `chess-com` | `Chess.com` source trunk (`StructuredCorpus`) | Chess.com PGN archives | [`recipes/chess-com/`](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/chess-com) |
| `twic` | `The Week in Chess` source trunk (`AcademicCurated` / OTB archive) | TWIC PGN issues | [`recipes/twic/`](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/twic) |
| `lumbras-gigabase` | `Lumbra's Gigabase` source trunk (`StructuredCorpus`) | Lumbra's Gigabase PGN archives | [`recipes/lumbras-gigabase/`](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/lumbras-gigabase) |
| `laplace-chess` | `Laplace` runtime witness (`AppDerived`) | PGN games played by Laplace in web, Lichess, Arena, and `fastchess` sessions | [`recipes/laplace-chess/`](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/laplace-chess) |
| `openings` | `Lichess chess-openings` source trunk (`AcademicCurated`) | Lichess TSV tables `a.tsv` through `e.tsv` (`eco`, `name`, `pgn`) | [`recipes/openings/`](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/openings) |

Each source has one corpus witness trunk; players, events, sites, clocks, and annotations sit under its records and never mint extra corpus witnesses. The compiled `tree-sitter-pgn` grammar feeds `Laplace-Engine/src/chess/chess.c` and `src/chess/chess_rules.c`, composing canonical BLAKE3 positions (`[board, side, castling, ep, …extra]`), pure state-to-state trajectories (`[P0, P1, P2, …, Pn]`), and witnessed `[P_k, P_{k+1}]` state transitions. Decisive and drawn completed games score their `[P_k, P_{k+1}]` transition series by mover outcome (`1-0`, `0-1`, `1/2-1/2`); unfinished games (`*`) record the trajectory without an outcome; opening rows bind `[P_n, "opening name", name]` and `[P_n, "Encyclopaedia of Chess Openings code", eco]` onto the replayed `[P0, …, Pn]` trajectory's terminal `position` (`product position`) without inventing a game result; and FIDE snapshots (`recipes/fide/players.recipe`) attest official player attributes onto shared `["FIDE", FideId]` highway nodes.

## Format, altitude inheritance & `["FIDE", FideId]` highway intersection

| Record | Fields in order | What a record is | Specification |
| --- | --- | --- | --- |
| PGN game | Seven Tag Roster (`Event`, `Site`, `Date`, `Round`, `White`, `Black`, `Result`), optional supplemental tags (`FEN`, `Variant`, `WhiteElo`, `BlackElo`, `WhiteFideId`, `BlackFideId`, `TimeControl`, `ECO`), then movetext | Pure `[P0, P1, …, Pn]` board-state trajectory + altitude-scoped occurrence (`[seat_0, seat_1]`, structured date/time-control/event, compositional decisecond ply clocks, commentary) + `[P_k, P_{k+1}]` transition attestations | [PGN Standard](https://github.com/fsmosca/PGN-Standard/blob/master/PGN-Standard.txt) §8.1.1, §8.2 |
| Opening row (`a.tsv`..`e.tsv`) | `eco`, `name`, `pgn` | ECO code and English opening name attested on terminal board state `Pn` alongside pure route `[P0, P1, …, Pn]` | Lichess `chess-openings` TSV specification |
| FIDE rating-list player (`fide`) | `FideId`, `Name`, `Federation`, `Sex`, `Title`, `Standard`, `Rapid`, `Blitz`, `BirthYear`, `Flag` | Official FIDE player record (`rating-list.snapshot.json` via `recipes/fide/players.recipe`) anchored on `["FIDE", FideId]` | FIDE Rating List snapshot |

Under the Recording and Altitude-Inheritance Laws ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md), [27. Chess](../Sequence/Chess.md), [30. Conflicts](../Sequence/Conflicts.md) R4, S1, K2), game occurrences never store `["White", name]` or `["WhiteElo", "2850"]` string key-value pairs, redundant `CurrentPosition`/`FEN` strings, URLs (`Link`, `ECOUrl`), raw `"[%clk …]"` strings, or per-ply copies of game-level metadata:

1. **Positional seats + `["FIDE", FideId]` highway nodes:** Seat `0` (White) and Seat `1` (Black) are positional inside `seats = [seat_0, seat_1]`; `ordinal % 2` combined with `P0.side` already identifies the mover on every ply. When FIDE snapshots or PGN `WhiteFideId`/`BlackFideId` tags are present, the player node is `["FIDE", FideId]` (`["FIDE", 1503014]`, matching Wikidata `P1440` without colliding with bare integer `1,503,014`), attesting localized and PGN name spellings (`"Carlsen, Magnus"`) onto that shared highway node while retaining `[fide_node, written_name, elo]` on the seat. Where an online or historical game carries only `White`/`Black` text and no `FideId`, the seat binds `[written_name, elo]` directly without fabricating synthetic player hashes or folding names.
2. **Player-bound compositional Elo ≠ Laplace Glicko-2 `consensus`:** Game-time `WhiteElo`/`BlackElo` values are decomposed as compositional numbers (`r_number(2830)`) bound directly to the player's seat (`[player, 2830]`) rather than anonymous `["WhiteElo", "2830"]` tuples, and FIDE `Standard`/`Rapid`/`Blitz` numbers attach at the FIDE player altitude—both kept strictly separate from Laplace's Glicko-2 claim `consensus` over `[P_k, P_{k+1}]` transitions and from `fastchess` + `Ordo` engine-ladder Elo ([30. Conflicts](../Sequence/Conflicts.md) K1, R4).
3. **Structured game & ply altitudes:** Dates decompose as `[Y, M, D]` integers, time controls as integer seconds (or `[base, increment]`), and `[%clk H:MM:SS(.d)]` comments as a single ply-aligned trajectory of compositional integer deciseconds (`0..N`, reusing shared numbers with zero string bloat). Custom start FENs decode directly into `P0 = line[0]`; SAN, UCI, FEN, and PGN tag headers are generated at the read edge (`laplace pgn`, `/v1/chess_game`).

## Record kinds

| Kind | How the source marks it | Laplace representation |
| --- | --- | --- |
| Played game | Seven Tag Roster + `1-0`, `0-1`, or `1/2-1/2` | Canonical `[P0, P1, …, Pn]` board-state trajectory shared across every game playing that state sequence, `[P_k, P_{k+1}]` transition claims scored for the mover, and altitude-scoped occurrence (`seats`, structured game header, optional decisecond `clocks`) |
| Custom start | `[SetUp "1"]` + `[FEN "…"]` | Trajectory begins directly at canonical position `P0` (`line[0]`), storing zero raw FEN strings (and `[half, full]` counters only when `!= (0, 1)`) |
| Chess960 / rule variants | `[Variant "Chess960" \| "Crazyhouse" \| "Atomic" \| "Antichess" \| "King of the Hill" \| "3-check" \| "Horde" \| "Racing Kings"]` | Rulesets are declarative axes in `Laplace-Engine/firmware/chess.firmware` executed by `src/chess/chess_rules.c` ([28. Games](../Sequence/Games.md)); variant names never pollute position hashes, default `Standard` is omitted at occurrence altitude, and variant-extra state (`hand`, `promoted`, `checks`) enters `P_k` only when non-empty |
| Incomplete game | `[Result "*"]` or abandoned/forfeit termination | `[P0, P1, …, Pn]` trajectory and occurrence header recorded as observed content with zero win/loss transition claims |
| Annotated study / puzzle | RAV variations `(…)`, `{comments}`, NAG glyphs (`$1`, `!?`), or composed puzzle solution | `[P0, P1, …, Pn]` trajectory plus ply-indexed commentary, variation state trajectories, and `[P_k, P_{k+1}, NAG]` judgments under the study's witness, distinct from played OTB occurrences |

## Recording & reading games on the unified substrate

Games played by Laplace across the web Chess Lab, Lichess bot sessions, Arena matches, and `fastchess` gauntlets ([27. Chess](../Sequence/Chess.md)) are written as standard PGN files (with `[%clk]` annotations) under `$LAPLACE_DATA/Games/Chess/laplace`, named by content BLAKE3 so identical games deduplicate, and admitted through `Laplace-Engine` (`laplace witness --as Laplace --class AppDerived FILE` or `laplace ingest laplace-chess`). Ad-hoc single PGN files admit directly via `laplace ingest FILE` using stock `pgn.recipe`.

All read surfaces—`Laplace-Engine` (`reader.h` / `program.c` under `chess.firmware`), `Laplace-MCP` (`/v1/chess_*`), and the `Laplace` web application (`Laplace.Native.Interop` over the canonical `laplace` database)—query the **same** 4 substrate tables (`entity`, `physicality`, `attestation`, `consensus`) via GIN set intersections over `P_k`, `[P0, P1, …, Pn]` trajectories, `[P_k, P_{k+1}]` transition standings, `["FIDE", FideId]` and positional `seats`, and live `Syzygy` probes, with no separate monorepo SQL schema or `laplace-mono` CLI.
