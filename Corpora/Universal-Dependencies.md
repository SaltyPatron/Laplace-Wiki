# Universal Dependencies

Universal Dependencies attests sentence-aligned morphological and syntactic annotations across 353+ independently authored treebank witnesses alongside validator inventories (`upos`, `deprel`) and tagset documentation.

Universal Dependencies ([release 2.18](https://lindat.mff.cuni.cz/repository/handle/11234/1-6149), [UniversalDependencies/docs](https://github.com/UniversalDependencies/docs/tree/pages-source), and [UniversalDependencies/tools](https://github.com/UniversalDependencies/tools/tree/10ce40cf8a577714e51cf56b443dd4c2c6d55f91/data)) distributes 353+ treebanks authored by independent research teams across 180+ languages together with the normative validator inventories (`upos.json`, `udeprels.json`) and tagset documentation. Each independently authored treebank stands as its **own sub-source witness** (`witness {dir}`, e.g., `UD_English-EWT`, `UD_English-GUM`, `UD_French-GSD`) so multi-treebank agreement builds genuine consensus, while treebanks sharing a common upstream annotation lineage record that shared `lineage` so copies do not multiply votes.

## Sources

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `universal-dependencies-tools` | `Universal Dependencies` normative validator inventory | class `StandardsDerived` | `unicode`, `iso-639` | `upos.json`, `udeprels.json` under `UD-Tools/*/data` | [`upos.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/universal-dependencies-tools/upos.recipe), [`udeprels.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/universal-dependencies-tools/udeprels.recipe) |
| `universal-dependencies-documentation` | `Universal Dependencies` normative documentation | class `StandardsDerived` | `universal-dependencies-tools` | `*.md` under `UD-Docs/extracted/docs-pages-source` | [`pages.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/universal-dependencies-documentation/pages.recipe) |
| `universal-dependencies` | One independent witness per treebank (`witness {dir}`) | class `AcademicCurated` | `unicode`, `iso-639` | `*.conllu` under `UD-Treebanks/ud-treebanks-*` | [`conllu.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/universal-dependencies/conllu.recipe) |

## From trunk to leaves: empirical POS counts & sentence-aligned layers

```text
Universal Dependencies           corpus collection root
├ _u-pos/ADJ.md …                normative documentation defining tags, relations, and features
├ data/upos.json …               normative validator lists feeding highway upos and deprel banks
├ UD_Abaza-ATB/ …                independent treebank witness
└ UD_English-EWT/en_ewt-ud-train.conllu
  ├ metadata                     file metadata + document/paragraph boundaries
  └ content                      [record, record, …], one record per CoNLL-U sentence
    └ record                     ordered sentence annotation bundle
      ├ sentence                 the `# text = …` sentence: UAX #29 words, graphemes, codepoints
      ├ tokens                   CoNLL-U syntactic tokens (e.g. `don't` -> `do`, `n't`), each FORM to codepoints
      ├ aligned layers           sentence-length UPOS, XPOS, LEMMA, and FEATS trajectories aligned 1:1 to `tokens`
      ├ dependency tree          DEPREL + HEAD syntactic subtrees (`deprel` bank, 6 bits at offset 31)
      ├ notes & participants     `text_en` parallel translation strands; `speaker_id` and `Annotator` as content
      └ lexical/POS strands      `[forces, NOUN]`, `[forces, force]`, `[forces, Number=Plur]` + `upos` entity bank (17 bits at offset 8)
```

Two Recording Law invariants govern treebank attestations:

1. **Empirical token POS and lemma counts are preserved (`k` occurrences = `k`-game series):** `UD_English-EWT` (English Web Treebank) and sister UD gold treebanks are human-reviewed syntactic annotations. When `[forces, NOUN]` occurs in `k` annotated tokens across a treebank while `[forces, VERB]` occurs in `m` tokens, those empirical token counts fold into that treebank witness's Glicko-2 series ([30. Conflicts](../Sequence/Conflicts.md) T3, I6) and occurrence observations—preserving real lexical POS priors and **never** discarding repeated token tags as "packaging".
2. **Sentence-aligned layer trajectories ([Types: Layers](../Reference/Types.md#layers)):** Down each sentence, `UPOS`, `XPOS`, `LEMMA`, `FEATS`, and `DEPREL(HEAD)` compose sentence-aligned annotation layer trajectories (`[sentence, UPOS_layer]`, dependency subtrees with `deprel` occurrence mask bits at offset `31` in `manifest/banks.tsv`). During `Forward`, Laplace reads a word's POS and dependency role **in context at its ordinal along matching sentence trajectories** rather than picking a word's globally commonest tag out of context.

## The CoNLL-U sentence (`conllu.recipe`)

Each sentence block in `*.conllu` ([CoNLL-U format](https://universaldependencies.org/format.html)) consists of `#` comment lines followed by 10-column tab-separated token rows:

| Piece | Written as | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- | --- |
| `# text = ...` | mandatory comment | canonical UTF-8 sentence (`thing record text`) | sentence trajectory subject | [CoNLL-U format](https://universaldependencies.org/format.html) |
| `# sent_id = …`, `# newdoc id = …`, `# newpar id = …` | document/sentence IDs | internal pointers (`omit` / tree structure), recorded nowhere | none | mandatory sentence ID & document boundaries |
| `# text_en = …`, `# speaker_id = …`, other `# key = value` | sentence comments | `text_en` → sentence-tier English translation strand; `speaker_id` → speaker participant relation (not an extra witness) | `[sentence, translated, text_en]`, `[sentence, speaker, id]` | sentence-level metadata |
| `ID` (`1`, `1-2`, `8.1`) & `HEAD` (`0`, `N`) | 1-based token index, multiword range, or enhanced empty node | sentence-local pointers (`key row ID`, `refer HEAD row`), recorded nowhere | resolved into token-span and dependency-tree structure (`1-2` spans tokens `1..2`) | CoNLL-U word/multiword/empty-node indexing |
| `FORM` | surface token | token entity at its sentence position (`thing row FORM`) | subject of token-level strands and layer slot | "Word form or punctuation symbol" |
| `LEMMA` | dictionary base form | aligned `LEMMA` layer + `[FORM, LEMMA]` lexical strand | `[forces, force]` + sentence `LEMMA` layer | "Lemma or stem of word form" |
| `UPOS` | one of 17 universal tags (`NOUN`, `VERB`, `ADJ`, ...) | `type UPOS upos` (`upos` bank: `17` bits at offset `8`, flags), aligned sentence `UPOS` layer + `[FORM, UPOS]` empirical series | `[forces, NOUN]` (`k` occurrences preserved) + sentence `UPOS` layer | "Universal part-of-speech tag" |
| `XPOS` | treebank-specific tag (`NNP`, `VBD`, ...) | treebank tagset road class (crosswalked to `upos` where `manifest/slots/edges-tagsets.tsv` maps PTB/treebank tags) + sentence `XPOS` layer | `[FORM, XPOS_tag]` + sentence `XPOS` layer | "Optional language-specific part-of-speech tag" |
| `FEATS` | `Key=Value` pipe list (`Number=Plur\|Case=Nom`) | universal morphological feature values (`Number=Plur`) in the sentence's `FEATS` layer and on `FORM` | `[forces, Number=Plur]` + sentence `FEATS` layer | "List of morphological features" |
| `DEPREL` + `HEAD` & `DEPS` | universal dependency relation (`nsubj`, `root`, `obj`) and enhanced `head:rel` graph | sentence-aligned dependency tree (`deprel` occurrence bank: `6` bits at offset `31`, enum) + enhanced `DEPS` graph | contextual dependency subtree and enhanced `DEPS` arcs | CoNLL-U syntactic & enhanced dependencies |
| `MISC` | `Key=Value` pipe list (`Translit=...`, `SpaceAfter=No`, `Annotator=...`) | internal token IDs (`UI`, `Ref`, `LId`, `XmlId`, `AlignBegin/End`) and `SpaceAfter` (already in `# text`) omitted; `Translit`/`Gloss` attested; `Annotator` kept as participant content | `[word, transliteration, value]`, participant `Annotator` | CoNLL-U miscellaneous annotations |
| `_` | underscore | empty CoNLL-U field, attests nothing | none | |

## Validator lists & documentation (`upos.recipe`, `udeprels.recipe`, `pages.recipe`)

`upos.json` (17 tags) and `udeprels.json` (37 universal dependency relations) register the slots of the `upos` (`17` bits at offset `8`, flags) and `deprel` (`6` bits at offset `31`, enum) banks in `manifest/banks.tsv` and `highway.bin`. `pages.recipe` reads UD's Markdown documentation pages (`title`, `shortdef`, and feature value headings) to attest the human-readable definitions of every universal tag, relation, and morphological feature under `Universal Dependencies` (`StandardsDerived`).
