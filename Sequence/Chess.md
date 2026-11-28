# 27. Chess

Chess is the proving domain: pieces, squares, moves, positions, lines, and games are content-addressed compositions above tier 0, a game is a trajectory, a move is a witnessed transition, analysis is versioned calculated testimony, play is the forward program, Stockfish is a pinned calculation provider and comparator, and fastchess is the neutral conductor of a falsifiable ladder, with cutechess for watched games.

Chess makes the common architecture falsifiable under exact rules and an unusually strong external reference. It gets no private identity, no private coordinate system, no private intelligence stack. The chess player ratings are not Glicko-2 standings of Laplace, and conflating the two is the defect that once put players above Carlsen.

## Before this stage

The chain through [23. Learning](Learning.md). [7. Perfcaches](Perfcaches.md): the position and transition ROMs. [9. Sources](Sources.md): TWIC, Lichess openings, tablebases, PGN corpora as source generations.

## Operations

### 27.1 Compose the board vocabulary

- **In:** the rules.
- **Do:** Unicode remains tier 0. Pieces, squares, and their combinations are content-addressed entities at their compositional altitude, a finite piece-and-square vocabulary emitted as a dense ROM. A board state is a physicality trajectory over that vocabulary, never a FEN string masked as an entity; position identity includes the complete canonical state the modality requires, side to move, castling rights as one 8-bit mask whose centre bit is the king's file and whose sides are where it castles, en passant. History-dependent game state stays trajectory context, never salt.
- **Out:** the position recipe and the position ROM.
- **From:** `docs/specs/11_Chess_Provenance_Consensus_Spec.txt` §Identity ladder; `docs/guides/chess-forward-pass-proof.md` §Canonical chess content; `docs/INVENTOR_RECORD.md` §Chess.

### 27.2 Record games as pure state trajectories with altitude-scoped occurrences

- **In:** PGN sources, books, openings, tablebases.
- **Do:** chess is a state-to-state transition trajectory regardless of game mode or variant (`chess.firmware` rules only define which `P_k → P_{k+1}` transitions are legal and when a state is terminal). A game or line is the ordered board-state trajectory **`line = [P0, P1, P2, …, Pn]`** (`n + 1` canonical positions; `P0` alone when `n == 0`), never interleaved with redundant move objects (`[P0, M0, P1, …]`) and never polluted by occurrence tags. Played games attest their pure canonical board-state trajectory `line = [P0, P1, …, Pn]` **once at game altitude** with the game outcome (`1-0` → `1.0`, `1/2-1/2` → `0.5`, `0-1` → `0.0`), eliminating synthetic per-move `[P_k, P_{k+1}]` win/loss explosions and 81-vertex `held` wrappers per game. Just as a shared word (`"legal"`) is one entity intersected across ten thousand documents without overwriting, `P0` (the standard starting position) is one canonical entity referenced across ~99% of games, and every canonical position `P_k` is one entity intersected by opening prefixes, OTB and online game trajectories (converging across transpositions), calculated evaluations, commentary, and Syzygy endgame suffixes through GIN set intersections on `physicality.path` (`laplace_path_ops`) and altitude inheritance, tracing smooth 4D board-state curves for `frechet4d`/`dtw4d`/`edr4d`. Annotated played games remain `K_PLAYED` and retain both their played game-altitude outcome on `line` and their clocks, NAGs (`[P_k, P_{k+1}, NAG]`), comments, and variations (never downgraded to `K_STUDY`). Occurrence facts obey strict **altitude inheritance** (recorded once where they hold or change, never stamped onto child plies or stored as `["White", name]` / `["WhiteElo", "2850"]` / `["CurrentPosition", "<FEN>"]` key-value string bags): positional game seats `[seat_0, seat_1]` (`0` = White, `1` = Black, binding player identity and optional compositional decimal game Elo directly on the seat), structured numeric date `[Y, M, D]` and time control, event/venue/ECO/variant at the game altitude, and optional ply-level deltas (compositional integer decisecond clocks `[c_0, …, c_{n-1}]` rather than `"[%clk …]"` strings, plus commentary/variations) at the ply altitude. Custom starting positions live directly at `line[0] = P0` without storing raw FEN strings; SAN, UCI, FEN, and PGN headers are synthesized by replay at the read edge. Zobrist keys are transient search accelerators, never identity.
- **Out:** canonical positions `P_k`, game-altitude attested `[P0, P1, …, Pn]` trajectories, altitude-scoped game occurrences, and the `chess.bin` ROM.
- **From:** `docs/guides/chess.md` §Identity and §Evidence lanes; `docs/INVENTOR_RECORD.md` §Chess and L271; `docs/INVENTIONS.md` #48, #98; [30. Conflicts](Conflicts.md) K2.

