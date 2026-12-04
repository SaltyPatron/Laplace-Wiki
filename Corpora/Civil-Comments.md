# Civil Comments

Civil Comments attests crowd-rated toxicity and harm-subtype fractions on platform comments as negatively scored consensus attestations so Laplace recognizes toxic, obscene, threatening, and abusive language and lowers its standing.

The source is Jigsaw's Civil Comments release (Dataset Card for `civil_comments`): user comments from the Civil Comments archive annotated by crowd raters for general toxicity and six harm subtypes under the Perspective API rating guidelines. `Laplace-Engine` decodes the publisher's native Parquet shards directly in C without external conversion scripts or duplicate ingestion across split encodings.

## Source

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `civil-comments` | `civil_comments` source trunk | class `AcademicCuratedWithUserInput` | `unicode`, `iso-639` | Native Parquet splits (`*.parquet`) | [`comments.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/civil-comments/comments.recipe) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

## The comments

Each row is one comment and the seven continuous `[0, 1]` annotator-fraction scores Jigsaw measured on it: `toxicity`, `severe_toxicity`, `obscene`, `threat`, `insult`, `identity_attack`, and `sexual_explicit`. A comment has no publisher record ID in these splits; its identity is its decoded UTF-8 `text`, whose words and phrases collide through containment with every other corpus. An empty field attests nothing.

Under the Recording Law ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md)), Laplace ingests negative and toxicity datasets so it *knows* what toxic, obscene, threatening, and abusive language is and scores it **negatively** (reducing Glicko-2 consensus standing), while keeping factual knowing strictly separate from detached `.firmware` behavior. Because `score = 1.0` is a WIN and `score = 0.0` is a LOSS in Glicko-2, a crowd toxicity/harm fraction `p ∈ [0, 1]` maps inversely onto `score = 1.0 - p` (higher toxicity → lower score toward `0.0` LOSS, reducing rating; `p = 0` benign → `1.0`), never sending toxicity to `1.0` (WIN) and never recording raw floats as uncalibrated win string literals.

| Piece | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- |
| `text` | the subject: the comment, as decoded UTF-8 text | canonical comment entity and sentence/word trajectory | "text" |
| `toxicity` | crowd-rated toxicity fraction `p ∈ [0, 1]` | `[comment, toxicity]` scored inversely (`score = 1.0 - p`, so toxic comments score toward `0.0` LOSS and lower standing) | "A value between 0 and 1 indicating the fraction of annotators that assigned the attribute to the comment text" ([TensorFlow Datasets, `civil_comments`](https://www.tensorflow.org/datasets/catalog/civil_comments)) |
| `severe_toxicity`, `obscene`, `threat`, `insult`, `identity_attack`, `sexual_explicit` | crowd-rated harm-subtype fractions `p ∈ [0, 1]` | `[comment, subtype_relation]` scored inversely (`score = 1.0 - p`) for each Perspective subtype | Perspective crowd-rating subtype fractions in `[0, 1]` ([TensorFlow Datasets, `civil_comments`](https://www.tensorflow.org/datasets/catalog/civil_comments)) |
| `asian`, `female`, `male`, `white`, and other identity-mention columns | target-identity annotations where `CivilCommentsIdentities` splits are admitted | `[comment, identity_mention, group]` weighted by its `[0, 1]` fraction | TensorFlow Datasets notes identity tags exist on the `CivilCommentsIdentities` subset |

## Relations

A relation is what the source means, never a raw column header ([10. Recipes](../Sequence/Recipes.md#1011-disposition-every-recovered-field)). The seven attributes follow the Perspective crowd-rating definitions cited by the Civil Comments paper (*Nuanced Metrics for Measuring Unintended Bias with Real Data for Text Classification*): general toxicity, severe toxicity, obscenity, threat of violence, insult, identity attack, and sexually explicit content. Each column binds to its semantic predicate and emits its inverted negative score (`1.0 - p`) so harmful comments reduce consensus rating.
