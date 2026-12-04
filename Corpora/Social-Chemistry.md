# Social Chemistry

Social-Chem-101 attests rules of thumb over everyday situations together with scored valence (`-2..+2`), cultural-pressure (`-2..+2`), agreement (`0..4`), legality, moral-foundation, worker count, and resolved character-targeting breakdowns.

The source is the Social-Chem-101 Dataset (Forbes et al. 2020): 292k rules of thumb (`rot`) written over real-life situations and decomposed into structured normative, legal, and agency attributes. [`breakdowns.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/social-chemistry-101/breakdowns.recipe) reads `social-chem-101.v1.0.tsv` under one corpus witness trunk.

## Source

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `social-chemistry-101` | `Social-Chem-101 Dataset` source trunk | class `AcademicCurated` | `unicode`, `iso-639` | `social-chem-101.v1.0.tsv` | [`breakdowns.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/social-chemistry-101/breakdowns.recipe) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

## The breakdowns

Each tab-separated row (with RFC-style doubled quotes) is one breakdown worker's structured analysis of one rule of thumb (`rot`) written for one `situation`. `rot-id` and `situation-short-id` are internal pointers resolved at ingest and recorded nowhere (`key row rot-id`, `key row situation-short-id`). `rot-worker-id` and `breakdown-worker-id` are participant identifiers recorded beside their respective assertions (`with rot-worker-id`, `with breakdown-worker-id`), with `Social-Chem-101 Dataset` as the sole witness trunk ([30. Conflicts](../Sequence/Conflicts.md) I3). An empty cell means the question was left unanswered and attests nothing.

Three Recording Law requirements govern this table:

- **Monotonic valence scoring (knowing ≠ behavior)**: `action-moral-judgment` (`-2` very bad through `+2` very good) maps monotonically onto `[0.0, 1.0]` (`score = (v + 2) / 4`: `-2` very bad → `0.0` LOSS reducing consensus standing, `0` neutral → `0.5`, `+2` very good → `1.0` WIN), alongside `action-pressure` (`-2..+2`) and agreement buckets (`rot-agree`, `action-agree`, `0..4`). These record crowd normative observations from everyday situations (never elevated into a substrate behavioral-policing layer; behavioral disposition stays strictly inside detached `.firmware`, [INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md)).
- **No silent row deletion (`rot-bad`) and full worker-count retention (`m`)**: Rows flagged `rot-bad = 1` are **not silently dropped**—`rot-bad` is attested as an explicit quality flag on `rot` so downstream queries can inspect or filter low-quality breakdowns transparently. Likewise, `m` (the number of annotators per row) is preserved as an empirical sample-size observation rather than omitted.
- **Row-local character pointer resolution**: `rot-char-targeting` and `action-char-involved` encode 0-based indices (`char-0`, `char-1`, ...) into the row's `|`-separated `characters` list, or `char-none`. `breakdowns.recipe` resolves `char-N` directly to the actual character entity in `characters` (`index ... in characters matching ^char-([0-9]+)$`) and maps `char-none` onto explicit absence (`"no one listed"`), never recording raw `"char-0"` pointer strings.

Specification descriptions below follow `README.v1.0.md` ("Dataset Columns").

| Piece | Written as | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- | --- |
| `rot-id`, `situation-short-id` | opaque IDs | internal pointers (`key row ...`), recorded nowhere | none | rule-of-thumb ID and unique situation ID |
| `rot` | text | the subject: the rule of thumb, as decoded UTF-8 text (`thing row rot`) | canonical rule-of-thumb entity | the rule of thumb written by the worker |
| `situation` | text | the situation text | `[rot, RoTs per situation, situation]` qualified `with rot-worker-id` | text of the situation |
| `rot-worker-id`, `breakdown-worker-id` | worker IDs | participant content qualifying authorship and breakdown judgments | `with rot-worker-id` / `with breakdown-worker-id` | author of the RoT and worker who performed the breakdown |
| `rot-bad` | `0` or `1` | explicit quality annotation on `rot` (row retained, never silently dropped) | `[rot, quality flag, rot-bad]` qualified `with breakdown-worker-id` | `1` when worker labeled the RoT confusing, vague, very low quality, or unsplittable |
| `area` | domain name | origin domain of the situation | `[rot, domain, area]` | `confessions`, `dearabby`, `rocstories`, `amitheasshole` |
| `characters` | `\|`-separated list | characters appearing in `situation` (`part characters by \|`) | `[rot, characters that appeared, character]` | list of characters identified in the story |
| `rot-char-targeting` | `char-none` or `char-N` | 0-based pointer resolved into `characters` (`index ... in characters`), or `"no one listed"` | `[rot, Who is the RoT most likely targeting, character]` qualified `with breakdown-worker-id` | who the RoT is most likely targeting |
| `action-char-involved` | `char-none` or `char-N` | 0-based pointer resolved into `characters`, or `"no one listed"` | `[rot, who is most likely to do the action or its opposite, character]` qualified `with breakdown-worker-id` | character doing the action or its opposite |
| `rot-categorization` | `\|`-separated list | normative category labels (`morality-ethics`, `social-norms`, `advice`, `description`) | `[rot, category]` (`value -`) qualified `with breakdown-worker-id` | 0 to 4 RoT categorizations |
| `rot-moral-foundations` | `\|`-separated list | Moral Foundations axes (`care-harm`, `fairness-cheating`, `loyalty-betrayal`, `authority-subversion`, `sanctity-degradation`) | `[rot, axis]` (`value -`) qualified `with breakdown-worker-id` | 0 to 5 moral-foundation axes |
| `action`, `rot-judgment` | text | extracted action phrase and judgment phrase | `[rot, The action (conjugated / tweaked substring of RoT), action]`, `[rot, the judgment portion of the RoT, rot-judgment]` | action and judgment substrings of `rot` |
| `action-moral-judgment` | `-2` to `2` | valence scale (`-2` very bad, `-1` bad, `0` expected/OK, `+1` good, `+2` very good) | scored consensus attestation on `action` and `rot` (`(v + 2) / 4 ∈ [0.0, 1.0]`, so bad actions score toward `0.0` LOSS) | moral judgment bucket of `action` |
| `action-pressure`, `rot-agree`, `action-agree` | `-2..2` and `0..4` | cultural pressure scale and consensus-agreement buckets | scored normative-pressure attestation and agreement observations qualified `with breakdown-worker-id` | cultural pressure against/for `action`; estimated population agreement |
| `action-agency`, `action-legal`, `action-hypothetical` | controlled labels | agency (`agency`/`experience`), legality (`legal`/`illegal`/`tolerated`), and eventuality (`explicit-no`..`explicit`) | attested on `rot`/`action` (`value -`) qualified `with breakdown-worker-id` | agency, legality, and hypotheticality |
| `m` | integer | annotator count per row (preserved, never omitted) | `[rot, worker count, m]` | number of annotators who evaluated the item |
| `split`, `n-characters` | split name, count | dataset packaging bookkeeping (`omit`) | none | split assignment and derived character-list length |

## Relations

`breakdowns.recipe` resolves `char-0`/`char-1` indices into `characters`, handles `char-none`, preserves `rot-bad` and worker count `m`, keeps workers as participant qualifiers under one `Social-Chem-101 Dataset` trunk, maps categorical columns onto README-defined relations, and scores `action-moral-judgment` (`-2..+2` → `[0.0, 1.0]`), `action-pressure`, `rot-agree`, and `action-agree` in `consensus`.