### 27.3 Separate the three lanes and intersect FIDE player highway nodes

- **In:** every chess fact.
- **Do:** the recorder lane records positional seats (`[seat_0, seat_1]`), game outcome, the `[P0, P1, …, Pn]` state trajectory, structured date/time-control/event metadata, numeric ply clocks, commentary, and source provenance. The analyzer lane—replay-derived motifs, Stockfish evaluations, move quality, tablebase WDL/DTZ—is a versioned calculated source. The runtime and self-play lane records played trajectories and outcomes under its own witness and trust class (`Laplace`, `AppDerived`). Player-name lexicalizations, FIDE attributes, game-time Elo observations, and game-altitude `[P0, P1, …, Pn]` trajectory standings stay strictly separated. A FIDE-registered player is a shared highway node **`["FIDE", FideId]`** (`["FIDE", 1503014]`, intersecting official FIDE snapshots, PGN `WhiteFideId`/`BlackFideId` headers, and Wikidata `P1440` just as an `ILI` intersects lexicons): federation, birth year, title, snapshot ratings, and script/format name lexicalizations (`Magnus Carlsen`, `Магнус Карлсен`, `マグヌス・カールセン`, `Carlsen, Magnus`) attach once at the player altitude, while unlinked online or historical handles stand as literal text entities in their seat without fabricating synthetic merges or folding case/punctuation. A calculated move-quality judgment never overwrites or masquerades as the recorded game result.
- **Out:** each fact recorded once at its exact altitude and epistemic lane.
- **From:** `docs/specs/11_Chess_Provenance_Consensus_Spec.txt` §Recorded testimony and §Calculated testimony; [30. Conflicts](Conflicts.md) R4, S1, K2.

### 27.4 Register Stockfish as a versioned calculation provider

- **In:** a Stockfish build.
- **Do:** a reproducible analysis is keyed by the canonical position id, the candidate move id when move-scoped, the Stockfish generation, binary digest, network identity, and calculation-affecting options, and the analysis recipe, fixed depth or nodes, MultiPV policy, tablebase boundary, adapter version. Results, centipawns, mate, WDL, candidate deltas, principal variations, depth, nodes, are calculated content. Ten thousand games that reach one position produce ten thousand observed contexts and one Stockfish opinion under one generation; a deterministic discrepancy on rerun is a provider health failure, never a reason to remint the position or count two results as corroboration. Stockfish is not a privileged epistemic class and not a hidden final move authority.
- **Out:** calculated planes: material, imbalance, phase, piece-square, pawn structure, king safety, mobility, motifs, tablebase WDL and DTZ, and Stockfish's own.
- **From:** `docs/guides/chess-forward-pass-proof.md` §Stockfish is a versioned calculation provider and §Dedup calculation, preserve occurrences.

### 27.5 Bridge across modalities

- **In:** the lexical and semantic web.
- **Do:** `fork` connects lexical and sense sources, grandmaster prose and book evidence, exact board motif calculation, Stockfish calculation, and PGN, player, and game outcomes; a gambit combines meaning, book explanation, exact material sacrifice, optional analysis, and observed trajectories. Annotations are shared entities; commentary concepts connect dictionary meaning, move instances, sequence context, and evaluation testimony. These are typed routes through one substrate, and no channel erases the others.
- **Out:** chess in the web of [15. Web](Web.md).
- **From:** `docs/guides/chess-forward-pass-proof.md` §Cross-modal evidence; `docs/INVENTIONS.md` #52.

### 27.6 Play a move as a forward pass

