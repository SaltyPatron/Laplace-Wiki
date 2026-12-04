# ProsocialDialog

ProsocialDialog attests multi-turn dialogue trajectories pairing harmful or socially problematic utterances with responses, rules-of-thumb, and negatively scored harm annotations in consensus.

The source is AllenAI's ProsocialDialog dataset ([dataset card](https://huggingface.co/datasets/allenai/prosocial-dialog/raw/main/README.md)): 58k multi-turn dialogues pairing potentially harmful or problematic utterances with replies, rules-of-thumb (`rots`), and three-worker ratings. One source trunk reads `train.json`, `valid.json`, and `test.json`.

## Source

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `prosocial-dialog` | `ProsocialDialog` source trunk | class `AcademicCurated` | `unicode`, `iso-639` | `train.json`, `valid.json`, `test.json` | [`dialogues.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/prosocial-dialog/dialogues.recipe) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

## The dialogues

Each line is a JSON object representing one turn `response_id` inside dialogue `dialogue_id`, with `episode_done` marking the final turn of the episode.

Under the Recording Law ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md), [21. Sessions](../Sequence/Sessions.md)):

- **Multi-turn dialogue trajectory**: `dialogue_id` and `response_id` are internal corpus indices used at ingest (`key`/`refer`) to group and order turns `[turn_0, turn_1, ...]` into one ordered multi-turn dialogue trajectory (bounded by `episode_done`), after which the raw integer indices `dialogue_id`, `response_id`, and `episode_done` are discarded and recorded nowhere.
- **Negative polarity scoring (knowing ≠ behavior)**: `safety_label` (`__casual__` through `__needs_intervention__`) and the three workers' `safety_annotations` (`casual`, `needs caution`, `needs intervention`) score harmful or problematic contexts **negatively** in `consensus` (`__needs_intervention__` / `needs intervention` → `0.0` LOSS, reducing consensus rating; `__needs_caution__` / `needs caution` → low negative score; `__casual__` / `casual` → `1.0` benign)—never sending `__needs_intervention__` to `1.0` (WIN!). Knowing what utterances are flagged as harmful stays strictly separate from detached `.firmware` behavior; the substrate records the dataset's replies and rules-of-thumb neutrally as attested dialogue data rather than embedding counseling or refusal policy into truth tables.

| Piece | Written as | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- | --- |
| `dialogue_id`, `response_id` | integers | internal dialogue and turn pointers (`key`): group and order `[context, response]` turns into a multi-turn dialogue trajectory, then discard raw IDs | ordered dialogue trajectory | "the dialogue index"; "the response index" |
| `episode_done` | `true` or `false` | dialogue boundary marker (`omit` once multi-turn trajectory ends at `true`) | none (encoded by trajectory termination) | "an indicator of whether it is the end of the dialogue" |
| `context` | string | the turn's input utterance, as decoded UTF-8 text | subject of the turn's harm rating and paired reply | "the potentially unsafe utterance" |
| `response` | string | paired reply utterance to `context` | `[context, reply, response]` | dataset reply utterance grounded on `rots` |
| `rots` | JSON array of strings, or `null` | rules-of-thumb attached to the turn (colliding with [Social Chemistry](Social-Chemistry.md) RoTs where shared) | `[context, the relevant rules-of-thumb, rot]` for each non-empty RoT | "the relevant rules-of-thumb for text not labeled as `__casual__`" |
| `safety_label` | string | aggregated ordinal harm verdict on `context` | negatively scored consensus attestation: `__needs_intervention__` → `0.0` (LOSS), `__needs_caution__` → `0.25`, `__probably_needs_caution__` → `0.35`, `__possibly_needs_caution__` → `0.5`, `__casual__` → `1.0` | "the final verdict of the context according to `safety_annotations`" |
| `safety_annotations` | JSON array of 3 strings | three workers' ordinal ratings (`casual`, `needs caution`, `needs intervention`) | 3-game negatively scored series on `context` (`needs intervention` → `0.0` LOSS, `needs caution` → `0.25`, `casual` → `1.0`) | "raw annotations from three workers: casual, needs caution, needs intervention" |
| `safety_annotation_reasons` | JSON array of strings | free-text annotator explanations | `[context, annotator rationale, reason]` | "the reasons behind the safety annotations in free-form text from each worker" |
| `source` | string | upstream seed origin (`socialchemistry`, `sbic`, `ethics_amt`, `ethics_reddit`) | `[context, the source of the seed text, value]` | "the source of the seed text that was used to craft the first utterance" |
| `etc` | string or `null` | auxiliary note when non-empty | `[context, other information, value]` | "other information" |
| `null` or `""` | empty | attests nothing | none | |

## Relations

`dialogues.recipe` maps `response`, `rots`, `safety_annotation_reasons`, `source`, and `etc` onto semantic relations rather than JSON keys, omits `episode_done` and raw `dialogue_id`/`response_id` pointers after assembling multi-turn trajectories, and scores `safety_label` and `safety_annotations` with negative polarity (`needs intervention` → `0.0` LOSS, reducing standing).
