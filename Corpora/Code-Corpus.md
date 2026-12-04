# Code corpus

The workspace-code source reads the active Laplace repositories with language grammars and extracts declarations through compiled semantic recipes.

## Source

[workspace-code/source](https://github.com/SaltyPatron/Laplace-Engine/blob/main/recipes/workspace-code/source) names one Laplace Workspace corpus trunk and lists the workspace repositories, including `Laplace-Prototype` and historical/archived project trees ([INVENTOR_RECORD](../Repositories/Laplace/docs/INVENTOR_RECORD.md): *"Why would i care about old repos if not to have Laplace learn from it?"*). Hidden configuration and CI directories such as `.github/workflows`, `.gitignore`, and `.editorconfig` are admitted as real project code rather than blanket-skipped (only `.git` object internals are read by the `.git` Merkle DAG reader rather than raw text). When files change or disappear, the updated source reading supersedes the previous one.

## Records

The [language recipes](https://github.com/SaltyPatron/Laplace-Engine/tree/main/recipes/workspace-code) extract C/C++ functions and structures, C# types and members, Python functions/classes, TypeScript declarations, and SQL declarations. Each declaration retains its complete source span beside its name, signature, members, and body where those fields apply. Unselected top-level packaging is retained as source content. Name rules describe declarations rather than turning call-site member names into declared identifiers.

C export annotations and conditional linkage guards, and PostgreSQL extension-script syntax, have explicit grammar productions. Other workspace formats use their registered language grammar or the source's declared text recipe.

## Historical and archived repositories

Historical and older repositories are explicitly in scope alongside active workspace trees so Laplace learns from code evolution, refactoring patterns, and legacy implementations across its full repository estate.
