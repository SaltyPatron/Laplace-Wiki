# Recipes

A source is a directory under `recipes/` holding a `source` file and a recipe for each kind of file the source comes in; a recipe is configuration, the layout or grammar that gives a file its tree and what each named part of that tree is, read by one decomposer; the file `order` lists the sources in the order they go in.

There is one compiled structure reader (`Laplace-Engine/src/ingest/structure_compile.c`, `structure_records.c`, `structure_decode.c`) and one compiled statement VM (`src/ingest/recipe_compile.c`, `recipe_says.c`, `say.c`); no code hardcodes a single source. A line is one directive; `#` where a line begins or after a space begins a comment, outside a name written between double quotes; a name of several words is written between double quotes; `$NAME` in a path is read from the environment (`LAPLACE_DATA`, `LAPLACE_MODELS`, `LAPLACE_SRC`, and `$HOME` with `USERPROFILE` fallback on Windows); `*` in a root takes the newest of several. A recipe line the engine does not know stops the recipe's load and says which line.

For a curated source, reading is extraction: the recipe takes the raw product, the content and what the source states, out of the packaging, its formats, records and layout, which stay as provenance with their trunks. **Fast native scanners** handle flat line- and delimiter-based formats (`tsv`, `csv`, `psv`, `jsonl`, `conllu`, `wndb`, `pgn`, paragraphs) directly at memory bandwidth without GLR CST overhead, while **compiled Tree-sitter grammars** parse programming languages (300+ code grammars) and genuinely nested markup/graph formats (`tree-sitter-xml`, `tree-sitter-json`, `tree-sitter-turtle`, plus nested sub-grammars via `ts_parser_set_included_ranges` where needed) down to UAX #29 text leaves and `tier0.bin` / `highway.bin`. `.format` and `.recipe` rules compile once at load time into $O(1)$ jump tables and hash-indexed disposition programs. Content decomposes to codepoints for its identity; a claim attaches once, at the tier the source asserts it, never spread over the words below; an XML attribute is said of its element; a mapping row is one interchange strand, never a claim per column; and a default the format declares (`default FIELD VALUE`) attests nothing.

## The source file

| Directive | Meaning |
| --- | --- |
| `name NAME` | the source's name, the name `laplace ingest NAME` and `order` use |
| `witness NAME...` | who testifies when this source attests, named as content inside the source record (`[record, file trunks]`); `{dir}`, `{name}`, `{first NAME}` expand per file when needed for sub-record voices |
| `lineage NAME...` | the witness it derives from; copies of one lineage fold into one dependence root per claim while each witness trunk keeps its `attestation` row |
| `class NAME` / `trust N` | the witness's trust prior: either a named trust class from `Laplace-Native/manifest/trust_classes.toml` or an explicit numeric trust prior in `[−1, 1]` |
| `held REASON` | a source not yet supplied on disk: `laplace ingest --plan` reports `REASON` without failing |
| `root PATH` | where the source is kept; several may be given and the first that exists is the source |
| `files PATTERN` | the files it is, when not everything under a root; several may be given |
| `ignore NAME` | ignore-file name (`.gitignore`) respected in gitignore syntax under walked directories |
| `except PATTERN...` | files under its root that are not the source |
| `prefer NAME over NAME` | read a preferred sibling file when present, falling back otherwise |
| `zip ARCHIVE_PATTERN MEMBER_PATTERN` | read matching stored or deflated ZIP members through the source's streaming record recipes. Match the archive basename and the member's internal path separately. |
| `called NAME` | the source's record, where its witness is named file by file: the first part of its trunk |
| `after SOURCE...` | the sources it comes after; `order` is the total order. A source asked for by name is run after every source it comes after, each its own run; one whose prerequisite did not go in is not begun |
| `reads FORMAT...` | its files are ordinary content, read as these formats, the recipes that belong to no source |

A recipe of a source takes the source's witness, lineage, and trust unless it names its own.