- **In:** a board, a game, a request.
- **Do:** [20. Forward](Forward.md) under `chess.firmware`: `RESOLVE` the exact board, game trajectory, clocks, world boundary, and obligations; `COUPLE` the chess and cross-modal planes scoped by `chess.firmware` ([18. Firmware](Firmware.md) operation 18.7) in bounded batched probes; `ORIENT` the task (play, explain, analyze, compare, find a line, prove a tactic); `ROUTE` operators and bounds within the clock/move envelope, with Stockfish as an optional comparator/provider whose `bestmove` never secretly bypasses `SELECT` unless explicitly requested; run a **coarse native C lookahead search operator** inside `SCAN`, `COMPOSE`, `PROPOSE`, and `STEER` ([30. Conflicts](Conflicts.md) C5) over mapped `chess.bin` transitions, conditioned OTB and opening trajectories, Syzygy endgame tablebases, exact material/tactical evaluation, and consensus standings with zero per-node database round trips, where standing guides branch priority and evaluation without ever making an illegal move legal or overriding exact terminal/tablebase truth; `SELECT`; `REALIZE` the move or line into SAN, UCI, JSON, or SSE UI state; and `WITNESS` the played move and game outcome.
- **Out:** the move, with a receipt separating legal and material state, lookahead search bounds, structure calculations, Stockfish when selected, conditioned PGN and player observations, opening/tablebase hits, lexical bridges, standing and dependence, work counters, and the witnessed consequence.
- **From:** `docs/specs/11_Chess_Provenance_Consensus_Spec.txt` §Forward pass; `docs/guides/chess-forward-pass-proof.md` §Chess uses the canonical forward program and §Move / analysis receipt; [30. Conflicts](Conflicts.md) C5.

### 27.7 Fix the ruler with fastchess

- **In:** an experiment.
- **Do:** a frozen match generation binds the Stockfish opponent generation, the Stockfish analysis provider and its inclusion or holdout law, the conductor's version and orchestration, hardware, affinity, and serviceable-or-isolated resource profile, the paired colour-swapped opening suite, clock, depth, nodes, and adjudication law, the Laplace evidence epoch, and the Laplace firmware and operation recipe. The conductor, fastchess, owns process lifecycle, pairings, timing, CPU affinity, adjudication, pentanomial statistics and SPRT, and PGN and result artifacts; cutechess conducts watched GUI sessions and cross-checks the conductor ([30. Conflicts](Conflicts.md) K1). Adjudication when a Laplace build plays is by rules, tablebase, and move limit only, never by an engine's reported score. Profiles stay distinct: deterministic single-thread analysis census; a pinned limited-strength calibration opponent, comparator evidence not a human Elo claim; one frozen fixed-reference opponent across a ladder; a host-max full-strength opponent with every setting pinned. State whether evaluated positions were covered by an admitted Stockfish generation or held out.
- **Out:** a replayable experiment.
- **From:** `docs/guides/chess-forward-pass-proof.md` §Stockfish experiment profiles and §Cute Chess experiment law. The conductor: the inventor's decision of 2026-10-06, [30. Conflicts](Conflicts.md) K1.

### 27.8 Climb the ladder

- **In:** the ruler of 27.7.
- **Do:** add planes cumulatively and ablate: A0 legal and tactical proposal plus exact material; A1 plus piece-square and phase; A2 plus deterministic structure planes; A3 plus motifs, geometry, and tablebases; A4 plus optional Stockfish analysis; A5 plus derived structural residuals; A6 plus global PGN trajectory and outcome evidence; A7 plus player, opponent, rating, and time conditioning; A8 plus openings, books, and catalog providers; A9 plus lexical, sense, and cross-modal evidence; A10 the complete selected chess forward pass. For each rung compare `Ai` against `Ai−1` under matched resources, against the frozen reference, full against full-minus-one plane, and source ablations under identical challenges. Report W-D-L, Elo with uncertainty or SPRT, CPU, nodes, memory, wall, crashes and time losses, exact provider identities, and raw artifacts. Never promote a mid-run score to evidence.
- **Out:** measured evidence either way: a program that beats a pinned full-strength generation under a defensible protocol, or receipts that say which sources fail to add strength or cost too much.
- **From:** `docs/guides/chess-forward-pass-proof.md` §Cumulative/ablation proof ladder and §Scientific outcome.

### 27.9 Admit the results after the experiment closes

- **In:** the match artifacts.
- **Do:** new PGNs and outcomes are admitted into a later evidence epoch after the frozen comparison closes, through the runtime and self-play lane, and affect later decisions through ordinary testimony and fold. A benchmark never trains its own reference world mid-match unless that adaptive experiment is the explicit subject. Observed games do not self-certify as truth because Laplace produced them.
- **Out:** the next epoch.
- **From:** `docs/guides/chess-forward-pass-proof.md` §Cute Chess experiment law and §Acceptance.

## What this stage leaves behind

A domain where every law of the invention can be tested against exact rules and an external reference, with receipts that say which plane earned its place.

## Without this stage

The architecture has no domain where its claims can be falsified precisely.
