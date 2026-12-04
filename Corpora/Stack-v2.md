# The Stack v2

The Stack v2 is a repository-indexed source-code metadata Parquet corpus carrying Software Heritage `blob_id`, `content_id`, repository, revision, language, and SPDX license index records joined with staged source blobs or local `.git` checkouts.

## Source

BigCode's The Stack v2 ([`bigcode/the-stack-v2`](https://huggingface.co/datasets/bigcode/the-stack-v2)) distributes its public Parquet index separately from raw file bytes stored in the Software Heritage (SWH) archive. Locally staged Parquet shards hold the 26-column metadata and provenance index without inline file content.

A declarative `.recipe` over native C Parquet decoding admits repository, path, language, and SPDX license provenance—and, where target language slices have their SWH blobs or local `.git` repositories staged on disk (never bulk-downloaded over metered `HART-DESKTOP` links), resolves `blob_id`/`content_id` as archive pointers (`key`/`refer`) onto the Tree-sitter AST trunks of the actual UTF-8 source files. Rather than blanket-dropping `is_vendor = true` or `is_generated = true` rows, both flags are preserved as explicit provenance attributes on each file record so vendored libraries and generated code remain queryable and filterable on demand.

## Publisher record format

| Record | Fields in order (26 columns) | Laplace semantics | Specification |
| --- | --- | --- | --- |
| Software Heritage file-index row (`*.parquet`) | `blob_id`, `directory_id`, `path`, `content_id`, `detected_licenses`, `license_type`, `repo_name`, `snapshot_id`, `revision_id`, `branch_name`, `visit_date`, `revision_date`, `committer_date`, `github_id`, `star_events_count`, `fork_events_count`, `gha_license_id`, `gha_event_created_at`, `gha_created_at`, `gha_language`, `src_encoding`, `language`, `is_vendor`, `is_generated`, `length_bytes`, `extension` | When paired with staged file bytes, `blob_id` / `content_id` / `directory_id` / `revision_id` / `snapshot_id` resolve (`key`/`refer`) to the canonical file AST, directory tree, and `.git` revision trunk; `repo_name`, `path`, `language`, `is_vendor`, `is_generated`, commit dates (`revision_date`, `committer_date`), and SPDX `detected_licenses` attest repository provenance (never blanket-dropping vendored or generated files); crawl bookkeeping (`visit_date`, `gha_event_created_at`, `length_bytes`) is packaging metadata (`omit`). Without staged blobs, the Parquet shards hold index metadata only and zero source-code text | [BigCode, The Stack v2 dataset card](https://huggingface.co/datasets/bigcode/the-stack-v2) |
