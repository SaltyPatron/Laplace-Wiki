# Storage reuse across images and Linux files

A raster model measures how reusable rows and pixel runs change the storage cost of a new image and motivates a Linux filesystem experiment.

This study extends the [storage prototype](Prototype.md) research to the [modular perfcache design](../Sequence/Perfcaches.md). The model counts trajectory payload. It does not run the engine or require a database.

## Decision under investigation

Let each machine choose which deterministic populations to materialize. A Raspberry Pi could preload ASCII and a basic RGB palette. A workstation could map the entire RGB888 population. Both must produce identical IDs, coordinates, ordered paths and reconstructed values for the same canonical input. A profile changes lookup cost and residency. It must never change identity, quantize input silently or constrain what another machine can read.

The hypothesis is that a growing collection amortizes three different costs. A finite vocabulary amortizes constituent construction. Repeated compositions amortize storage across occurrences. Reusing previously computed properties can reduce traversal for questions about known compositions. Measure each independently. Only cache conclusions when their evidence dependencies and invalidation rules are known.

## What the code establishes

- [Tier-0](https://github.com/SaltyPatron/Laplace-Native/blob/6caf37dd057f206450365264d03defa211c8777f/include/laplace/tier0.h) preserves global projection across shard selections. [Local mapping](https://github.com/SaltyPatron/Laplace-Native/blob/6caf37dd057f206450365264d03defa211c8777f/src/codecs/tier0_map.c) exposes codepoint and identity lookup.
- [Image ingestion](https://github.com/SaltyPatron/Laplace-Engine/blob/27269dbdad178daa01da050d691ec8080c2f3795/src/codecs/media_image.c) decodes to four 8-bit channels, composes pixels, then rows and a row tree. [Composition](https://github.com/SaltyPatron/Laplace-Engine/blob/27269dbdad178daa01da050d691ec8080c2f3795/src/core/table.c#L296) reuses IDs and merges adjacent children with matching occurrence fields. Omitting pixel records through a complete pixel ROM is proposed.
- [Packed paths](https://github.com/SaltyPatron/Laplace-Native/blob/6caf37dd057f206450365264d03defa211c8777f/src/geom/path.c) hold exact identity and run information in 32 bytes per vertex. [SQL operators](https://github.com/SaltyPatron/Laplace-postgres/blob/9735ecaa56e9e1c775a0552b0bece2c97bd455e0/sql/laplace.sql.in) support GIN membership and separate realized 4D curves. Search for a known color by ID, then follow parents from rows into images. Compare trajectory shape using actual coordinates. Perceptual color distance needs its own color-space metric.
- [Historical π ingest](https://github.com/SaltyPatron/Laplace/commit/0d9ab6d07f67dcef2db6076cec7a8c27efbea616) and [width repair](https://github.com/SaltyPatron/Laplace/commit/bc45f90084da7179a8ad23f54c1759c52624c162) motivate a long-prefix round trip. Record the first ordered path and repeated references separately. A successful ingest status alone once missed absent physicalities.

## A portability problem to solve first

A machine can compute an ID from an RGBA tuple. A reader holding only that ID cannot directly recover the tuple from a hash. If a workstation drops pixel records and the Pi lacks the relevant shard, an ordinary forward cache miss handler alone cannot reconstruct the image.

Proposed contract: identify the canonical recipe, projection version and required shards in a manifest. Supply reverse lookup by ID for omitted values, or export the missing constituents with the transfer. Verify offline reconstruction after unmapping the originating cache. Charge reverse indexes and transfer data to the measured cost. Distinguish a known pixel with no database row from a missing dependency. Validate exact content on an identity conflict before sharing physical storage.

| Optional population | Slots | 16-byte IDs only |
| --- | ---: | ---: |
| ASCII | 128 | 2 KiB |
| RGB332 | 256 | 4 KiB |
| RGB565 | 65,536 | 1 MiB |
| RGB888, one fixed red value | 65,536 | 1 MiB |
| RGB888 | 16,777,216 | 256 MiB |
| CMYK, 8 bits per channel | 4,294,967,296 | 64 GiB |

RGB565 is 16 bits per pixel. RGB with 16 bits per channel has 2^48 tuples. Preserve original channel order, bit depth, alpha convention and color profile. Define any mapping into canonical RGBA explicitly. The current 8-bit decode cannot establish lossless high-depth or CMYK preservation.

## Executed structural experiment

From the root of [Laplace-Prototype](https://github.com/SaltyPatron/Laplace-Prototype/blob/02732268bb941e5b92c2e5dac51c1dd7bcc25e92/image/laplace_raster.py), run `python3 image/laplace_raster.py` with Python 3. Exact tuples stand in for IDs. The first four images share a store with precomputed pixel roots and have no rows in common. Count 32 bytes per run in each distinct row once, plus 32 bytes per consecutive row run. Each case has 100,000 pixels in 100 rows. The raw RGBA8 comparison is 400,000 bytes.

| Case | Distinct rows | Stored pixel runs | Row runs | Vertex bytes |
| --- | ---: | ---: | ---: | ---: |
| Solid blue | 1 | 1 | 1 | 64 |
| Repeated alternating blue and white row | 1 | 1,000 | 1 | 32,032 |
| One moving white pixel per blue row | 100 | 299 | 100 | 12,768 |
| Seeded random RGB | 100 | 100,000 | 100 | 3,203,200 |

The diagonal uses more distinct rows than the stripes yet costs less because each row has so few runs. Random RGB costs about eight times raw RGBA8 in this model. A complete vocabulary eliminates new pixel definitions while spatial arrangement determines the remaining cost. These results exclude ROMs, headers, indexes, database overhead and compression. They are model outputs, not Linux or Pi benchmarks.

## What prior ingestion buys

Combine 50 solid blue rows with 50 striped rows. Hold the image fixed and vary only the store contents.

| State before ingestion | New rows | New pixel runs | New row runs | Additional vertex bytes |
| --- | ---: | ---: | ---: | ---: |
| Pixel roots only | 2 | 1,001 | 2 | 32,096 |
| Both row definitions present | 0 | 0 | 2 | 64 |
| Same raster already present | 0 | 0 | 0 | 0 |

The first reuse saves 32,032 bytes because both row definitions already exist. The two runs still record their order and repetition. Repeating the raster adds no internal vertices. Linking its root from a new parent can still cost one 32-byte vertex, and each file can have distinct metadata and evidence. The Python model constructs tuples for every input, so these counts say nothing about ingest speed.

## Linux experiment and decision criteria

1. Replay the cases and real photographs on a Pi and workstation with no pixel ROM, a partial palette and an RGB888 cache. Compare IDs, coordinates, reconstructed pixels, peak resident memory, cold and warm latency, database probes and actual allocated bytes. Repeat with caches removed and network disabled.
2. Mount a read-only snapshot through FUSE. Keep an exact byte root for every file alongside decoded semantics. Verify byte-for-byte equality including metadata-bearing PNGs, JPEGs, binaries and archives. Re-encoding pixels can change file bytes. Count every byte retained to guarantee reversibility.
3. Install identical bundled libraries under independent paths, then replace one version. Compare ordinary copies, existing shared libraries, whole-file deduplication and recursive reuse. Preserve inode semantics, permissions, hard links, open handles and snapshot roots. Measure actual shared page-cache residency separately from disk reuse. Test recovery and reachability before enabling reclamation.
4. Plot incremental physical bytes per additional logical byte by ingest order, including indexes, reverse maps and retained history. Measure time to locate every parent of one pixel or library and validate against a full scan. Track exact hits separately from geometric candidates. If gains disappear after full accounting, report the workload boundary.

Prior art for comparison includes [Flatpak and OSTree](https://docs.flatpak.org/en/latest/under-the-hood.html), [composefs](https://github.com/composefs/composefs), [Venti](https://www.usenix.org/legacy/event/fast02/quinlan/quinlan_html/index.html) and [compressed self-indexes](https://doi.org/10.1145/2094072.2094073). The research question concerns their overlap with recursive cross-modal identity, contextual paths and deterministic geometry. Worldwide priority remains unestablished.
