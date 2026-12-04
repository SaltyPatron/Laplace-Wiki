# Hops

The lexicons are separate witnesses, and a hop is the curated edge that lets consensus on a claim in one of them pull on a claim in another.

A hop is not a third lexicon. It states that a concept, frame, roleset, sense, or entity named in one resource corresponds to one named in another, joining shared **highway IDs**—content-addressed identifiers (`i46360`, `abandon.01`, `leave-51.2`, `Abandonment`, `va:0001f`, `Q23622`, `eng`) on which every citing witness lands ([Corpora](README.md#page-shape), [30. Conflicts](../Sequence/Conflicts.md) S1, I5). Where a mapping resource cites an edition-local internal pointer (a WordNet 1.6 or 3.0 byte offset, a sense key `abandon%2:40:00::`, a BabelNet ID, or a decomposed FrameBase/WordNet RDF URI), the recipe decomposes that notation, resolves it through `highway.bin` to the target highway node or `[lemma, language, ILI]` lexicalization strand, and records the pointer itself nowhere.

Each resource declares its highway types and crosswalks via `types`, `keyed`, `alias`, and `maps` directives read by `laplace highway` into `highway.bin` ([Types](../Reference/Types.md#perf-caches), [Claims](../Semantics/Claims.md#the-linguistic-super-highway)), while `laplace ingest` records each mapping row as one attested interchange strand under that witness's trust (and precision/confidence score where published) so Highway A* ([20. Forward](../Sequence/Forward.md), [Pull](../Semantics/Pull.md#hop-and-fanout)) can traverse across vocabularies and languages in microseconds.

| Hop | Joins | Highway contract |
| --- | --- | --- |
| [CILI](Wordnets.md) | WordNet synsets across editions/languages and the Collaborative Interlingual Index | `ili` highway nodes (`i46360`) keyed by PWN 3.0, PWN 3.1, and ODWN 1.3 offsets (`ili.recipe`, `ili-map-*.recipe`); sense keys (`index-sense.recipe`) resolve to `[lemma, eng, ILI]` lexicalization strands |
| [SemLink](SemLink.md) | PropBank rolesets, VerbNet classes/roles, FrameNet frames, and WSJ annotated instances | `pbroleset`↔`vnclass` (with argument↔`vnrole` bindings), `vnclass`↔`fnframe`, `vnrole`↔`fnfe` role maps (`other_resources/`), and WSJ instance annotations |
| [Predicate Matrix](Predicate-Matrix.md) | Predicate roles across WordNet/MCR, VerbNet, FrameNet, PropBank, SUMO, and ESO | `ili`↔`vnclass`, `ili`↔`fnframe`, `ili`↔`pbroleset`, `vnclass`↔`fnframe`, `pbroleset`↔`vnclass`, and `pbroleset`↔`fnframe` edges, composing one n-ary interchange strand per row |
| [VerbAtlas](VerbAtlas.md) | BabelNet/WordNet synsets, VerbAtlas frames (`va:0001f`), and PropBank rolesets | `bn:`/`wn:` → `ili` aliases and `ili`↔`vaframe`, `pbroleset`↔`vaframe` edges (`recipes/verbatlas/`) |
| [PropBank](PropBank.md) | Rolesets/roles to VerbNet classes and FrameNet frames | `pbroleset`↔`vnclass` and `pbroleset`↔`fnframe` edges (`frames.recipe`) |
| [VerbNet](VerbNet.md) | Verb classes (`leave-51.2`) and members to WordNet senses, PropBank groupings, and FrameNet frames | `vnclass`↔`ili`, `vnclass`↔`pbroleset`, and `vnclass`↔`fnframe` edges (`classes.recipe`) |
| [FrameNet](FrameNet.md) | Lexical units and frame elements to their parent frames, plus frame-to-frame inheritance | `fnlu`↔`fnframe` and `fnfe`↔`fnframe` edges (`framenet.recipe`) |
| [MapNet](MapNet.md) | FrameNet frames/LUs (`fnframe`, `fnlu`) and WordNet 1.6 synsets | WN 1.6 `(pos, offset)` resolved via WN 1.6→3.0→`ILI` crosswalk onto `ili` (`fnlu`↔`ili`, `fnframe`↔`ili`) |
| [FrameBase](FrameBase.md) | FrameBase microframes/miniframes, FrameNet frames/FEs/LUs, and WordNet 3.0 RDF synsets | Decomposes `framebase.org/frame/<Frame>.<lemma>.<pos>`, `framebase.org/fe/<Frame>.<FE>`, and `wordnet-rdf.../wn30/<offset>-<pos>` URIs onto `fnframe`/`fnfe`/`fnlu` and `ili` |
| [WordFrameNet](WordFrameNet.md) | FrameNet frames (`fnframe`), lemmas, and WordNet 3.0 synset offsets (`WFN` & `XWFN`) | Parses alignment rows and resolves WN 3.0 offsets onto `ili` (`fnframe`↔`ili`, `fnlu`↔`ili`) |
| [Wiktionary](Wiktionary.md) & [ConceptNet](ConceptNet.md) | Lexical entries/senses and commonsense concepts to Wikidata (`Q...`), Wikipedia, and WordNet | Retains Wiktionary `wikidata` QIDs (`Q23622`) and all 9.74M ConceptNet `/r/ExternalURL` links onto shared Wikidata `Q...`, WordNet `ILI`, and DBpedia highway nodes |
| [GeoNames](GeoNames.md) & [Natural Earth](Natural-Earth.md) | Geographic places, sovereign territories, and cartographic features | Cross-braces shared `geonameid` / `GEONAMESID` (Wikidata `P1566`), `WIKIDATAID` (`Q...`), and ISO 3166/639 codes |

`highway.bin` is generated deterministically from `Laplace-Native/manifest/` + `tier0.bin` and fingerprinted on every deployment (`laplace status`).
