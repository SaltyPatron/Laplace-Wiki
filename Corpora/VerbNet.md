# VerbNet

VerbNet attests what each class file says of its verb classes and subclasses (`leave-51.2`), class-scoped thematic roles (`[vnclass, role]`) and selectional restrictions, verb members (`grouping` PropBank rolesets, `fn_mapping` FrameNet frames, and `wn` WordNet sense keys), and syntactic-semantic frames.

Two sources in [`recipes/order`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/order) read VerbNet XML class hierarchies via [`classes.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/verbnet/classes.recipe): `verbnet` (VerbNet 3.4) and `verbnet-gl` (VerbNet Generative Lexicon subcategorizations). VerbNet classes and thematic roles populate the highway's `vnclass` (609 classes) and `vnrole` (39 roles, mapped to the `vnrole` 64-bit `bigint` bank: `6` bits at offset `37`, enum, [Types](../Reference/Types.md)), while member mappings supply highway edges ([Hops](Hops.md)).

## Sources

| Source | Witness | Trust class | After | Files | Recipe |
| --- | --- | --- | --- | --- | --- |
| `verbnet` | `VerbNet` source trunk | class `AcademicCurated` | `unicode`, `iso-639` | `*.xml` under `verbnet3.4` | [`classes.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/verbnet/classes.recipe) |
| `verbnet-gl` | `VerbNet Generative Lexicon` source trunk | class `AcademicCurated` | `verbnet` | `vn-gl/*.xml` | [`classes.recipe`](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/verbnet-gl/classes.recipe) (`like verbnet-classes`) |

The class is the witness's trust class, one of those [6. Registries](../Sequence/Registries.md#65-declare-the-trust-classes) declares, and [9. Sources](../Sequence/Sources.md#the-estate-and-why-each-source-is-in-it) gives the class of each source.

## The class file

> [!IMPORTANT]
> **Class-scoped thematic role restrictions (`[vnclass, role]`):** In VerbNet XML, `<THEMROLE type="Theme">` appears inside a specific `<VNCLASS>` or `<VNSUBCLASS>` with selectional restrictions (`<SELRESTRS logic="or"><SELRESTR Value="+" type="animate"/>...`) that apply **only to `Theme` in that class or subclass** (whereas another class restricts `Theme` to `-animate` or `+concrete`). Selectional restrictions **must** attach strictly to the class-scoped role `[vnclass, role]` (e.g., `[[leave-51.2, Theme], +animate]`) via `within`, **never** globally onto bare `Theme` (which would corrupt selectional restrictions across all 609 verb classes).

| Piece | Written as | Laplace reads it as | Attestation | Specification |
| --- | --- | --- | --- | --- |
| `<VNCLASS ID="leave-51.2">` | root element | VerbNet class highway node (`thing VNCLASS ID`, `types vnclass`), keyed both by `leave-51.2` and numeric suffix `51.2` | class subject `leave-51.2` | `vn_schema-3.xsd` |
| `<VNSUBCLASS ID="leave-51.2-1">` | under `SUBCLASSES` | subclass highway node (`thing VNSUBCLASS ID`), inheriting parent features | `[leave-51.2, subclass, leave-51.2-1]` | "VerbNet subclasses inherit features from the top class" |
| `<MEMBER name="abandon" wn="abandon%2:40:00 ..." grouping="abandon.01" fn_mapping="Departing" verbnet_key="abandon#1">` | under `MEMBERS` | verb lemma scoped to its class/subclass (`[leave-51.2, abandon]`); `grouping` → `pbroleset`, `fn_mapping` → `fnframe` (`None` omitted), `wn` sense keys → `[lemma, eng, ILI]` lexicalization via `highway.bin` (`verbnet_key`, `xtag`, `descriptionNumber` omitted as pointers/bookkeeping) | `[leave-51.2, verb member, abandon]`, class-member links from `[leave-51.2, abandon]` to `abandon.01`, `Departing`, and `[abandon, eng, ILI]` | "Contains the list of verbs belonging to a specific class or subclass." |
| `<THEMROLE type="Theme">` with `<SELRESTRS>` / `<SELRESTR Value="+" type="animate"/>` | under `THEMROLES` | thematic role `Theme` (`vnrole` slot) **scoped to its enclosing `VNCLASS`/`VNSUBCLASS`** (`[leave-51.2, Theme]`), with boolean selectional restriction expressions (`+animate`, `logic="or"`) attested strictly of `[vnclass, Theme]` | `[leave-51.2, Theme]` (`vnrole`), `[[leave-51.2, Theme], [+animate]]` (never attached globally to bare `Theme`) | "Selectional restrictions further specify semantic roles ... within each class" (`VerbNet_Guidelines.pdf`) |
| `<FRAME>` (`DESCRIPTION`, `EXAMPLES`, `SYNTAX`, `SEMANTICS`) | under `FRAMES` | syntactic-semantic frame (`thing FRAME .`), holding `primary`/`secondary` phrase patterns, `EXAMPLE` sentences, `SYNTAX` (`NP` → `vnrole`), and `SEMANTICS` (`PRED` value/negation `bool="!"` and grouped typed `ARG` tuples) | `[leave-51.2, syntactic frame, frame]`, `[frame, primary frame name, …]`, `[frame, example sentence, …]`, structured `PRED(ARG...)` semantics | "The syntactic frames in VerbNet provide a description of the different surface realizations…" |
| `xmlns:xsi`, `xsi:noNamespaceSchemaLocation`, `verbnet_key`, `xtag`, `descriptionNumber` | XML schema & internal pointers | omitted (`omit`) | none | XML plumbing and internal cross-references |

## Relations

`classes.recipe` maps `VNSUBCLASS`, `MEMBER`, `FRAME`, `DESCRIPTION.primary`, `DESCRIPTION.secondary`, and `EXAMPLE` onto documented VerbNet relations (`subclass`, `verb member`, `syntactic frame`, `primary frame name`, `example sentence`), registers `vnclass` and `vnrole` slots plus `vnclass`→`ili` and `vnclass`→`fnframe` highway edges, scopes `THEMROLE` and `MEMBER` via `within` (`[vnclass, role]` and `[vnclass, verb]`), keeps each `<SELRESTR Value="+" type="animate"/>` and `<PRED>`/`<ARG>` tuple intact, and resolves `wn` sense keys to `[lemma, eng, ILI]` lexicalization strands.