OpenSubtitles declares `zip *.txt.zip OpenSubtitles.*-*.*`. The plan lists selected members as `archive!/member` and counts their uncompressed sizes. Loading reads directly through MiniZip and checks the stream length and CRC. The ingestion path creates no extracted files. Encrypted archives, unsafe member names, unsupported compression and incomplete pairs fail explicitly.

A pair has its own alignment keys. The publisher's full language tags remain in the member path and pair scope. Language resolution uses a registered alias when available and otherwise checks the primary language without inferring a spoken variety from a region. If both representations exist, the plan prefers the loose sides after checking sizes. Actual ingestion compares every byte before reading that pair once. Unequal or empty record counts prevent publication of the source. Matching record counts alone cannot validate a translation.

## The recipe file

### Which files, and what gives them a tree

| Directive | Meaning |
| --- | --- |
| `name NAME` | the recipe's name (also referenced by `@RECIPE/FIELD` in `.firmware`) |
| `match GLOB...` | files it applies to, by file name; a glob with a directory in it, `annotated/train-*`, by the end of the path; the most specific pattern wins |
| `interpreter NAME...` | shebang interpreters (`sh`, `bash`, `python3`, `node`) that match extensionless executable scripts |
| `grammar text \| NAME` | UAX #29 text, a compiled Tree-sitter grammar loaded from `$LAPLACE_GRAMMARS`, or a native Engine grammar (`pgn`, `fen`) |
| `format NAME` | loads `recipes/formats/NAME.format` (`xml`, `json`, `turtle`, `conllu`, `wndb`, `csv`, `tsv`, `psv`), declaring the Tree-sitter grammar, record boundaries, column bindings, and `node` rules once for every recipe of that format |
| `product-format NAME` | composes outer framing records around an inner product format |
| `input decode NAME` | decodes binary container input (`syzygy` in `src/chess_syzygy.c`) before the grammar parses it ([Syzygy](../Corpora/Syzygy.md)) |
| `like RECIPE` | reads as that recipe does, its layout and dispositions, under its own name, witness, lineage, and trust |
| `class NAME`, `witness NAME...`, `lineage NAME...` | as for the source, for this recipe alone |

A recipe that names only a grammar records each file as its syntax tree, byte for byte. A recipe that lays a file out (`.format` node/column rules or compiled `tier` packaging) and says what its parts are is a curated source.

### Formats, grammar nodes, and compiled tier layouts

Format files (`recipes/formats/NAME.format`, with `include OTHER`) and recipes map compiled Tree-sitter CST nodes, tabular columns, and sentence layers directly into `SemanticRecord` values:

