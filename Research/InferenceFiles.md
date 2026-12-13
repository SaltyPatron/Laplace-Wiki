# Self-hosting and inference through the Linux VFS

A Laplace filesystem could use its own recorded relationships to discover how to produce an absent file and retain the successful derivation for future reads.

## The question

Can an ordinary application open an object whose bytes have never been materialized on this machine, even when nobody registered a recipe specifically for that object? The stronger experiment removes both the output and its explicit build instruction. Keep the inputs, examples of related transformations, and a way to check the answer. This is a research proposal. The [raster experiment](StorageReuse.md) measures reuse of known structures only.

## How the system could serve itself

Linux [early userspace](https://docs.kernel.org/filesystems/ramfs-rootfs-initramfs.html) can start a small reader before mounting the main root. Give it an independently readable root manifest, an ID index, exact range reconstruction, and whatever cache records or reverse maps those operations require. Its first useful demonstration would be loading a larger version of its own reader and the PostgreSQL executable from that root.

Keep the first reader available for recovery. The running system can record the next version of its own binaries, recipes, perfcaches and boot manifest. A new manifest can name the previous root. No object needs to contain its own final hash. This allows self-hosting across generations while the content DAG remains acyclic.

The [PostgreSQL data directory](https://www.postgresql.org/docs/current/storage-file-layout.html) and WAL must remain accessible while PostgreSQL is offline. If a page fault inside PostgreSQL needs a query against that same instance, startup in RAM merely postpones the cycle. A first experiment can put the database on an independent volume. To move it onto Laplace itself, the lower layer would also need independent durable writes, ordering, synchronization and crash recovery. Test recovery with SQL and inference unavailable.

## Three kinds of read

| Request | Available evidence | What the caller may receive |
| --- | --- | --- |
| Read a recorded object | Ordered physicality and resolvable constituents | Reconstructed bytes from the pinned version |
| Recover a missing object | Trusted digest of the original bytes, surviving inputs and possible transformations | Only a verified match, otherwise an explicit failure |
| Ask for a new view | An authorized query and a snapshot of evidence | A new versioned result with its own identity and provenance |

A known missing file must remain distinguishable from a path that never existed. Arbitrary pathname probes should retain normal absence semantics. Expose new inferred views through an explicit namespace. Pin the result on open so that two reads at different offsets cannot splice together different answers. Keep authorization on every input and isolate derived caches by access rights.

## A falsifiable experiment

Take the proposed Raspberry Pi profile. A release manifest names a small RGB palette ROM by byte digest and length. The Pi has no copy and no build rule for that specific palette. It has the canonical scalar recipe, the palette declaration, bounded deterministic operations, and evidence relating several other profiles to their ROMs.

1. Withhold the target bytes and target-specific derivation. Exclude indirect copies, cached results and network retrieval. Retain a reference output outside the experiment for comparison.
2. Use relationships from earlier builds to rank candidate operations such as channel order, scalar expansion and record layout. Search only the finite allowed operations. The digest checks a candidate and cannot supply missing information.
3. Compare the resulting length and original-byte digest with the trusted manifest before serving a byte. A matching semantic entity alone would not establish an identical binary representation.
4. Store the successful derivation as a composition of input IDs, operations, versions and parameters. Record its verification separately from independent source evidence. Remove the output again and measure the cost of replaying that composition.
5. Change one required input and remove the original. Reject mismatches. Also test a dependency cycle and a request for a file outside the caller's permissions.

Compare an explicit recipe, exhaustive enumeration of the same candidate space, evidence-guided discovery and cached replay. Measure candidates evaluated, exact recoveries, failures, first-byte latency, CPU cycles and total retained bytes including evidence. If the recipe was already present, the experiment measured replay. If ranking does no better than enumeration, the experiment has not shown a benefit from inference.

A separate query could expose a file listing every installed package that depends on that palette. No previous byte sequence needs recovering. Pin the graph snapshot, retain the supporting paths, and give the generated report its own content root. A later report may use that root as input without counting it as an independent witness.

## Synthesize an executable from requested behavior

A fourth request starts with a desired behavior and no historical file, expected digest or predetermined program. The caller might ask for an offline Raspberry Pi utility that reads a directory of images, reports the exact count of sky-blue pixels per image and emits a CSV sorted by filename. The durable object worth reusing is the relationship between the request, a solution and the evidence that it works.

Resolve context into an explicit contract. For this example count opaque RGBA8 pixels equal to (135, 206, 235, 255), retain repeated occurrences, and compare filenames by byte order. Specify the Pi target ABI and input formats. Keep the input directory a runtime argument so one binary serves many collections.

Laplace could find a decoder, a run counter and a CSV writer through their recorded relationships, then synthesize the missing logic. For Laplace rasters it could count matching pixel runs once per distinct row and weight the count by row multiplicity. For ordinary files it could stream decoded pixels. Both plans must agree on the defined inputs. A second request for another color could reuse the same program with a parameter.

Keep four identities distinct.

| Object | Why retain it |
| --- | --- |
| Behavior contract | Search for compatible solutions even when the wording differs |
| Program composition | Reuse the algorithm or adapt it for a different execution context |
| Target executable | Deliver stable bytes for a given build and platform |
| Evidence | Record which cases passed, failed or remain untested and under which environment |

A content digest identifies the resulting artifact. It cannot establish that the program solves the task. Evaluate candidates in isolation against independent cases. The [raster fixtures](StorageReuse.md) give 100,000 blue pixels for the solid image, 50,000 for stripes and 99,900 for the diagonal. Hold out additional images with transparency, repeated rows and new dimensions. Preserve counterexamples alongside successes.

Make synthesis an explicit operation. Publish the selected artifact under a pinned identity for ordinary filesystem reads. Execution requires separate authorization. A missing dependency during a normal program launch must not implicitly authorize generation or execution.

To test learning, withhold the complete utility. Compare synthesis with and without previously verified subprograms on new tasks. Measure correct solutions within a fixed compute budget, failed candidates, time to first usable artifact and reuse across targets. This experiment remains proposed.

## Prior work and scope

- [Program synthesis](https://www.microsoft.com/en-us/research/publication/program-synthesis/) studies construction from specifications. [DreamCoder](https://arxiv.org/abs/2006.08381) learns reusable program abstractions across tasks.
- [Semantic File Systems](https://web.mit.edu/6.826/archive/S97/13-Gifford-Semantic-file-systems-paper.pdf) exposed queries as virtual directories.
- [Nix derivations](https://nix.dev/manual/nix/2.31/store/derivation/outputs/) describe outputs including fixed content addresses. [Realisation](https://nix.dev/manual/nix/2.25/command-ref/nix-store/realise) can produce missing store objects from supplied derivations.
- [Semantic FUSE design ADR-715](https://aaronsb.github.io/knowledge-graph-system/architecture/user-interfaces/ADR-715-semantic-fuse-filesystem/) proposes rendering concept files from a graph. [llm-fuse](https://github.com/poiesic/llm-fuse) exposes model output through files.

The open question is whether the same substrate can discover a missing derivation, check the output independently and reuse the derivation across later requests. These comparisons establish overlap and leave priority unresolved.
