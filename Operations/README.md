# Operations

Operations covers what Laplace runs on and how it is built, configured, deployed, and tuned, from bare hardware to loaded, indexed, and measured content.

- [Setup](Setup.md): hardware, storage layout, repositories, and toolchain.
- [Builds](Builds.md): building PostgreSQL, Laplace-Native, and Laplace-postgres.
- [Database](Database.md): the PostgreSQL configuration Laplace needs, and why.
- [Deployment](Deployment.md): from an empty server to benchmarked content.

Measurements quoted on these pages come from [Engine Measurements](../Research/Engine.md), taken on a reference machine: a 6-core Intel Core i7-6850K with 125 GB of RAM, an NVMe drive for the database heap, and SATA SSDs for the write-ahead log and temporary files.

## Workspace and host roles

Laplace is one product across its active repositories. `Laplace-MCP` supersedes
the old `code-search` service; its repository and relocated documentation remain
historical references. `Laplace-Refactor` is a frozen historical archive, not an
active workstream — never edit it or read its files as current instructions.
Preserve invention documents, specifications and research when updating
operational guidance.

HART-DESKTOP is Windows development. Its database can be rebuilt for clean
installation and recovery tests. Check the selected database first. Reuse
unchanged components and recorded inputs when the operation permits it.

HART-SERVER runs Linux staging and the staging CI runners. It also supplies
the production substrate when HART-CLOUD is off. HART-PROD hosts the public
application and its local `laplace-app` database. The API connects separately
to the selected `laplace` substrate. HART-CLOUD provides on-demand Sapphire
Rapids compute and database hosting. Starting the VM, admitting data, changing
the production route and verifying recovery are distinct operations.

From the Operations checkout, `laplace-ops inventory -Json` on Windows or
`laplace-ops inventory --json` on Linux lists local source references, workflow
entries, registered checks and missing checkouts. Dynamic dispatch needs direct
verification. Linux runtime setup, credential refresh and repair use the
declared product checkout's `deploy/linux/runtime` sources.

- Use `laplace-ops cloud acquire -Minutes 30` to request a bounded lease.
  Record its ID. Use `cloud status` for GCP power and `cloud inspect` for the
  installed host. Release that lease with `cloud release -Lease <id>`.
  The idle timer decides when to stop the VM.