| Directive | Meaning |
| --- | --- |
| `records SYMBOL...` | top-level Tree-sitter node types streamed as independent records in a single pass across batches |
| `columns ID FIELD under ROW tier N fields A B ...` | maps fixed positional child nodes (such as CoNLL-U's 10 tab-separated columns under `word_line`) to field names in $O(1)$ |
| `node TYPE group [as NAME] [name PATH...] [list] [kind]` | a composite CST node (`as record`, `as row`, or named by `PATH` / `kind`) |
| `node TYPE note name FIELD text FIELD` | a comment/note CST node (`# key = value` in CoNLL-U) |
| `node TYPE value name PATH text PATH` | a named attribute or key/value CST node |
| `node TYPE text [raw] [join] [kind] [field NAME grammar SUBGRAMMAR]` | a text leaf; `field NAME grammar SUBGRAMMAR` chains an inner Tree-sitter grammar (`kv_pipe`, `ud_relation`, `deps`, `ud_misc`) over that field's byte range |
| `node TYPE member name FIELD value FIELD` | an object member naming its value child |
| `node TYPE skip` | skips the CST subtree |
| `resolve xml \| json \| turtle \| lines` | unescapes format-level character/entity encodings |
| `trim`, `levels NAME...`, `split ELEMENT...` | whitespace trimming, nested JSON object levels, and multi-core record partitioning |
| `surface TIER ROW ID FORM [separator SEP] [unless FIELD VALUE] [verify text spacing]` | reconstructs or verifies a sentence record's untokenized surface text (including CoNLL-U multiword tokens and `SpaceAfter=No`) against its `# text = ...` note |
| `layers TIER ROW FIELD...` | aligns per-token annotation columns (`FORM`, `LEMMA`, `UPOS`, `XPOS`, `FEATS`, `DEPREL`, `DEPS`, `MISC`) as compact sentence-level layers |
| `annotations TAG TAG_BANK HEAD RELATION RELATION_BANK` | on an indexed `surface`, attest the ordered tag and dependency axes on the sentence. Basic word rows define positions. Each dependency pairs the full relation with a signed head displacement, with zero reserved for the root. Only complete axes produce a layer claim. |
| `tree TIER ROW HEAD DEPREL` | composes the sentence's syntactic dependency tree over row ordinals and `DEPREL` slots |
| `part PATH grammar SUBGRAMMAR` / `part PATH by SEP [is IS] [pieces N] [space CHAR]` | parses an embedded field (`CxnElt`, `Functor`, `fen`, `json`, `object`, or `lp_parts` separators) through its compiled child grammar |
| `empty TEXT...` | sentinel token (`_` in CoNLL-U) denoting an absent field that attests nothing |
| `tier NAME by SEP`, `names ...`, `header`, `skip N`, `note`, `comment`, `remark`, `quoted`, `padded`, `is SEP`, `continued`, `escaped CHAR` | declarative flat-file layout directives compiled at recipe load into fast native record/column scanners (`lp_records`, `lp_paragraphs`, `lp_conllu_records`, `lp_csv`/`lp_tsv`/`lp_psv`, `wndb`) |

### What each named part is

| Directive | Meaning |
| --- | --- |
| `content NAME...` | the part is content, the text it is, the same entity wherever that text stands |
| `key TIER NAME [within SCOPE]` | the part is the file's or record's internal pointer (`key row ID within record`): it resolves to the TIER's thing, preserving occurrence ordinals within `SCOPE`, and is written nowhere. A highway ID is never a `key`: it is content |
| `refer NAME TIER [within] [TIER...]` | the part's text is a pointer to a TIER, here or in another recipe of the source: it resolves to that thing; unresolved pointers are reported as explicit errors rather than silently dropped |
| `index FIELD in LIST [matching PATTERN] [base 0\|1]` | resolves a record-local numeric index into a parsed list; invalid or out-of-range indices reject admission rather than fabricating content |
| `type NAME LIST... [matching PATTERN] [as TEMPLATE...] [node]` | resolves the part through the highway's `LIST` (`lp_highway_resolve` / `lp_highway_key`); with `node`, the key is the canonical highway identifier text itself (`abandon.01`, `NOUN`, `nsubj`) |
| `type NAME upos crosswalk TAGSET` / `vocabulary NAME` | maps a source tagset (`brown`, `ptb`, `wordnet-pos`, `webster-pos`, or `recipes/vocabularies/NAME.tsv`) to its highway slot and crosswalks it to `upos` |
| `value LIST NAME...` | declares what `NAME` means when attested: a value from highway road class `LIST` (or `-` for the source's own inventory), emitting `[thing, value]` (or `[thing, [KEY, VALUE]]` for `Name=Value` features) with zero markup column names in the claim |
| `relation "TEXT" NAME...` | declares in the source's own documented words (`"TEXT"`, never the raw column/attribute identifier) the relation `[thing, TEXT, value]` that `NAME` states (also referenced by `@RECIPE/NAME` in `.firmware`) |
| `dependence TIER CLASS` | marks observations emitted in `TIER` (including under `when`/`always`) with `LP_SAID_DEPENDENCE` (`7`) bound to `CLASS` in `manifest/trust_classes.toml` (such as `DerivedCalculation`), while keeping the corpus trunk as witness |
| `default FIELD VALUE` / `unless_equal FIELD OTHER` | suppresses redundant testimony when a field equals its format-declared default or duplicates a sibling scalar |
| `admit references NAME...` | admits only records whose external keys belong to the exported provider domain |
| `metadata NAME...` | the part is said of the file itself: it goes in the file's metadata tree |
| `omit NAME...` | the part is the file's bookkeeping, read by nothing, nor anything inside it |
| `perfcache` | properties already present in `tier0.flags` are read from the flags ROM and not re-attested |
| `own NAME...`, `codepoints NAME...`, `range NAME...` | source-scoped values and hexadecimal codepoint / `FIRST..LAST` notations |

Names are written as the file writes them. `ELEMENT.NAME` scopes `NAME` to `ELEMENT` (`MISC.Translit`); `NAME*` matches by prefix; `note:NAME` matches a comment/note key. Any named part left without a disposition—or attested without a `value` or `relation` meaning—is counted and reported as an explicit unresolved obligation (`say_obligations`), never silently dropped or polluted with raw markup names.

### Paths

Wherever a line names a part, it may name it by a path from the part being read: `A/B` the B in its A; `^` what it is inside; `^NAME` the nearest part of that name it is inside; `N` its Nth part, counted from 1 (`start/3` is `ice_cream` in `/c/en/ice_cream/n`); `NAME[CHILD=VALUE]` a part of that name whose CHILD is written VALUE (`property[predicate=skos:definition]`); `.` the part itself.

### What a part is the thing of

| Directive | Meaning |
| --- | --- |
| `thing TIER NAME... [resolved]` | a TIER is the thing its part `NAME` names, or the path of several parts (`resolved` keeps the non-empty resolved parts in recipe order); supports `NAME matching PATTERN`, `NAME space CHAR`, and `literal "TEXT"` |
| `thing TIER NAME... within` / `within-file` | scopes a local name within its enclosing thing or file |
| `thing TIER span START END TEXT [inclusive]` | the codepoint span `START..END` of `TEXT` |
| `thing TIER NAME... of [CHILD]` | the path of the things of its named child parts in file order (`thing DEPS of edge`) |
| `thing TIER .` | the part itself, whole |
| `thing TIER NAME product PRODUCT` | the product a native grammar reads off the part (`position` for `pgn`; [Chess](../Sequence/Chess.md)) |

### What a file attests

| Directive | Meaning |
| --- | --- |
| `attest TIER NAME... [of PATH] [by PATH]` | emits `[thing, value]` (for `value`-typed fields) or `[thing, TEXT, value]` (for `relation "TEXT"` fields) on `TIER`'s thing (or `of PATH`) |
| `relate TIER NAME to NAME [of PATH] [alone] [by PATH]` | emits `[thing, relation, other]` where the first `NAME` has a `value` declaration (`[thing, relation]` when `alone` and the target is omitted, such as CoNLL-U `HEAD = 0`) |
| `pair TIER NAME... [of PATH]` | emits `[thing, value]` directly (`pair row MISC.CopyOf`) |
| `holds TIER NAME... [via]` | relates `TIER` to inner things declared with `value` |
| `itself TIER [by PATH]` | `TIER`'s thing is itself the n-ary claim tuple |
| `voices TIER NAME... [within-file]`, `voice TIER NAME` | records speaker/annotator qualifiers (`LP_SAID_VOICE`) inside the judgment record while keeping the corpus trunk as witness |
| `together TIER` | groups a record's claims with 1-based ordinal positions in vertex `M` |
| `games TIER NAME` | sets the observation repeat count (`run` / `games`) from an integer count column |
| `score TIER NAME [from A to B]` | maps a numeric rating on `[A, B]` into `[0, 1]` (`WIN`, `DRAW`, `LOSS`, or `LP_SPARE_SCORE`) |
| `strict TIER` | refuses any record of `TIER` that attests nothing or has an out-of-range/non-numeric `score`, exiting 1 before registering a witness (`statement.recipe`) |
| `where NAME is \| is-not \| matches ...` | filters outermost records that speak |
| `when NAME is \| is-not \| matches ...`, `always` | conditional block over `attest`, `pair`, `relate`, `omit`, `refer`, and `dependence` |
| `stem [FROM] TO`, `itself-mark CHAR`, `about PATTERN`, `line PATTERN` | filename stem extraction, UCD self-codepoint marker, and page-pattern extraction |

Nothing is renamed: every entity and documented relation text is decomposed as written.

### The highway

A resource's recipe says which of its things are types and what it maps between them; `laplace highway` reads every source that says any, in order, by the same decomposer, so a type's ID is the very thing its recipe composes for it when the source is ingested ([Types](Types.md)).

| Directive | Meaning |
| --- | --- |
| `types LIST "SAY" TIER` | each thing of TIER is a type of the highway's LIST, in the order the files write them (a text of a list is a type by itself) |
| `keyed LIST TIER PATH [matching PATTERN] [as TEMPLATE]` | the value at PATH is a resource's identifier of that type, as those who point at it write it |
| `alias LIST TIER PATH [matching ...] to PATH [matching ...]` | an identifier that names the type another identifier names |
| `maps TIER PATH LIST [matching ...] to PATH LIST [matching ...]` | an edge between the type one identifier names and the type another names |

A pattern is POSIX extended; a template writes `\0` the whole match and `\1` to `\9` its parts; with no template, the first part, or the whole. Any reference that names no type in its list is reported as an explicit diagnostic/failure rather than silently dropped.

## How a file is recorded

A file's **content identity** is strictly the Merkle root of its content tree — mutable OS filesystem metadata (`stx_mtime`, `stx_atime`, `stx_ctime`, `pathname`) must **never** salt content identity, so moving or touching an identical file collides on the exact same content `lp_id`. Filesystem provenance (`pathname`, `filename`, timestamps) attaches separately as metadata/witness container records referencing the canonical content node. Unhandled metadata or recipe fields surface explicitly as obligations (`say_obligations`) rather than being silently dropped. A file recorded by its grammar decomposes into its lossless syntax tree with exact inter-token bytes preserved so it recomposes byte for byte; leaves are text, decomposed by UAX #29. A curated file's content is its outermost records in file order without synthetic chunking or arbitrary block-splitting boundaries. The file's provenance record is written last after its content and attestations commit.

A source's trunk is `[record, content]`: the record is the witness its `source` file names, or its `called` line where the witness is named file by file; the content is its files' trunks in the order of their paths. It is written after the last of its files, in a load of its own, and found recorded like any other trunk, by its ID. This source trunk is the witness ID in `public.attestation` (`(claim, witness, lineage, games, tokens, score, "position", trust)`), while record-, file-, and voice-level provenance is containment (`LP_SAID_RECORD`, `LP_SAID_CLAIM`, `LP_SAID_HOLDS`, `LP_SAID_VOICE`, and `LP_SAID_DEPENDENCE` vertices under each file's content tree, walked by `laplace_attested` and `laplace_attribution`), replacing the retired `witness` table with nothing lost.

## The stock recipes

Format recipes that belong to no source, which any source's `reads` may name and which `laplace ingest FILE` uses by extension, shebang `interpreter`, or structural content sniffing (`detect_structure_recipe` in `Laplace-Engine/src/ingest/recipe.c` when an extension is absent or unrecognized):

| Recipe | Matches | Reads |
| --- | --- | --- |
| `text` | `*.txt *.md` | UAX #29 codepoint, grapheme, word segment (a separator separates at the word tier, [Types](Types.md#segmentation)), sentence, paragraph, file |
| `markdown` | `*.md *.markdown` | native paragraph/line scanner (`lp_paragraphs`), leaves text |
| `xml` | `*.xml` | `format xml`: compiled `tree-sitter-xml` syntax tree, leaves text |
| `json` | `*.json` | `format json`: compiled `tree-sitter-json` syntax tree; a tokenizer's `tokenizer.json` is read so |
| `jsonl` | `*.jsonl *.ndjson` | native line-delimited record scanner (`lp_records`) parsing each JSON object |
| `tsv` / `csv` | `*.tsv *.tab` / `*.csv` | fast native tabular scanners (`lp_tsv`, `lp_csv_quoted`) |
| `turtle` | `*.ttl *.nt *.n3` | `format turtle`: subject statements, predicate relations, language tags and datatypes |
| `wn-lmf` | | `format xml`: lexical entries, synsets, lexicalizations (`[lemma, language, ILI]`), and highway `ili` nodes |
| `statement` | `*.statement` | runtime witness statements (`laplace witness`): `[subject, relation, object]` (or `[subject, relation]`) with tab-separated `[0, 1]` score, `omit pathname filename`, `strict row` |
| `file` | | OS `statx` file provenance metadata (attached outside content identity) |

Selected clauses from `universal-dependencies/conllu.recipe` (paired with `recipes/formats/conllu.format`, which binds `grammar conllu`, `records sentence`, `columns ... fields ID FORM LEMMA UPOS XPOS FEATS HEAD DEPREL DEPS MISC`, and sub-grammars `kv_pipe`, `ud_relation`, `deps`, `ud_misc`):

```text
name conllu
match *.conllu
format conllu
empty _

surface record row ID FORM separator " " unless MISC.SpaceAfter No verify text spacing
thing row FORM
annotations UPOS upos HEAD DEPREL deprel
dependencies DEPS edge head relation "enhanced dependencies" "empty nodes"
content text FORM LEMMA XPOS FEATS MISC
type UPOS upos
content DEPREL relation
type base deprel node
content subtype
value deprel base
when subtype matches .
dependence DEPREL DerivedCalculation
dependence relation DerivedCalculation
attest DEPREL base of ^
attest relation base of ^/^/^
always

key row ID within record
when HEAD is 0
omit HEAD
always
refer HEAD row

value upos UPOS
value - FEATS
unless_equal XPOS FORM
relation "part of speech" XPOS
relation "lemma" LEMMA
value - DEPREL

attest row UPOS
when UPOS is-not PUNCT
attest row LEMMA XPOS FEATS
relate row DEPREL to HEAD alone
always
```

The CoNLL-U scanner supplies the word rows. `surface` verifies the declared spacing. The `annotations` directive records the analysis independently of lexical content, so the same path can support different sentences. `relate` records the directed lexical claim. Multiword forms retain their component mapping. Ranges and decimal empty nodes do not shift the basic dependency positions. Basic heads form a single-root tree when complete. Duplicate roots, self-links and cycles in known basic heads are errors. A recipe that needs recursive grouping can still use `tree`.

The optional `dependencies FIELD EDGE HEAD RELATION EDGE_AXIS EMPTY_AXIS` directive follows `annotations`. It consumes parsed edges, resolving each head within that sentence. Enhanced positions count syntactic words and empty nodes from one, skipping multiword ranges. Zero identifies the root. The edge axis holds ordered triples of dependent position, full relation and head position. Multiple heads and cycles are allowed here. The empty axis places elided forms at the corresponding positions. Both axes are attested on the sentence. A change confined to an enhanced edge can change its record ID while preserving the sentence and basic analysis.

## Where recipes are checked

`laplace structure LAYOUT FILE` shows a file's tree as a layout parts it. `laplace tree FILE` shows a file's syntax tree as its grammar reads it. `laplace ingest --plan` shows which recipe takes which file; `--claims` prints every claim as text and loads nothing; `--no-load` decomposes and checks recomposition without writing, and says every named part left open and every identifier no list of the highway holds. A recipe that does not load stops its own source and no other.
