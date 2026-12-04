# Syzygy

The Syzygy endgame tablebases provide exact WDL/DTZ reads for any installed piece count (3–5, 6, or 7 pieces) and record canonical endgame state trajectories (`[P0, P1, …, Pn]`) attested once at game altitude, including drawn lines and full 5-valued WDL distinctions.

## Source

| Source | Packaging | Recipe |
| --- | --- | --- |
| `syzygy` | Syzygy tables, `NAME.rtbw` (WDL) and `NAME.rtbz` (DTZ), for whatever piece-count sets are installed (3-4-5, 6, or 7 pieces) | [Syzygy](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/syzygy) |

The witness is the tablebase, one trunk; its class is `StandardsDerived`, the class [`trust_classes.toml`](https://github.com/SaltyPatron/Laplace-Native/blob/main/manifest/trust_classes.toml) gives tablebases. The files are kept under `$LAPLACE_DATA/Games/Chess/syzygy/<set>/`. A table's `.rtbw` is the source's file. Its `.rtbz` beside it is read only by the probe. The source comes after the chess sources in `recipes/order` (`chess-com`, `twic`, `lumbras-gigabase`, `laplace-chess`, `openings`), because its recorded closing trajectories connect directly to the endgame positions games reach while live probes also answer any unseen tablebase position on demand.

## Format

A table is not a list of positions. It is an index over the placements of its material, folded by the board's symmetries (8 for a pawnless table, the left-right mirror for one with pawns) and compressed with pair encoding; the values are right only where no capture decides the position, and a DTZ table holds one side to move. One table answers for its material either way round: KQvK holds KvKQ too. The format is Ronald de Man's ([syzygy-tables.info](https://syzygy-tables.info/metrics)); [Fathom](https://github.com/jdart1/Fathom) (MIT) is the reference prober.

| File | What a position's value is |
| --- | --- |
| `.rtbw` | its full 5-valued result for the side to move under the 50-move rule: `win`, `cursed win` (a theoretical win drawn by the 50-move rule), `draw`, `blessed loss` (a theoretical loss saved by the 50-move rule), `loss` |
| `.rtbz` | its distance to zeroing: the plies to the next capture or pawn move under best play, positive where the side to move wins, negative where it loses, beyond 100 where the 50-move rule turns the result. A probe's DTZ may be one ply more than the true distance where the table rounds |

## A verdict is a read

A table is a deterministic provider ([INVENTIONS](../Repositories/Laplace/docs/INVENTIONS.md) #101), so per-position verdicts are derived on demand rather than exploding every tablebase entry into rows (#102). The Engine's prober is `src/chess_tablebase.c`, in `laplace_engine_reader`, the library Laplace-MCP links. It carries over Fathom's law: the index encoding, pair decompression, `probe_wdl`, `probe_dtz` and the ranking of a root's moves. Every move, check and position in it is the Engine's one chess, `chess_rules.c`. Live probing and closing Fréchet curves operate on **any** endgame position, seen or unseen ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md): *"We havent seen it before" is no excuse for a substrate that replaces AI*).

| Entry | What it gives |
| --- | --- |
| `lp_tablebase_open(root, max_open)` | the tables under `root/NAME.rtbw` and `root/DIR/NAME.rtbw`; root `NULL` is `$LAPLACE_SYZYGY`, else `$LAPLACE_DATA/Games/Chess/syzygy`; `max_open = 0` maps tables on demand without an arbitrary 64-file cap |
| `lp_tablebase_wdl`, `lp_tablebase_dtz` | the full 5-valued WDL and DTZ verdict for the side to move; uncovered where more pieces sit on the board than installed tables hold or castling rights remain |
| `lp_tablebase_rank` | every legal move, best first: the mover's 5-valued WDL result, then a win's soonest zeroing and a loss's latest, then the position that zeroes again soonest |
| `lp_tablebase_line` | the best-play line (decisive or drawn), rank's first move each ply, to mate or theoretical draw/zeroing termination, through each zeroing move into smaller tables, preserving its full 5-valued WDL verdict |
| `lp_tablebase_probe_fen`, `lp_tablebase_line_fen` | the same from a FEN, each move and ply with its SAN, UCI, and canonical position ID `P_k` (intersecting game-altitude trajectories via GIN `laplace_path_ops`) |

A table is mapped (`os_map_read`) when a probe first needs it and is never read whole. On 64-bit hosts, virtual address space maps active tables on demand without an artificial 64-file cap (an optional caller budget can still bound open mappings when constrained, e.g. `laplace tablebase -n 2`).

`laplace tablebase [-T tables] [-n open] [--line | --pgn] FEN...` prints the read ([CLI](../Reference/CLI.md#laplace-tablebase)). Laplace-MCP answers its native read `/v1/chess_tablebase {fen}` and the web host's `GET /api/chess/tablebase?fen=` from the same probe:

```text
{position, tables, covered, wdl, dtz,
 moves: [{san, uci, position, wdl, dtz, value, zeroing, mate, trajectory_standing}],
 line: {id, result, wdl, plies: [{san, uci, position}]} | null,
 trajectories, database}
```

The database is read beside the probe in one GIN containment probe over the position `P_k` and the line's positions `[P0, P1, …, Pn]`: `trajectory_standing` reflects the game-altitude consensus standing of trajectories passing through that continuation via altitude inheritance, and `trajectories` counts game-altitude trajectories intersecting the position—never using synthetic per-ply `[P_k, P_{k+1}]` claims. Without a database the read answers from the tables alone.

## What is recorded: closing trajectories

The recipe (`lines.recipe`) says `grammar pgn`, `records played` and `input decode syzygy` ([Recipes](../Reference/Recipes.md)). The decoder (`src/chess_syzygy.c`) walks recorded chess trajectories and appends closing tablebase lines:

1. It reads the database the ingest loads into, through the Engine's reader, walking from chess source trunks down to their game-altitude line trajectories (`[P0, P1, …, Pn]`) without an arbitrary 3-level DAG depth cap.
2. It decodes positions that enter the installed tables' piece counts (3–5, 6, or 7 pieces, with no castling rights), verifying each position ID against `chess_rules.c`.
3. From each reached endgame position it probes the best-play closing line—**including drawn endgames** (`1/2-1/2` → `0.5`) and preserving **all 5 WDL values** (`win`, `cursed win`, `draw`, `blessed loss`, `loss`) rather than dropping drawn lines or collapsing cursed wins / blessed losses onto ordinary draws. A line wholly the tail of another reached position's line with the same verdict is not duplicated.
4. Each closing trajectory composes its canonical state sequence `line = [P0, P1, …, Pn]`, usable directly for closing Fréchet curve matching (`INVENTOR_RECORD`: *"opening frechet and syzygy closing frechets to map to games"*).

A decisive example line:

```text
[FEN "7k/1Q6/8/8/8/8/8/K7 b - -"]

1... Kg8 2. Kb2 Kh8 3. Kc3 Kg8 4. Kd4 Kh8 5. Ke5 Kg8 6. Kf6 Kh8 7. Qg7# 1-0
```

`chess.c` reads it as it reads every played game ([Chess](../Sequence/Chess.md)): the occurrence record `[line, meta]` (where `line` is the pure board-state trajectory `[P0, P1, …, P12]` and `meta` carries the outcome and 5-valued WDL verdict with no redundant FEN string), attesting `line = [P0, P1, …, P12]` **once at game altitude** (`1-0` → `1.0`, `1/2-1/2` → `0.5`, `0-1` → `0.0`) under the Syzygy trunk—with zero synthetic per-ply `[P_k, P_{k+1}]` claims. Canonical IDs from `tests/syzygy-tablebase.sh`:

| | ID |
| --- | --- |
| P0, `7k/1Q6/8/8/8/8/8/K7 b`, a loss in 12 | `ba7239ecffb26a06aca87a451b8fea07` |
| the game-altitude closing trajectory `[P0, P1, …, P12]` | `b8deb32ea992db34bb6e765a027153a7` |

P0 is the position after `1. Qxb7` in the Engine's `reaches.pgn`, a game that takes Black's last pawn, and that game's `1... Kg8` reaches `P1`: the game trajectory and the tablebase closing trajectory intersect directly on their shared canonical positions `P0` and `P1` through GIN `laplace_path_ops` on `physicality.path`.

## What the substrate shares

Content addressing shares whatever trajectories hold in common, and the source writes nothing but game-altitude closing trajectories:

- A tablebase closing trajectory shares every canonical position `P_k` with the games that reach it, so GIN set intersections (`laplace_path_ops`) on `physicality.path` converge games and tablebase lines without per-ply transition-claim explosions, while altitude inheritance joins each game-altitude outcome and 5-valued WDL verdict.
- Lines converge with one another. Best play from a position is a function of the position, so two lines that meet share every position from there on. A line wholly the tail of another reached position's line with the same verdict is not duplicated.
- Positions, boards, `[piece, square]` pairs, squares, and moves are one entity wherever they stand.

Eight lines from the positions the Engine's checks probe hold 161 plies. Read into an empty node table they make 866 compositions, about five a ply, with 240 reused within them. Recorded closing lines grow with reached game trajectories while live tablebase probes cover all 3,891,168 legal 3-piece positions, ~$1.1 \times 10^9$ 4-piece positions, ~$2 \times 10^{11}$ 5-piece positions, and any installed 6- or 7-piece sets on demand without materializing every position as a database row.
