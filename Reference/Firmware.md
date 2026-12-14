# Firmware

A firmware is a text file with one decision per line. The engine reads it for one operation at a time. The default is `firmware/program.firmware` beside the recipes directory.

Set `LAPLACE_FIRMWARE` to a file or to a directory containing `program.firmware`. An explicit `--firmware` takes precedence. If a bare name such as `deductive` does not resolve in the working directory, the engine looks for `deductive.firmware` beside the configured program. The directory works with or without a trailing separator. Use `laplace firmware --firmware deductive` to inspect the selected firmware ID and its relation bindings.

The firmware is never a record. The same records pulled under another firmware give another selection, and no standing changes.

## Grammar

`#` begins a comment; blank lines are ignored; a line that is not a decision, or a `for` naming an operation that does not exist, exits with status 2 and the line number.

| Line | Field | Meaning |
| --- | --- | --- |
| `k N` | `k` | how far below its rating a standing must still hold, in deviations |
| `lambda N` | `lambda` | the tax on another hop |
| `fan N` | `fan` | per-entity retrieval budget for rated claims (continuous `laplace_salience` and selective two-key `up` probes replace binary hub cliffs) |
| `hops N` | `hops` | how many hops a chain or scan may run |
| `top always` / `top within N` | `top_within` | whether the top of a set is taken every time, or how near a tie has to be before another strand can be taken in its place |
| `internal bank NAME...` | `internal_bank` | Under `for pull`, keep these predicate banks available for navigation. A relation in a named bank, including a recognized subtype, cannot by itself supply a direct answer claim. An independently supported endpoint remains eligible. The default program names `deprel` and `vnrole`. |
| `only predicate NAME...` | `only_predicate` | dynamic list; ablation filter reading only strands of these relations |
| `refuse predicate NAME...` | `refuse_predicate` | dynamic list; optional profile-level strand filter (structural role/kind filtering belongs on `banks.tsv` masks and vertex roles rather than hardcoded English/code predicate blacklists) |
| `refuse witness NAME...` | `refuse_witness` | dynamic list; strands witnessed by these source names excluded for this profile |
| `lateral NAME...` | `lateral` | dynamic list; lateral associative relations traversed during coupling and scan |
| `negate WORD...` | `negate` | dynamic list; words that flip polarity within a local scope |
| `negate_relation REL...` | `negate_relation` | dynamic list; relations whose edge reverses polarity (supports `@RECIPE/FIELD`) |
| `scope_stop TOKEN...` | `scope_stop` | dynamic list; punctuation tokens closing a local negation scope |
| `order witness` / `order standing` | `order_witness` | on a claim with a part left open, the witness's own order before the standing, or not |
| `prevalence RELATION \| pair` | `prevalence` | prevalence relation or pair reading |
| `shape frechet` / `outliers N` / `dtw` / `edr N` | `shape`, `shape_n` | which 4D trajectory shape measure to favour, and how many interior outliers to skip or the EDR tolerance |
| `rounds N` | `rounds` | coupling rounds a forward pass spends (`layers`, each carrying forward the hardest-responding entities of the round before) |
| `breadth N` | `breadth` | how many of a round's hardest-responding entities the next round couples from |
| `nearest N` | `nearest` | how many entities nearest a curve's centroid the 4D GiST nominates for shape comparison |
| `walks N` | `walks` | BLAKE3-seeded random walkers launched from each position (`0`: none) |
| `walkfan N` | `walk_fan` | per-step expansion budget for random walkers (salience-guided rather than a binary hub cutoff) |
| `steps N` | `steps` | steps each walker takes |
| `restart P` | `restart` | restart probability (`0` to `1`) at each walker step |
| `sure N` | `sure` | standard-error margin separating two walk counts before one beats the other |
| `lift N` | `lift` | minimum observed-over-base-rate co-occurrence ratio (`≥ 1`) for `CH_BESIDE` grounding |
| `elect KEY...` | `elect` | proposal comparison order across `grounds`, `shared`, `confidence`, `continuity`, `agree`, `cooccur`, `walks`, `shape`, `heads`, `lexical` |
| `tie first` / `tie draw` / `tie ask` | `tie` | tie-break rule when proposals are indistinguishable across all `elect` keys: lowest ID, seeded draw, or ask |
| `seed observation` / `seed session` | `seed_session` | derive the deterministic BLAKE3 seed from `(observation, firmware)` alone, or include `(session, turn)` |
| `ooda N` | `ooda` | closed-loop Gödel/OODA verification and structural repair rounds (`0` = single pass) |
| `salience N` | `salience` | continuous anchor salience weighting threshold (`laplace_salience`) |
| `multitier on \| off` | `multitier` | enable native arbitrary-tier entity token promotion and emission |
| `combine on \| off` | `combine` | enable multi-clause compositional assembly across obligations |
| `for OPERATION` | | begins an operation-specific block: `hop`, `search`, `translate`, `follows`, `pull` |
| `emit N` | `emit` | optional caller/profile emission budget (`0` = unbounded, stopping on obligation completion or compute envelope rather than a hardcoded 32-constituent cap) |
| `enough N` | `enough` | residual obligation stopping criterion (`0` by default: resolve all obligations rather than abandoning half the prompt) |
| `up RELATION...` | `up` | under `for pull`, selective two-key relations (`@wn-lmf/Sense`) stepping directly from high-frequency lexemes to senses and highway landmarks (`up` is rejected under `for translate` in favor of `lexicalization`) |
| `language HELD-BY SAYS` | `language` | under `for pull`, language selector |
| `lexicalization RECIPE THING LANGUAGE CONCEPT` | `lexical` | under `for translate` and `for pull`, resolves lexicalization relations (`[lemma, language, ILI]`) directly from `RECIPE`'s declarations (`wn-lmf Sense language synset`) |
| `gloss RECIPE NAME` | `gloss` | under `for translate` and `for pull`, shows the relation `RECIPE` declares for `NAME` (`wn-lmf Definition`) |
| `equivalent RECIPE NAME...` | `equiv` | under `for translate`, joins ISO 639 code sets declared by `RECIPE` (`iso-639-3 Part1 Part2b Part2t`) |
| `usages RECIPE NAME` | `usages` | under `for translate` and `for pull`, orders senses by concordance game counts declared by `RECIPE` (`wordnet-cntlist tag_cnt`) ahead of witness order and standing |
| `take segment` / `take attestations N` / `take constituents N` | `take` | under `for pull`, the segments a pull takes in order |
| `take chain N RELATION... [\| RELATION...]` | `take`, `chain` | under `for pull` (and `turn`), follows relation chains across `\|`-separated alternatives (`@RECIPE/FIELD` resolved against `$LAPLACE_RECIPES` before any DB call) |
| `weigh N KIND...` | `weigh` | optional profile weights: strands of these kinds pull `N` as hard (`0` to `1`; `1` unless said) |
| `role by KIND` / `role N VALUE...` | `role_by`, `role` | optional profile-level category weights (the forward pass is tagset-agnostic and relies primarily on continuous `laplace_salience`, never mandating UD-specific `UPOS` tables) |

