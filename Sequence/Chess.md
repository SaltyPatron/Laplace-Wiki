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
- **From:** [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md), [Compositions](../Storage/Compositions.md).

### 27.2 Record games as pure state trajectories with altitude-scoped occurrences

- **In:** PGN sources, books, openings, tablebases.
- **Do:** chess is a state-to-state transition trajectory regardless of game mode or variant (`chess.firmware` rules define which `P_k → P_{k+1}` transitions are legal and when a state is terminal, and the variant is explicitly scoped at game altitude so rulesets such as Antichess never mix with Standard chess consensus). A game or line is the ordered board-state trajectory **`line = [P0, P1, P2, …, Pn]`** (`n + 1` canonical positions; `P0` alone when `n == 0`), never interleaved with redundant move objects (`[P0, M0, P1, …]`) and never polluted by occurrence tags. Played games attest their pure canonical board-state trajectory `line = [P0, P1, …, Pn]` **once at game altitude** with the game outcome (`1-0` → `1.0`, `1/2-1/2` → `0.5`, `0-1` → `0.0`), eliminating synthetic per-move `[P_k, P_{k+1}]` win/loss explosions and 81-vertex `held` wrappers per game. Just as a shared word (`"legal"`) is one entity intersected across ten thousand documents without overwriting, `P0` (the standard starting position) is one canonical entity referenced across ~99% of games, and every canonical position `P_k` is one entity intersected by opening prefixes, OTB and online game trajectories (converging across transpositions), calculated evaluations, commentary, and Syzygy endgame suffixes through GIN set intersections on `physicality.path` (`laplace_path_ops`) and altitude inheritance, tracing smooth 4D board-state curves for `frechet4d`/`dtw4d`/`edr4d`. Annotated played games remain `K_PLAYED` and retain both their played game-altitude outcome on `line` and their clocks, NAGs (`[P_k, P_{k+1}, NAG]`), comments, and variations (never downgraded to `K_STUDY`). Occurrence facts obey strict **altitude inheritance** (recorded once where they hold or change, never stamped onto child plies or stored as `["White", name]` / `["WhiteElo", "2850"]` / `["CurrentPosition", "<FEN>"]` key-value string bags): positional game seats `[seat_0, seat_1]` (`0` = White, `1` = Black, binding player identity and optional compositional decimal game Elo directly on the seat), structured numeric date `[Y, M, D]` and time control, event/venue/ECO/variant at the game altitude, and optional ply-level deltas (compositional integer decisecond clocks `[c_0, …, c_{n-1}]` rather than `"[%clk …]"` strings, plus commentary/variations) at the ply altitude. Custom starting positions live directly at `line[0] = P0` without storing raw FEN strings; SAN, UCI, FEN, and PGN headers are synthesized by replay at the read edge. Zobrist keys are transient search accelerators, never identity.
- **Out:** canonical positions `P_k`, game-altitude attested `[P0, P1, …, Pn]` trajectories, altitude-scoped game occurrences, and the `chess.bin` ROM.
- **From:** [Physicality: Trajectories](../Storage/Physicality.md#trajectories); [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md); [30. Conflicts](Conflicts.md) K2.

### 27.3 Separate the three lanes and intersect FIDE player highway nodes

- **In:** every chess fact.
- **Do:** the recorder lane records positional seats (`[seat_0, seat_1]`), game outcome, the `[P0, P1, …, Pn]` state trajectory, structured date/time-control/event/variant metadata, numeric ply clocks, commentary, and source provenance. The analyzer lane—Syzygy endgame tablebase WDL/DTZ trajectories, replay-derived tactical motifs, and any optional external engine evaluations—is versioned calculated testimony. The runtime and self-play lane records played trajectories and outcomes under its own witness and trust class (`Laplace`, `AppDerived`). Player-name lexicalizations, FIDE attributes, game-time Elo observations, and game-altitude `[P0, P1, …, Pn]` trajectory standings stay strictly separated. A FIDE-registered player is a shared highway node **`["FIDE", FideId]`** (`["FIDE", 1503014]`, intersecting official FIDE snapshots, PGN `WhiteFideId`/`BlackFideId` headers, and Wikidata `P1440` just as an `ILI` intersects lexicons): federation, birth year, title, snapshot ratings, and script/format name lexicalizations (`Magnus Carlsen`, `Магнус Карлсен`, `マグヌス・カールセン`, `Carlsen, Magnus`) attach once at the player altitude, while unlinked online or historical handles stand as literal text entities in their seat without fabricating synthetic merges or folding case/punctuation. A calculated move-quality judgment never overwrites or masquerades as the recorded game result.
- **Out:** each fact recorded once at its exact altitude and epistemic lane.
- **From:** [12. Attestations](Attestations.md) operation 12.10; [30. Conflicts](Conflicts.md) R4, S1, K2.

### 27.4 Index opening curves, Syzygy endgame trajectories, and optional external comparators

- **In:** opening repertoires, Syzygy endgame tablebases, and (when explicitly requested for comparison or analysis) a pinned Stockfish build.
- **Do:** opening sequences and Syzygy endgame trajectories enter the exact same `[P0..Pn]` trajectory substrate (`StandardsDerived` for exact tablebase truth, `AcademicCurated` for curated opening theory) so opening prefixes, middlegame transpositions, and endgame tablebase suffixes intersect on shared board states `P_k` and align via realized 4D curve metrics (`frechet4d`, `dtw4d`, `edr4d` — *"opening Fréchet and Syzygy closing Fréchets to map to games"*). When an external engine such as Stockfish is invoked as a versioned comparator or optional analysis witness, its output is keyed strictly by canonical position, binary digest, options, and analysis recipe as calculated testimony (`DerivedCalculation`); ten thousand games reaching one position still produce one calculation per generation, and Stockfish is never a privileged epistemic class, never a hidden move authority, and never a substitute for substrate trajectory search.
- **Out:** indexed opening trajectories, Syzygy closing trajectories, 4D curve mappings, and optional versioned comparator receipts.
- **From:** [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md), [19. Pull](Pull.md) operation 19.6.

### 27.5 Bridge across modalities

- **In:** the lexical and semantic web.
- **Do:** `fork` connects lexical and sense sources, grandmaster prose and book evidence, exact board motif trajectories, and PGN, player, and game outcomes; a gambit combines meaning, book explanation, material sacrifice trajectories, and observed games. Annotations are shared entities; commentary concepts connect dictionary meaning, board transitions, sequence context, and game-altitude testimony. These are typed routes through one substrate, and no channel erases the others.
- **Out:** chess in the web of [15. Web](Web.md).
- **From:** [15. Web](Web.md), [Physicality: Trajectories](../Storage/Physicality.md#trajectories).

### 27.6 Play a move as a forward pass under `chess.firmware`

- **In:** a board, a game trajectory, a request.
- **Do:** [20. Forward](Forward.md) under `chess.firmware`: `RESOLVE` the exact board state `P_k`, variant, game trajectory `[P0..P_k]`, clocks, world boundary, and obligations; `COUPLE` the chess and cross-modal planes scoped by `chess.firmware` ([18. Firmware](Firmware.md) operation 18.7) through GIN intersections on `[P0..Pn]` trajectories, game-altitude standings, opening curves, and Syzygy endgame lines; `ORIENT` the task (play, explain, analyze, compare, find a line, prove a tactic); `ROUTE` operators and bounds within the clock/move envelope; execute **`chess.firmware` trajectory search** inside `SCAN`, `COMPOSE`, `PROPOSE`, and `STEER` ([30. Conflicts](Conflicts.md) C5) over mapped `chess.bin` legal transitions, exact rules/terminal states, game-altitude GIN trajectory standings, opening and Syzygy closing Fréchet curves (`frechet4d`/`dtw4d`/`edr4d`), and conditioned game observations with zero per-node database round trips — never substituting a classical handcrafted piece-square-table / king-safety engine or hidden Stockfish `bestmove` bypass for substrate trajectory cognition; `SELECT`; `REALIZE` the move or line into SAN, UCI, JSON, or SSE UI state; and `WITNESS` the played move and game outcome.
- **Out:** the move, with a receipt separating legal rules, game-altitude trajectory standings, opening/Syzygy Fréchet curve matches, conditioned game observations, lexical bridges, work counters, and the witnessed consequence.
- **From:** [20. Forward](Forward.md), [18. Firmware](Firmware.md), [30. Conflicts](Conflicts.md) C5.

### 27.7 Fix the ruler with fastchess

- **In:** an experiment.
- **Do:** a frozen match generation binds the Stockfish opponent generation, the conductor's version and orchestration, hardware, affinity, the paired colour-swapped opening suite, clock, depth, nodes, and adjudication law, the Laplace evidence epoch, and the Laplace `chess.firmware` recipe. The conductor, fastchess, owns process lifecycle, pairings, timing, CPU affinity, adjudication, pentanomial statistics and SPRT, and PGN and result artifacts; cutechess conducts watched GUI sessions and cross-checks the conductor ([30. Conflicts](Conflicts.md) K1). Adjudication when a Laplace build plays is by rules, tablebase, and move limit only, never by an engine's reported score. Profiles stay distinct: pinned limited-strength calibration opponent, frozen fixed-reference opponent across a ladder, and full-strength opponent with every setting pinned.
- **Out:** a replayable experiment.
- **From:** [30. Conflicts](Conflicts.md) K1, [Research: Chess](../Research/Chess.md).

### 27.8 Measure the substrate ablation ladder

- **In:** the ruler of 27.7.
- **Do:** evaluate each substrate capability cumulatively and by ablation under matched resources via `fastchess`: exact rules + `chess.bin` legal transitions; plus variant-scoped game-altitude `[P0..Pn]` GIN trajectory standings; plus opening prefix trajectories and opening 4D Fréchet curve matching; plus Syzygy endgame tablebases and closing 4D Fréchet curve matching; plus multi-ply `chess.firmware` trajectory lookahead over mapped `chess.bin` and GIN/Fréchet priors; plus player, rating, and time-control conditioning; plus lexical, annotation, and cross-modal book evidence. Compare each configuration under identical challenges and report W-D-L, Elo with uncertainty / SPRT, CPU, memory, wall time, crashes/time losses, exact firmware/epoch identities, and raw PGN artifacts. Never substitute handcrafted classical engine heuristics (PST/king-safety/Stockfish-distillation) to inflate scores on the substrate ladder.
- **Out:** falsifiable measurements showing how each substrate trajectory and Fréchet plane contributes to playing strength.
- **From:** [Research: Chess](../Research/Chess.md), [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md).

### 27.9 Admit the results after the experiment closes

- **In:** the match artifacts.
- **Do:** new PGNs and outcomes are admitted into a later evidence epoch after the frozen comparison closes, through the runtime and self-play lane, and affect later decisions through ordinary testimony and fold. A benchmark never trains its own reference world mid-match unless that adaptive experiment is the explicit subject. Observed games do not self-certify as truth because Laplace produced them.
- **Out:** the next epoch.
- **From:** [23. Learning](Learning.md), [30. Conflicts](Conflicts.md) K1.

## What this stage leaves behind

A domain where every law of the invention can be tested against exact rules and an external reference, with receipts that say which plane earned its place.

## Without this stage

The architecture has no domain where its claims can be falsified precisely.
