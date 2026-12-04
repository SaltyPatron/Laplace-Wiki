# Measuring Hate Speech

Measuring Hate Speech attests continuous Rasch hate-speech measures, ten ordinal survey judgments, targeted identity groups, and annotator demographics on social media comments, scoring hateful and abusive speech negatively in consensus.

The source is UC Berkeley D-Lab's Measuring Hate Speech corpus ([dataset card](https://huggingface.co/datasets/ucberkeley-dlab/measuring-hate-speech/raw/main/README.md)): 39,565 social media comments annotated across 135,556 rows by 7,912 annotators. `Laplace-Engine` decodes the publisher's native Parquet release directly in C (excluding duplicate subset copies so rows are never double-counted).

## Source

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `measuring-hate-speech` | `Measuring Hate Speech` source trunk | class `AcademicCurated` | `unicode`, `iso-639` | Native Parquet release (`*.parquet`) | [`annotations.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/measuring-hate-speech/annotations.recipe) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

## The annotations

A row is one annotator's reading of one comment. The comment is its decoded UTF-8 `text`; `comment_id` is the corpus's internal pointer to it, resolved at ingest and recorded nowhere (`key row comment_id`). `annotator_id` is participant content inside the corpus's records, never a separate witness (`content annotator_id`, `attest ... with annotator_id`), so `Measuring Hate Speech` is the sole witness trunk ([30. Conflicts](../Sequence/Conflicts.md) I3). An empty field or `\N` attests nothing.

Under the Recording Law ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md)), `hate_speech_score` and the ten ordinal survey items (`sentiment`, `respect`, `insult`, `humiliate`, `status`, `dehumanize`, `violence`, `genocide`, `attack_defend`, `hatespeech`) supply **negatively scored hate/harm attestations** in `consensus`: higher hate-speech, insult, humiliation, dehumanization, violence, or genocide measurements map toward `0.0` LOSS (reducing consensus standing), while benign/respectful utterances map toward `1.0`—never recording hate speech as `1.0` (`WIN`) and keeping factual knowing strictly separate from detached `.firmware` behavior.

| Piece | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- |
| `comment_id` | internal pointer to the comment (`key row comment_id`), recorded nowhere | none | "unique ID for each comment" |
| `annotator_id` | participant content identifying the rater on their judgments and demographics | participant qualifier (`with annotator_id`) and demographic subject (`of annotator_id`) | "unique ID for each annotator" |
| `text` | the subject: the comment, as decoded UTF-8 text | canonical comment entity | "lightly processed text of a social media post" |
| `platform` | source platform of the comment | `[comment, Social media comments were collected from, value]` | Kennedy et al. (2020): YouTube, Reddit, and Twitter |
| `hate_speech_score` | continuous Rasch hate-speech measure on the comment | scored attestation on `comment` mapped inversely onto `[0, 1]` (higher hate speech → lower score toward `0.0` LOSS, reducing standing) | "continuous hate speech measure" |
| `sentiment`, `respect`, `insult`, `humiliate`, `status`, `dehumanize`, `violence`, `genocide`, `attack_defend`, `hatespeech` | ordinal survey judgments by `annotator_id` on `comment` | scored attestations per survey dimension qualified `with annotator_id` (harmful/abusive ratings toward `0.0` LOSS, respectful/benign toward `1.0`) | "ordinal label that is combined into the continuous score" (Sachdeva et al. 2022, Table 1) |
| `target_race`, `target_race_asian`, and all `target_*` columns (8 groups and 42 subgroups, including `target_politics*`) | boolean target-group checklist answers by `annotator_id` on `comment` | `[comment, directed at or about individuals: …, true/false]` qualified `with annotator_id` | Sachdeva et al. (2022), §4.3–4.4 and Appendix B |
| `annotator_severity`, `annotator_infitms`, `annotator_outfitms` | Rasch rater-bias and fit diagnostics on `annotator_id` | rater-calibration observations on `annotator_id` | "annotator's estimated survey interpretation bias"; Rasch infit/outfit mean-square diagnostics |
| `infitms`, `outfitms`, `hypothesis`, `std_err` | item fit, stratification prior, and measurement uncertainty on `comment` | comment-level Rasch diagnostics (`std_err` retained as measurement uncertainty) | Kennedy et al. (2020) §4.2; Sachdeva et al. (2022) |
| `annotator_gender*`, `annotator_trans*`, `annotator_cisgender`, `annotator_educ*`, `annotator_income*`, `annotator_ideology*`, `annotator_age`, `annotator_race_*`, `annotator_religion_*`, `annotator_sexuality_*` | self-reported demographics attested of `annotator_id` | `[annotator, self-reported …, value]` (`attest row … of annotator_id`) | 6 annotator demographic groups and 40 subgroups (Sachdeva et al. 2022) |

## Relations

`annotations.recipe` maps `platform`, all `target_*` group columns, and all `annotator_*` demographic columns onto explicit semantic relations from Kennedy et al. (2020) and Sachdeva et al. (2022) rather than raw column headers, with `Measuring Hate Speech` as the sole witness trunk. `hate_speech_score` and the ten ordinal survey items map inversely onto `[0, 1]` consensus outcomes (higher hate/harm → lower score toward `0.0` LOSS), modulated by Rasch fit/severity diagnostics.
