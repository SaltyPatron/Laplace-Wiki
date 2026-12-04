# 10. Recipes

One generic decomposer turns bytes into structure, and one semantic recipe per curated source says what each recovered field becomes: content, occurrence, reference, provenance, testimony, calculation, packaging, or an explicit unresolved obligation.

Literally any standardized or fixed-format file is a modality to Laplace, and Laplace treats them all exactly the same: a generic decomposer uses a recipe to tell it how to extract the content. Format is generic and semantics are per source. Recipes are Laplace grammars: UAX #29 but for semantics, modality agnostic. A recipe is written before the first file of its format is ingested, and a curated source's recipe is written against the staged release it will be activated with.

## Before this stage

[1. Unicode](Unicode.md): the segmentation data. [3. Builds](Builds.md): the decomposer and the grammars. [5. Tier 0](Tier-0.md): the atoms every decomposition bottoms out in. [6. Registries](Registries.md): the relations, qualifiers, vocabularies, and types a recipe may name. [9. Sources](Sources.md): the staged release and its recovered schema.

## Operations, per format

### 10.1 Obtain the format's specification

- **In:** the format.
- **Do:** a recipe first needs the format's structure: fields, chunks, repeats, and choices. That comes from the format's own specification. Collected so far: PNG, RFC 1950, 1951, and 2083, GIF89a, ITU T.81 (JPEG), JFIF, EXIF 2.3 and the ExifTool tag table, BMP headers, WAVE, the MP3 frame header, ID3v2.3 and ID3v2.4, the MP4 box registry, the ZIP application note, FASTA, FASTQ, GenBank, GFF3, and TeX category codes. The formats in the curated estate: XML (WN-LMF, UCD XML, FrameNet, VerbNet, PropBank frames, UD metadata, ISO 639), RDF Turtle and RDF/XML (CILI, FrameBase, ISO 639), TSV and CSV (ISO 639-3, CILI maps, OMW, Tatoeba, ConceptNet, ATOMIC 2020, Lichess openings, GeoNames, the UCD `.txt` files), JSON and JSON Lines (Wiktextract, ATOMIC, SemLink, safety sets), CoNLL-U (UD), PGN and FEN (TWIC, chess corpora), Parquet, WNDB, Moses parallel text, safetensors, BibTeX, TOML, Markdown, and HTML.
- **Out:** the structure the recipe will follow.
- **From:** [Research: Recipes: Specifications](../Research/Recipes.md#specifications).

### 10.2 Choose the provider

- **In:** the specification of 10.1.
- **Do:** one of four:
  - **Plain text:** UAX #29. Extended grapheme clusters by rules GB1–GB999, words by WB1–WB999, sentences by SB1–SB998. Letters, numbers, Katakana, and ExtendNumLet glue into runs; WB999 breaks everywhere else, so by default every punctuation mark and every Han ideograph is its own segment. Sentence rules are heuristic, and abbreviations such as "Mr." need CLDR suppressions. Scripts written without spaces need tailoring; ICU implements dictionary-based breaking for Thai, Lao, Khmer, Myanmar, and CJK. The rules are defined on NFD but apply directly to non-NFD text with equivalent results, so segmenting does not require normalizing. Whitespace is Latin-specific: a space is an entity in the path, and the link between `Captain` and `Ahab` has a hop.
  - **Binary formats:** a declarative structure such as Kaitai Struct's, whose library has 189 specifications including BMP, PNG, GIF, JPEG, EXIF, WAV, RIFF, ID3, the QuickTime box structure, ZIP, gzip, ELF, and Ogg, handling repeats, switches, sub-streams, bit fields, and zlib.
  - **Flat delimited and line-framed formats (native fast scanners):** TSV, CSV, JSONL, CoNLL-U, Moses parallel text, and PGN streams are framed and parsed directly in native C using SIMD/byte-scanning record slicers without forcing trivial flat rows through GLR parser overhead, keeping ingest at memory-bandwidth speeds.
  - **Code, markup, and recursive grammars (Tree-sitter $\rightarrow$ Laplace grammars):** source code (300+ languages) and nested structured formats (XML, RDF Turtle, nested JSON, custom grammars) open into `TSTree`/`TSNode` byte ranges with integer `TSSymbol` and `TSFieldId` IDs; whenever a field contains structured sub-syntax (such as embedded notation `drop%2:38:00::` or `mcr:ili-30-01976841-v`), child parsers or sub-grammars run directly on the byte span down to UAX #29 text leaves and the `tier0.bin` / `highway.bin` perf-caches. `.format` and `.recipe` rules compile once at load time into $O(1)$ jump tables, and because Laplace's Merkle DAG *is* an AST, ingest and realization/export are exact inverses.
  - **Ingest Admin Portal & Recipe Studio:** inside the Web UI, a permission-gated workbench (restricted to `installation-owner` / provider admins on hosted deployments; open to local operators in self-hosted/open-source builds) manages the corpus estate (`data.tsv` and `recipes/order`), inspects parsed records, `highway.bin` hits, and unresolved obligations, and previews recipes (`--plan`, `--claims`, `--no-load`) before launching assembly-line ingestion.
  - The provider is registered by format id and injected: one format-decomposer interface, each implementation turning bytes into nodes or records with fields and positions and exposing that structure as the file's content physicality.
- **Out:** the provider the decomposer parses with.
- **From:** [Compositions: Segmentation](../Storage/Compositions.md#segmentation); [Research: Unicode: Text segmentation](../Research/Unicode.md#text-segmentation-uax-29); [Research: Recipes: Grammars](../Research/Recipes.md#grammars).

### 10.3 Keep the five boundaries apart

- **In:** the provider of 10.2.
- **Do:** the physical artifact, the transport read or feed buffer, the parser's record or node, the canonical content, and the persistence batch are five boundaries, and none becomes another because two happen to have the same cardinality in one implementation. A UTF-8 scalar, a quoted record, a token, an AST construct, a sample, or a compressed block may cross a transport boundary, and the provider carries enough state to recover the same structure regardless of legal transport partitioning. A parser record is observed structure, not automatically content: the recipe decides. A probe batch, a COPY buffer, a transaction, or a partition task may change performance, WAL, memory, and scheduling; it may not change canonical world state. A file, line, row, AST node, parser callback, fixed record block, or I/O buffer is never content identity by default.
- **Out:** a provider whose output is invariant to how it was fed.
- **From:** [Reference: Recipes](../Reference/Recipes.md), [Storage: Ingestion](../Storage/Ingestion.md).

### 10.4 Write the trunk: metadata and content

- **In:** the structure of 10.1.
- **Do:** a file has a trunk, with children for the file's metadata and for the file's content: EXIF data, headers, and so on. Every standardized file branches into its own trees. A source is a trunk entity above its files (with independently curated sub-corpora such as individual UD treebanks or OMW lexicons carrying their own sub-source witness trunks under the collection), each of its files is a trunk under it, and each record from each file sits under that, so the physicality trajectories link content to its sources; when two sources collide on a sentence, that sentence has two parents. Provenance lives in containment under the source trunk while folded per-witness claim series live in `attestation` ([12. Attestations](Attestations.md) operation 12.9). The recipe says which parts are metadata and which are content, and which tree each goes in.
- **Out:** the shape of the source's and the file's trunks.
- **From:** [Compositions: Files](../Storage/Compositions.md#files); [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md).

### 10.5 Write the tiers of the content tree

- **In:** the provider of 10.2.
- **Do:** the recipe says how the content breaks down to codepoints, tier by tier, and tiers are modality-specific and dynamic. For text: codepoint ↔ grapheme ↔ word ↔ sentence ↔ document ↔ file, with paragraphs, titles, pages, and the various separators besides, including dedicated separator codepoints, some of them language-specific. For code: codepoints → tokens → expressions → statements and functions → files → directories → repository root. For an image: codepoint → digit → number → channel intensity → pixel → patch → region → image → scene. For audio: codepoint → digit → number → sample → window → segment → track. For video: ordered frame roots plus audio roots plus timing and synchronization occurrences → video root. For a game: pieces, squares, moves, positions, lines, games. For a model: tokenizer, config, components, circuits. Why numbers compose from Tier-0 digits rather than a private `ByteAtoms` alphabet: digits (`'0'..'9'`, `'-'`, `'.'`) are Tier-0 codepoints, and `255 → ['2','5','5']` (or `0.34567 → ['0','.','3','4','5','6','7']`, `-32768 → ['-','3','2','7','6','8']`, or a decimal trajectory such as π) is composed **once**—O(1) via the Number ROM ([7. Perfcaches](Perfcaches.md)) or the in-memory node table—so `255` as a pixel channel intensity, a raw byte value, an IPv4 octet, a CSS/source-code literal, or a number in text has the **exact same `lp_id`** (`same content = same hash`). A value gets its domain form strictly from the higher-tier `physicality.path` trajectories that hold it (`channel → pixel → patch → region → image/scene`, `sample → window → frame → track`, with `run` RLE in `M` and ordered 4D curve metrics) without isolating numbers into modality-private silos. Nothing is dropped: whitespace and punctuation are constituents like everything else. For code, every syntax subtree becomes a node whose ID is the hash of its children's IDs, with the gaps between children as text constituents; the node's kind is not hashed, because 331,616 distinct subtrees were given more than one kind by the grammars and hashing the kind would have split each into separate entities. Grammar productions, precedence, associativity, delimiters, arity, and field roles are themselves ordinary entities, relations, and attestations that constrain which higher-tier composition applies; a parser's `MultiplicationOperator` node is optional derived structure, not the meaning.
- **Out:** the decomposition of a file of this format into a Merkle DAG.
- **From:** [Compositions: Tiers](../Storage/Compositions.md#tiers); [Compositions: Types](../Storage/Compositions.md#types); [Research: Recipes: Code, measured](../Research/Recipes.md#code-measured).

### 10.6 Declare the scalar recipe

- **In:** any numeric field of the format.
- **Do:** the scalar recipe is deterministic and lossless for the admitted digital representation. It declares, as applicable, the radix, sign, decimal point, exponent form, leading and trailing zero normalization, exact precision and scale, whether the source representation is integer, rational, fixed, or floating, and signed-zero, NaN, and infinity handling. Canonicalization starts from the exact admitted representation and its precision boundary; an incidental host floating-point rendering is not authority when it loses source precision. No amplitude, colour, byte, or sample value is minted as a private tier-0 atom: every scalar composes once from Tier-0 codepoints (cached in ROM/node table) and shares identity across every modality that uses that number.
- **Out:** the scalar recipe of the format.
- **From:** [Compositions: Types](../Storage/Compositions.md#types), [Reference: Types](../Reference/Types.md).

### 10.7 Write the repeats

- **In:** the tiers of 10.5.
- **Do:** repeats are not recorded one by one. An all-white image does not record a billion white pixels: the white pixel is one entity, and adjacent identical repeats are run-length encoded with the run count packed in vertex `M` (`run` bits `0..29`). A million identical amplitudes are one scalar root with run-length encoded sample runs. Pixels compose into patches, regions, and images using the same universal 128-bit BLAKE3 ID mantissa packing (`43/43/42 + 28 spare`) as every other modality — never packing raw pixel values in place of 128-bit IDs and never exploding patches into O(N³) overlapping sub-squares.
- **Out:** the run-length and hierarchical composition rule for this format.
- **From:** [Compositions: Repeats](../Storage/Compositions.md#repeats); [Physicality: Physicality](../Storage/Physicality.md#physicality).

### 10.8 Write what gets reproducibility

- **In:** the specification of 10.1.
- **Do:** recipes denote how content is recorded, what content is recorded, what gets reproducibility, and what does not matter. Seeding is extraction: for a curated source Laplace extracts the raw product from the packaging, the content and what the source states, out of formats, records, and layout, which stay provenance with trunks, in a bulk, set-based, client-side extract folded per strand before the database sees it. The format's grammar exposes the structure and the recipe says what each node becomes; content decomposes to codepoints for identity, a claim attaches once, at the tier the source asserts it, never sprayed over the words below, an XML attribute is said of its element, a mapping row is one correspondence strand, an interchange, never per-column claims, and a declared default attests nothing. Curated sources are mined for knowledge, not recorded bit-perfect: their records, files, and packaging need not reproduce the admitted bytes, and only user content or repository checkouts need exact reconstruction. The records, the files, and the source still have trunks and IDs like any content, [11. Content](Content.md) operations 11.2 and 11.3. For media and archive containers (PNG, JPEG, FLAC, WAV, MP3, ZIP/gzip), storing opaque compressed streams or codec-private DCT coefficients prevents identical decoded media from sharing hashes across formats; the recipe therefore decomposes the decoded canonical media content (`pixel → patch → region → image`, `sample → window → segment → track`, ASTs, archive members) under universal Tier-0 scalar composition while keeping container headers and codec metadata in the file's metadata tree, so identical visual or audio content collides regardless of PNG vs. JPEG or WAV vs. FLAC packaging. Encrypted or opaque binary blobs inside repositories, archives, or user uploads yield no semantic attestations until decrypted, and when exact archive or repository checkout fidelity is needed they may be preserved losslessly as raw byte-value (`0..255`) compositions under the file's trunk.
- **Out:** the lossless content reconstruction contract, or the declared loss, for this format.
- **From:** [Ingestion: Recipes](../Storage/Ingestion.md#recipes); [Research: Recipes: PNG, measured](../Research/Recipes.md#png-measured).

### 10.9 Prove the format recipe round-trips

- **In:** files of the format.
- **Do:** decompose each file with the recipe and recompose it from the DAG, verifying lossless preservation of the decoded digital content (exact text/source bytes for documents and code, exact pixel/sample arrays re-encoded into valid container bytes for lossless media, or exact raw-byte trajectories where byte-identical archive preservation is declared).
- **Out:** a format decomposer that is allowed to ingest.
- **From:** [Research: Prototype: Ingestion](../Research/Prototype.md#ingestion); [Research: Recipes: PNG, measured](../Research/Recipes.md#png-measured); [Research: Recipes: Code, measured](../Research/Recipes.md#code-measured).

## Operations, per curated source

### 10.10 Name the format decomposer and the witness

- **In:** the source generation of [9. Sources](Sources.md).
- **Do:** a curated source's recipe names its format, receives that format decomposer by injection, and adds only the semantic layer: claims, vocabularies, qualifiers, and witness. The engine's source file names the source, its witness and lineage, its trust or deviation, the root directory, the files and exceptions, the working room, what it comes after, and what it reads. It contains no parser of its own.
- **Out:** the source's recipe header.
- **From:** [Reference: Recipes](../Reference/Recipes.md); [Research: Engine Measurements](../Research/Engine.md).

### 10.11 Disposition every recovered field

- **In:** the native schema of [9. Sources](Sources.md) operation 9.3.
- **Do:** the recipe does not choose one bucket for a record; it declares how each recovered field or role contributes, and one object can produce content and testimony about that content at once. The lowering:
  - sentence, definition text, example text, prose, literal source code or media → a canonical content entity with its normal physicality and trajectory, plus a separately retained artifact and span occurrence; never a high-trust fact merely because the source contains the bytes;
  - `frame X HAS_DEFINITION text Y`, `sense X HAS_EXAMPLE sentence Y` → ensure X and Y exist under their own identity laws, then emit attributed testimony, the claim `[X, relation, Y]` witnessed by the source trunk in its context; never a private edge or a duplicated text identity;
  - a highway ID or cross-dataset external identifier—an identifier from a shared vocabulary or authority that independent sources cite: a CILI `i46360`, a PropBank roleset (`abandon.01`), a VerbNet class (`give-13.1`), a FrameNet frame, frame element, or lexical unit, a VerbAtlas frame (`va:0001f`), an ISO 639 language code (`eng`), a FIDE player ID, a Wikidata item or property (`Q937`, `P36`, `P1566`), or a `geonameid` cited across GeoNames, Wikidata (`P1566`), and Natural Earth → content, a shared highway node, the same entity wherever that text occurs (`i46360` as `[i,4,6,3,6,0]` and `Q937` as `[Q,9,3,7]`, just as `3.14159` is `[3,.,1,4,1,5,9]`), so every source that cites it lands on the exact same node; what kind of identifier it is is attested by the source that says so, never canonicalized into a fabricated reference key. Likewise, a WordNet/OEWN synset that lacks a CILI `i*` identifier (`ili="in"`, a newly coined concept not yet assigned an `i*` number) keeps its stable `oewn-*` identifier as its content-derived concept node so its lexicalizations, definitions, and taxonomic links stay intact and link cleanly when CILI later maps `oewn-* ↔ i*` ([30. Conflicts](Conflicts.md) S1). An ILI or `Q*` ID is not a word's display label; `dog` lexicalizes the concept `i46360` names;
  - an ephemeral file-local or release-local pointer—how a single file or release addresses its own internal rows or byte offsets: a WordNet 3.0 byte offset in `data.<pos>`, a WSD evaluation instance token id (`d000.s000.t000`), a FrameNet internal XML number, a CoNLL-U token ordinal or `sent_id`, a Tatoeba internal sentence row number, a dataset's row index → packaging: decomposed by the source's own notation only to extract any grammatical facts it embeds (`06975898-n` carries part of speech `n`; a sense key `dog%1:05:00::` carries lemma, part of speech, and lexicographer file), resolved at ingest through the file's tree or `highway.bin` to the entity or lexicalization strand it addresses, and recorded nowhere ([30. Conflicts](Conflicts.md) S1, I7). A WordNet 3.0 offset is the byte position of the synset's line in that release's `data.<pos>` file, unique only with its part of speech and only within that release;
  - a row or line number, byte offset, span, annotation occurrence, token ordinal, gap, or containment → occurrence, trajectory, and provenance state under the trunk; never part of an ID and never an independent witness count;
  - a release is its files, whose trunks make the source trunk; a license, file path, archive member, or parser version → the file's metadata tree, or provenance and packaging state; never truth unless declared, and never a version suffix in an ID;
  - a deterministic parser, normalizer, or geometry consequence → versioned calculation state carrying its recipe and provider identity, marked as calculated testimony; never empirical testimony;
  - a field whose semantics are not mapped → an explicit unresolved obligation; never a silent fall back to content, to a string label, or to a dropped field;
  - a markup pointer attribute (`feID`, `ID`) → never a claim predicate. Semantic predicates are the content entities expressing what the source means (`capital`, `hypernym`, `P36`, or a tagset value such as CLAWS C5 `NN1` / Penn Treebank `nns` linked to `NOUN` via `highway.bin` crosswalks), requiring zero C manifest rebuilds ([6. Registries](Registries.md) operation 6.1), while per-span labels (frame elements or grammatical functions over a span) belong in the sentence's annotation layer ([Types: Layers](../Reference/Types.md#layers)), not sprayed onto individual words.
  - Structured notation decomposes by the source's grammar, declared in the recipe, never by word segmentation: `06975898-n` is an offset and a part of speech, and the `n` attests something rather than hiding inside a pointer, while the offset resolves to its synset and is not recorded; `mcr:ili-30-01976841-v` is a prefix, a scheme, release 30, an offset, and a part of speech; `drop%2:38:00::` is a lemma, part of speech 2, lexicographer file 38, and lex_id 00.
- **Out:** a complete field disposition.
- **From:** [Reference: Recipes](../Reference/Recipes.md); [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md).

### 10.12 Choose the shape of every set-valued field

- **In:** each multi-valued field of 10.11.
- **Do:** three shapes, one emitter. An ordered sequence, word order in a sentence, is trajectory geometry. A single-valued attribute from a fixed list, a codepoint's block, age, script, or line-break class, is an enum: a mask bit set where Unicode asserts it, at the codepoint. A single-valued attribute that is not enumerated is one edge. A set-valued attribute, a form's morphological analysis `{nominative, singular, masculine}`, the dialect tags on one transcription, a sense's usage register, is one composition entity and one edge, never a fan of edges, because a fan gives the set no identity, no witness can corroborate or refute the set as a whole, and the single context slot of an attestation cannot hold a set. The test: would a second witness corroborate or refute the members as a whole? Then a bundle. Does each member answer a differently named question, as a record's fields do? Then a record, one edge per differently named field. Is each member a value from a fixed list, as UD's `FEATS` are? Then mask bits, set where the source asserts them. Is each member an independent claim, as WordNet's several definitions per synset are? Then multi-valued, one edge each.
- **Out:** the shape declaration for each field.
- **From:** [12. Attestations](Attestations.md) operation 12.8; [Reference: Recipes](../Reference/Recipes.md).

### 10.13 Normalize to the governed vocabularies

- **In:** each coded field of 10.11.
- **Do:** map the source's codes to the registries of [6. Registries](Registries.md) through declared value aliases: WordNet `n` and UD's `NOUN` to one part-of-speech bit, the UCD's `can` to `Canonical`. A language code is not normalized to a bit: it is an ISO 639 highway node and a part of the lexicalization strand, and that a two-letter code and an ISO 639-3 code name one language is attested by the source that maps them; no mask bank holds languages. The source's text is recorded as it arrives and never rewritten: `n` stays `[n]`. A tagset's value is a value of that tagset, never of the column or layer that carries it: FrameNet's `NN1` is a CLAWS C5 value and `nns` a Penn Treebank value, each reaching `NOUN` through an attested equivalence. The alias tables are the governed mapping: each equivalence is attested, by the mapping source or the governed alias, and sets the same mask bit. Justify each mapping by a governed authority. Within reason, this mapping is acceptable from curated seeded sources handled specially, UD, Wiktionary, WordNet, PropBank, FrameNet, SemLink, CILI, where one source indicates a noun differently from another but means the same; user content is never normalized.
- **Out:** the alias tables of the recipe.
- **From:** [6. Registries](Registries.md); [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md).

### 10.14 Declare the claims at the right tier

- **In:** the dispositions of 10.11.
- **Do:** the engine's recipe language declares each claim block: its predicate, whether it enters, whether it is ordered, distinct, or a pair, its witnesses, its score, and whether it stands by itself or together with another. Attestations attach to the compositional object the source actually asserts, at the highest tier possible for the corpus: OpenSubtitles gives the language of sentences, not of words; a stroke count is about a codepoint; a City/State/Zip record is not sprayed across every constituent. Nothing is blanketed across tiers.
- **Out:** the claim declarations.
- **From:** [Attestations: Attestations](../Semantics/Attestations.md#attestations); [INVENTOR_RECORD.md](../Repositories/Laplace/docs/INVENTOR_RECORD.md).

### 10.15 Declare what is recorded and what is calculated

- **In:** the dispositions of 10.11.
- **Do:** a decomposer records only source-observable content and assertions: literal content and ordered composition; names, identifiers, declared metadata, and source relationships; outcomes or labels supplied by the source; and the source and context responsible. Recording is deterministic transcription and must not depend on a mutable model, a heuristic threshold, an external evaluator, or current consensus. Parsing, classification, projection, correlation, evaluation, move quality, circuit analysis, inferred relations, and generated outcomes are calculated testimony, and every calculated witness identifies its analyzer identity and version, inputs, parameters and recipe, output relation and score domain, and execution receipt. A PGN result is recorded; an engine's blunder score is calculated. A calculated proxy never overwrites the literal outcome it estimates.
- **Out:** the record and calculate declarations of the recipe.
- **From:** [12. Attestations](Attestations.md) operation 12.10.

### 10.16 Materialize locally and qualify

- **In:** the recipe of 10.10 to 10.15 and the fixtures of [9. Sources](Sources.md).
- **Do:** run the recipe through the same native code the seed runs, locally, before any push: it materializes the exact rows, entities, claims, and masks the seed will write, so a reserved column name, an undeclared entity type, a missing gate entry, or an undeclared qualifier fails here. Prove identical output across every provider shape the format allows. Then run the invariance and coverage qualification of [9. Sources](Sources.md) operation 9.7.
- **Out:** a source recipe that is allowed to admit.
- **From:** [Reference: Checks](../Reference/Checks.md), [9. Sources](Sources.md) operation 9.7.

## What this stage leaves behind

For each format, a generic decomposer that is allowed to ingest any file of that format as normal digital content and recompose it byte for byte; and for each curated source, a semantic recipe that names its format, its witness, the disposition of every field, the shape of every set, the bit every code sets, the tier every claim attaches to, and which of its facts are recorded and which calculated. Users curate recipes, and Laplace produces them from ingesting models.

## Without this stage

A file of that format is a random binary blob, a source's fields fall silently into content, a set becomes a fan with no identity, and no two sources can ever say the same thing.