Reading: `firmware_for(path, op)` starts from the defaults, then applies top-level lines and lines under `for op`, skipping other operations' blocks. `firmware_ids` decomposes the `.firmware` file itself via `lp_text_decompose` so every firmware carries its canonical content-addressed `image_id` (`laplace firmware` inspects its resolved `@RECIPE/FIELD` bindings and `firmware_id` as JSON). All directive lists grow dynamically rather than truncating at fixed `[32]` array caps.

## Defaults

Compiled into `firmware_for` before reading the file: `k` `2.0`, `lambda` `0.05`, `fan` `4096` (`512` for `search`), `hops` `8`, `emit` `0` (obligation/envelope-bounded), `enough` `0.0`, `top always`, `order witness`, `shape frechet`, `rounds` `3`, `breadth` `64`, `nearest` `512`, `walks` `64`, `walkfan` `512`, `steps` `4`, `restart` `0.25`, `sure` `2.0`, `lift` `2.0`, `ooda` `1`, `salience` `0.05`, `multitier on`, `combine on`, `tie first`, `seed observation`, and `elect grounds continuity agree heads cooccur walks shape confidence shared`.

The optional `lexical` key prefers a named realization of a jointly grounded sense when earlier comparison keys tie. It requires an exact prompt span, an attested source sense and a distinct attested target sense sharing a concept. A definition can still win under a different election order. This key has no effect on evidence access or admission.

The firmware command and the turn's resolve receipt expose the effective election order. A lexical step carries the incoming `lexical_source_claim`, `lexical_source_sense`, `lexical_concept` and either `lexical_target_sense` or `lexical_definition`. The terminal `claim_id` can differ from `navigation_claim`. Reconstruct both links before crediting the step. Standalone trajectory votes can rank a candidate but cannot prove a relation between separate anchors. An ordered continuation must cover the interval from the first open anchor through the active tail.

Deploy the parser and profile together. Older parsers reject the new key. Profiles that omit it retain their existing key order.

