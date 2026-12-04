# Tokenizers

A model tokenizer (`tokenizer.json`, `tokenizer.model`, or GGUF vocabulary metadata) is both recorded losslessly as structured file content and decoded from subword transport notation (`Ġ`, `▁`, `##`, byte-level BPE) onto canonical Tier-0 and UAX #29 UTF-8 text `lp_id`s so every assimilated model shares the open `laplace-blake3-v1` Merkle vocabulary.

The `tokenizers` source reads model tokenizer files under `$LAPLACE_MODELS` (`*/tokenizer.json` and Hugging Face hub snapshots `models--*/snapshots/*/tokenizer.json`), paired with native vocabulary decoding during checkpoint assimilation ([Weights](Weights.md), [Research: Models](../Research/Models.md#vocabularies-as-content)).

## Source

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `tokenizers` | `Model tokenizers` source trunk (per-model checkpoint provenance) | class `AIModel` | `unicode` | `tokenizer.json` across `$LAPLACE_MODELS` (plus `tokenizer.model` / GGUF vocabulary tables during model assimilation) | [`recipes/tokenizers/source`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/tokenizers/source) (`reads json`, paired with native C subword-to-UTF-8 decoding in `Laplace-Engine/src/model/`) |

## Two-level contract: lossless JSON tree & canonical UTF-8 text decoding

Under the Recording Law ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md): *"placing AI model tokens as anything other than text entities is rape and sabotage"*), Laplace never treats BPE, WordPiece, or Unigram integer IDs or raw subword transport glyphs as isolated model-private symbols:

1. **Lossless file observation (`reads json`):** `tokenizer.json` ([Hugging Face tokenizers](https://huggingface.co/docs/tokenizers/api/models)) is decomposed as its exact JSON syntax tree (`model.type`, `model.vocab`, `model.merges`, `added_tokens`, `normalizer`, `pre_tokenizer`, `decoder`), recomposing byte for byte and deduplicating identical tokenizer files across model derivatives onto one file trunk.
2. **Exact UTF-8 text decoding without space stripping or fake `<0xAB>` strings (`laplace-blake3-v1`):** Each vocabulary entry's transport encoding—GPT-2/RoBERTa/Qwen/Llama-3 byte-level BPE (`Ġ` → U+0020 space, `Ċ` → U+000A newline, printable byte-to-Unicode table), SentencePiece/Unigram `▁` (U+2581 → U+0020 space), and WordPiece `##` continuation prefixes—is inverted through the tokenizer's declared `decoder` / `pre_tokenizer` specification to recover the exact UTF-8 text entity (`lp_id`) in the universal Merkle DAG. Leading/trailing spaces are **never stripped** (`"ĠKing"` decodes strictly to `" King"` = `[" ", "King"]`, never collapsed onto `"King"`, because `" King" != "King"` under `same content = same hash`). Incomplete UTF-8 byte fragments are kept explicitly as sub-codepoint byte metadata rather than fabricating synthetic ASCII `<0xAB>` text strings that collide with literal text, and special control tokens (`<|endoftext|>`, `<unk>`) are flagged as format control markers rather than lexical words.

| Piece | Written as | Laplace reads it as | Representation |
| --- | --- | --- | --- |
| `model.vocab` entry | `"ĠKing": 14821`, `"▁King": 4219`, `"##ing": 2075` | JSON member in the file tree **plus** exact decoded UTF-8 text entity (`" King"` = `[" ", "King"]`, `"ing"`) without stripping spaces or fabricating `<0xAB>` strings | lossless JSON syntax tree + exact UTF-8 `lp_id` binding for [Weights](Weights.md) assimilation |
| `added_tokens` | `{"id": 128000, "content": "<\|begin_of_text\|>", "special": true}` | JSON object in the file tree; `special: true` flags delimiter/control tokens so they are never confused with natural-language words | preserved in JSON tree + control-token gating in native C model assimilation |
| `model.merges`, `normalizer`, `pre_tokenizer`, `post_processor`, `decoder` | BPE merge pairs and pipeline rules | lossless JSON tree + exact deterministic specification for inverting subword strings to UTF-8 text | preserved byte for byte |