- Use `cloud plan` to check the VM's local sources. Use `cloud plan -Snapshot
  cloud/foundation-v1.json` from Laplace-Operations to verify the publisher
  release by generation and SHA-256 on a read-only regional GCS mount. With
  that snapshot, `cloud inspect` runs the installed Engine with `--no-load`.
  Only `cloud ingest` admits sources. Check the resulting witness IDs,
  testimony, lineage, index reads and actual use separately.
- `./laplace.ps1 cloud plan -Published` selects the pinned releases in
  `corpus-v1.tsv` in dependency order. The same selection works with
  `inspect` and `ingest`. Entries marked `-` have no published release.
  The worker verifies manifest digests and object generations and sizes,
  then mounts each dataset read-only in the region. Use
  `python acceptance/corpus_plan.py hart-cloud --published` to check source
  selection independently of database admission. `publisher_fetch.py
  --snapshot <inventory> --reference <root> <dataset>` compares a local
  tree to a full release inventory without downloading its payload.
- The selection in `corpus-v1.tsv` classifies installed recipes, including
  evaluation and local inputs. Use `python acceptance/corpus_plan.py hart-server`
  for a read-only inventory. The plan counts files by recipe and distinguishes
  deliberate omissions from files with no matching recipe. Add `--file-decisions`
  to list the corresponding paths. Missing prerequisites, multiple matching
  roots, held inputs and absent files appear separately. A plan describes
  selection and cannot establish what an installed database has admitted.
  Keep model observations distinct from curated lexicons, private material
  and held-out evaluation inputs.
- Run `python acceptance/corpus_duplicates.py --subtitles --verify-archives`
  to stream both sides of each OPUS ZIP on staging, verify line counts
  and compare uncompressed digests to any extracted copies. This reads
  local members directly without publishing or admitting them. Equal line
  counts alone cannot establish translation quality. Save this output as
  `pairs.json` and the staging plan with `--file-decisions` as `plan.json`.
  Run `python acceptance/corpus_delta.py staging.jsonl --plan plan.json --subtitles pairs.json`
  with the matching staging `corpus_effect.py` observations to count uncovered
  line pairs by archive status. Identical extracted copies, different copies
  and archive-only pairs are counted separately. These counts measure file
  coverage. They cannot establish the number of distinct translations.
  The Engine lists ZIP records chosen for reading as `member` lines. In
  a plan with `--file-decisions`, `member_paths` lists these inputs and
  `omitted_paths` includes archive sides deferred to loose copies.
  `selected_files` already includes each selected member.
  Run `python acceptance/corpus_duplicates.py --check-reader` for the installed
  staging client's ZIP, pair isolation, corruption and byte-progress tests.
  The tests use temporary inputs and request no database publication.
- To check an actual UD and subtitle intersection on HART-DESKTOP, run
  `python acceptance/corpus_intersection.py --desktop --treebank <UD-directory> --deep <file.conllu> --lead <first-side> --partner <second-side> --packaging zip --fixture > proof.json`.
  The test packages an aligned example from the two local files, compares
  testimony with loose input, publishes to an isolated database and drops
  that database on exit. Use `--packaging both` for duplicate coverage and
  `--population <file.conllu>` for additional ranked examples.
  `python acceptance/intersection_readback.py proof.json` checks the five
  positive claims, both translation endpoints and one control against the
  populated desktop database. Add `--host hart-server` for staging. This
  sends content handles only. Missing claims produce a failing exit status
  and a JSON result listing the available testimony.
- Use `python acceptance/corpus_releases.py` for upstream metadata. To acquire a
  new foundation, use `./laplace.ps1 cloud pin -Bucket <bucket> -Snapshot <new.json>`.
  This starts a regional Cloud Build job. It reads publishers into temporary
  storage, uploads original files and verified archive members, and publishes
  the manifest last. The operator sends declarations and receives metadata.
  Reuse the manifest for subsequent runs. Review version changes to ICU, UCD,
  DUCET, the identifier registries and the recipes before admission.
- `python acceptance/ud_audit.py` inspects staging CoNLL-U files.
  `python acceptance/ud_audit.py --snapshot cloud/ud-v2.19.json` checks the
  pinned treebanks on the cloud host. `python acceptance/ud_probes.py`
  compares the installed staging reader with stored evidence. The language
  inventory uses `acceptance/corpus_languages.py` with `parallel`,
  `dictionaries` and `knowledge`, then `summary` with their JSON output files.
  Language counts describe source material. Evaluate comprehension and
  generation with independent prompts.
- On Windows, `laplace-ops test -Check cross-host-determinism` compares
  installed Windows and Linux results. Select `cloud-determinism` to include
  the running VM. `cloud-off-route` matches an API socket on HART-PROD to a
  PostgreSQL session on HART-SERVER with the VM stopped. A routing observation
  alone cannot establish an automatic failover or recovery time.
- `ingest-readback` reads operator run and process data across the three
  application hosts. `transfer-evidence` checks source coverage and read-only
  turns separately from deployment. An attesting source alone does not
  establish that a turn used its role bindings.

Setup owns privileged prerequisites, users, permissions, packages, IIS topology,
service installation and host configuration. The existing setup scripts compare
the declared installation with the host and report missing prerequisites.
`laplace-ops deploy` selects the source state, builds or reuses its qualified
components, updates installed IIS applications, services and endpoints, applies
required migrations, and verifies the installed result. Ordinary redeployment
must not require a new privileged physical-path or account change.

Configured editor MCP clients use the deployed authenticated HTTP endpoints
backed by the single native substrate (`Laplace-Native` + `Laplace-postgres` +
`Laplace-Engine`). Local CLI and stdio modes remain available for explicit local
use and testing; they do not establish that the configured HTTP integration
works. See [Laplace-MCP](../Reference/Laplace-MCP.md) for the MCP surface and
client contract.

## Completion evidence

Committed, pushed, CI-qualified and deployed revisions are distinct states.
Report which exact revision and artifact each check exercised, and verify the
complete requested workflow and its live readback before claiming completion.
Failed, cancelled, skipped, partial or unverifiable checks are not successful
qualification. Optional work that was not requested must not be presented as
executed evidence.

Preserve live clients and shared databases. A cleanup is not authorization to
reset, reseed, download bulk corpora/models over the desktop's metered connection,
or remove historical research. Close issues only against their actual acceptance
criteria; a passing deployment does not complete unrelated architecture work.
