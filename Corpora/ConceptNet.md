# ConceptNet

ConceptNet 5.7 attests commonsense relation edges scored by assertion `weight`, decomposing concept URIs into `[lemma, language, pos, qualifier]` terms, preserving `Relations.md` relation definitions and `ExternalURL` crosswalks to Wikidata, WordNet, DBpedia, and Wiktionary, and omitting edge packaging bookkeeping.

The source is ConceptNet 5.7's assertions dump (`assertions.csv`), accompanied by ConceptNet's relation inventory (`Relations.md`) and URI specifications ([Downloads](https://github.com/commonsense/conceptnet5/wiki/Downloads), [Edges](https://github.com/commonsense/conceptnet5/wiki/Edges), [URI hierarchy](https://github.com/commonsense/conceptnet5/wiki/URI-hierarchy), [Relations](https://github.com/commonsense/conceptnet5/wiki/Relations)).

## Sources

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `conceptnet` | `ConceptNet` source trunk | class `UserCuratedResource` | `unicode`, `iso-639`, `wiktionary` | `assertions.csv` (`conceptnet-assertions-5.7.0.csv`), `Relations.md` | [`assertions.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/conceptnet/assertions.recipe), [`relations.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/conceptnet/relations.recipe) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

ConceptNet's `concept_uri` sub-grammar decomposes `/c/<lang>/<lemma>[/<pos>[/<qualifier>]]` paths (`part start grammar concept_uri`, `part end grammar concept_uri`): underscores in `<lemma>` decode to spaces (`/c/en/ice_cream/n` → `ice cream`), `<lang>` resolves onto its ISO 639 highway node (`type lexicalization.language language`), and `<pos>` crosswalks through `wordnet-pos` onto `upos` while retaining satellite categories such as `s` (`type pos.category upos crosswalk wordnet-pos`).

## The assertions (`assertions.csv`)

Each tab-separated line has five fields (`uri`, `rel`, `start`, `end`, `json`). `ConceptNet` is the single corpus witness trunk; `contributor` entries inside `json.sources` are participant qualifiers (`itself edge with json/sources/contributor`), never separate witnesses ([30. Conflicts](../Sequence/Conflicts.md) I3).

Three Recording Law rules govern edge weights, upstream lineage, and external crosswalks:

- **Positive edge `weight` maps strictly into the positive half `(0.5, 1.0]`**: ConceptNet documents `weight` as *"the strength with which this edge expresses this assertion. A typical weight is 1, but weights can be higher or lower. All weights are positive."* Because every positive ConceptNet edge is an affirmative assertion (never a draw or a loss), mapping typical `weight = 1.0` to `0.5` (a draw) and `weight < 1.0` to `< 0.5` (a LOSS) distorts standing. Instead, positive `json/weight` maps monotonically onto `(0.5, 1.0]` (e.g., `0.5 + 0.5 * w / (w + 1.0)` so `w = 1.0` → `0.75` and stronger corroboration approaches `1.0`), while explicit negation is carried by ConceptNet's negative relations (`NotDesires`, `NotCapableOf`, `NotHasProperty`, `NotUsedFor`, `Antonym`, `DistinctFrom`).
- **Preserve `json.dataset` for upstream lineage deduplication**: ConceptNet aggregates assertions from `/d/wordnet/3.1`, `/d/wiktionary/en`, `/d/dbpedia/en`, `/d/conceptnet/4/en`, `/d/verbosity`, `/d/jmdict`, and `/d/globalmind`. Preserving `json.dataset` maps imported edges onto their causal upstream `lineage` (`WordNet`, `Wiktionary`, `DBpedia`, etc.) so assertions already attested directly by WordNet or Wiktionary do not double-count as independent witnesses.
- **Admit all 9.74M `/r/ExternalURL` crosswalks onto shared highway nodes**: ConceptNet's `/r/ExternalURL` rows (28.6% of ConceptNet) link `/c/<lang>/<term>/<pos>` nodes directly to Wikidata QIDs (`http://wikidata.dbpedia.org/resource/Q...`), Princeton/RDF WordNet synsets (`http://wordnet-rdf.princeton.edu/wn31/...`), DBpedia, OpenCyc, and Wiktionary URLs. Parsed by dedicated external-URI sub-grammars rather than naive `/` splitting, every `/r/ExternalURL` row bridges ConceptNet concepts onto shared `Q...` and `ILI` highway nodes—never filtered out or skipped.

| Piece | Written as | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- | --- |
| `start`, `end` | `/c/en/dog`, `/c/en/ice_cream/n/wn/food` | decomposed by `concept_uri` into `[lemma, language, pos, qualifier]` (`ice cream`, `en`, `n` → `NOUN`, qualifier) | subject and object of the assertion `[start, rel, end]` | [URI hierarchy](https://github.com/commonsense/conceptnet5/wiki/URI-hierarchy) |
| `rel` | `/r/IsA`, `/r/CapableOf`, ... | ConceptNet relation (`rel/2`: `IsA`, `CapableOf`, ...) | predicate of `[start, IsA, end]` | "The relation expressed by the edge" |
| `rel` `/r/ExternalURL` | `/r/ExternalURL` with Wikidata, WordNet, DBpedia, OpenCyc, or Wiktionary target URL | external-URI sub-grammar extracts Wikidata QID (`Q...`), WordNet synset → `ILI`, or canonical external identifier | `[concept, ExternalURL, Q... / ILI / resource_id]` crosswalk strand (all 9.74M rows admitted, never skipped) | "ExternalURL: Points to a URL outside of ConceptNet" |
| `weight` in `json` | `"weight": 1.0` / `2.828` / `0.25` | positive attestation strength monotonically mapped onto `(0.5, 1.0]` (`0.5 + 0.5 * w / (w + 1.0)`) | scored positive outcome on `[start, rel, end]` (never mapping `weight = 1.0` to draw `0.5` or `weight < 1.0` to LOSS) | "weight: the strength with which this edge expresses this assertion" |
| `dataset` in `json` | `"/d/wordnet/3.1"`, `"/d/wiktionary/en"`, `"/d/conceptnet/4/en"` | upstream causal dataset provenance preserved for `lineage` deduplication | maps imported edges to upstream `WordNet`/`Wiktionary`/`DBpedia` lineage rather than omitting `dataset` | "The dataset that this assertion came from" |
| `sources[].contributor` in `json` | `"/s/contributor/omcs/..."` | participant content qualifying the assertion (`itself edge with json/sources/contributor`) | contributor provenance under the single `ConceptNet` trunk | "sources that, when combined, say that this assertion should be true" |
| `surfaceText` in `json` | natural-language prompt template, or `null` | attested on the edge (`relation "the original natural language text" json.surfaceText`); `surfaceStart`/`surfaceEnd` omitted | `[edge, the original natural language text, text]` | "The original natural language text that expressed this statement" |
| `uri`, `license`, `process`, `activity` | assertion path and build packaging | bookkeeping (`omit`) | none | redundant edge path and build metadata |

## The relations page (`Relations.md`)

`relations.recipe` reads the `Relations in ConceptNet 5` Markdown table, attesting each relation's prose definition and canonical examples (`[IsA, Description, …]`, `[IsA, Examples, …]`).

## Relations

`assertions.recipe` decomposes `/c/...` URIs with `concept_uri` and `wordnet-pos` → `upos` crosswalks, scores positive edges strictly in `(0.5, 1.0]`, preserves `json.dataset` for upstream lineage deduplication, keeps contributors as participant qualifiers, maps `surfaceText` to its documented semantic relation, and parses `/r/ExternalURL` rows through external-URI sub-grammars onto Wikidata QIDs and WordNet `ILI` nodes.