## The program's own firmware

`firmware/program.firmware` declares the default forward-pass profile:

```text
k 2
lambda 0.05
hops 8
top always
order witness

for hop
  fan 4096
for search
  fan 512
for translate
  fan 4096
  lexicalization wn-lmf Sense language synset
  gloss wn-lmf Definition
  equivalent iso-639-3 Part1 Part2b Part2t
  usages wordnet-cntlist tag_cnt
for pull
  fan 4096
  lexicalization wn-lmf Sense language synset
  gloss wn-lmf Definition
  up @wn-lmf/Sense
  usages wordnet-cntlist tag_cnt
  rounds 3
  breadth 64
  nearest 512
  walks 64
  walkfan 512
  steps 4
  restart 0.25
  sure 2
  lift 2
  elect grounds shared continuity lexical agree cooccur confidence walks shape heads
  tie first
  seed observation
  ooda 1
  salience 0.05
  multitier on
  combine on
  negate not no never without neither nor opposite
  negate_relation antonym excludes contradicts
  scope_stop . ; : ? ! ,
  take segment
  take attestations 3
  take constituents 1
```

This implements [Personality firmware: One set of decisions](../Semantics/Firmware.md#one-set-of-decisions) with continuous `laplace_salience` anchor weighting, recipe-bound `@RECIPE/FIELD` relation chains (`lexicalization`, `gloss`, `equivalent`, `usages`, `up`), multi-round coupling (`rounds`, `breadth`, `nearest`), BLAKE3-seeded random walks (`walks`, `walkfan`, `steps`, `restart`, `sure`, `lift`), negation scoping, stateful multi-tier emission (`multitier`, `combine`), closed-loop Gödel/OODA verification (`ooda`), and the typed `elect` order. Structural filtering uses 64-bit `manifest/banks.tsv` masks and vertex roles rather than hardcoded English/code predicate blacklists or UD-specific POS mandates.

## Where each decision acts

| Decision | Acts in |
| --- | --- |
| `k`, `lambda` | `lp_confidence(r, k)` and `lp_cost(r, k, lambda)` across `hop`, `degrees`, `pull`, and `turn` |
| `fan`, `hops`, `salience` | continuous anchor salience weighting (`laplace_salience`), rated-claim retrieval (`laplace_claims*`), and frontier depth bound |
| `up`, `lexicalization`, `usages`, `equivalent`, `gloss` | selective two-key probes in `src/forward/program.c` and concept/sense resolution in `src/forward/pull.c` (`laplace translate`) |
| `rounds`, `breadth`, `nearest` | multi-round `COUPLE` expansion and 4D GiST curve-centroid nomination in `src/forward/program.c` |
| `walks`, `walkfan`, `steps`, `restart`, `sure`, `lift` | deterministic BLAKE3 random walks (`CH_WALK`) and co-occurrence lift (`CH_BESIDE`) in `src/forward/program.c` |
| `elect`, `tie`, `seed`, `top within N` | `STEER` / `SELECT` proposal ranking and deterministic tie-breaking (`src/forward/program.c`, `src/forward/forward.c`) |
| `only`, `refuse`, `lateral`, `negate`, `negate_relation`, `scope_stop` | strand filtering, lateral traversal, and polarity tracking in `COUPLE`, `SCAN`, and `STEER` |
| `order witness`, `shape`, `take`, `emit`, `enough`, `multitier`, `combine`, `ooda` | stateful stepwise emission, witness-position ordering, 4D curve distance (`lp_frechet4*`/`lp_dtw4`/`lp_edr4`), obligation resolution, and Gödel/OODA repair (`src/forward/ooda.c`) |

## Detached firmware profiles and Gödel/OODA

Firmware in Laplace stays plain, detached, content-addressed `.firmware` text files under `Laplace-Engine/firmware/` (`program.firmware`, `abductive.firmware`, `adversarial.firmware`, `chess.firmware`, `coding.firmware`, `constructive.firmware`, `critical.firmware`, `deductive.firmware`, `executive.firmware`, `inductive.firmware`) — never a compiled binary-blob registry and never an immutable censorship layer above personality. Knowing never changes doing, and doing never alters truth or authority. Under Gödel/OODA (`ooda N`, [18. Firmware](../Sequence/Firmware.md)), `BELIEF ≠ RISK ≠ ACTION` separates factual standings from execution risk and authorization, and typed incompleteness acts as a **discovery signal** driving structural hypothesis construction, real external consequence testing (compilers, tests, game outcomes), and repair rather than passive refusal.
