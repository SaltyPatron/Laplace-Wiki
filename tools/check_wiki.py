#!/usr/bin/env python3
"""Check the Laplace-Wiki page catalog and links.

Rules enforced:
  1. Every page is listed in the README.md "## Pages" section, and every
     listed page exists. The list is the page tree: a nested entry is a child
     of the entry above it, indented two spaces per level. A page with
     children is the README.md of a folder, and its children live in that
     folder.
  2. Every README entry's summary matches the page's summary line (the first
     paragraph after the page's title), ignoring the case of the first letter.
  3. Every page has exactly one H1, on its first line.
  4. Every relative link in every Markdown file resolves to a file, and every
     #anchor resolves to a heading in the target file.

Run from anywhere: python3 tools/check_wiki.py
Use --live-sql to compare Reference/SQL.md with the installed laplace extension.
psql uses the normal libpq environment for the server and account.
Exits non-zero and prints each problem when a rule is broken.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Markdown files that are repository mechanics, not documentation pages.
NOT_PAGES = {"README.md", "AGENTS.md", "CLAUDE.md"}
SKIP_DIRS = {".git", ".github", "tools", "node_modules", ".site-src", "site", ".venv"}

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_RE = re.compile(r"<(?:a|img|source)\b[^>]*?\s(?:href|src|srcset)=\"([^\"\s]+)", re.I)
ENTRY_RE = re.compile(r"^( *)- \[([^\]]+)\]\(([^)]+)\) — (.+)$")

# One README.md catalog entry. parent is the parent page's Path, or None at the top.
Entry = namedtuple("Entry", "line title summary parent depth")
FENCE_RE = re.compile(r"^(```|~~~)")


def markdown_files():
    for path in sorted(ROOT.rglob("*.md")):
        rel = path.relative_to(ROOT)
        # Relocated trees retain their original formatting and references.
        if rel.parts[0] == "Repositories" and len(rel.parts) > 2:
            continue
        if not any(part in SKIP_DIRS for part in rel.parts):
            yield rel


def strip_code(text):
    """Drop fenced code blocks and inline code so links inside them are ignored."""
    lines, in_fence = [], False
    for line in text.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            lines.append("")
            continue
        lines.append("" if in_fence else re.sub(r"`[^`]*`", "", line))
    return lines


def slugify(heading):
    """GitHub's heading anchor algorithm."""
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\- ]", "", slug)
    return slug.replace(" ", "-")


def anchors(path):
    seen, result = {}, set()
    for line in strip_code(path.read_text(encoding="utf-8")):
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        base = slugify(m.group(1))
        n = seen.get(base, 0)
        seen[base] = n + 1
        result.add(base if n == 0 else f"{base}-{n}")
    return result


def summary_line(lines):
    """First paragraph after the H1, joined into one line."""
    para = []
    for line in lines[1:]:
        if line.strip():
            if line.startswith("#"):
                break
            para.append(line.strip())
        elif para:
            break
    return " ".join(para)


def same_summary(a, b):
    return a[:1].lower() == b[:1].lower() and a[1:] == b[1:]


def read_catalog(errors=None):
    """The README.md "## Pages" tree: {Path: Entry}, in reading order."""
    def error(msg):
        if errors is not None:
            errors.append(msg)

    readme = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    in_pages, catalog, stack = False, {}, []  # stack: Paths of the open ancestors
    for n, line in enumerate(readme, 1):
        if line.startswith("## "):
            in_pages = line.strip() == "## Pages"
            continue
        if not (in_pages and line.lstrip().startswith("- ")):
            continue
        m = ENTRY_RE.match(line)
        if not m:
            error(f"README.md:{n}: entry is not '- [Title](Page.md) — summary.'")
            continue
        indent, title, target, summary = m.groups()
        depth = len(indent) // 2
        if len(indent) % 2 or depth > len(stack):
            error(f"README.md:{n}: indent entries two spaces per level, one level below their parent")
            continue
        del stack[depth:]
        path = Path(target)
        parent = stack[-1] if stack else None
        if parent is not None:
            if parent.name != "README.md":
                error(f"README.md:{n}: {parent} has child pages, so it must be a folder's README.md")
            elif parent.parent not in path.parents:
                error(f"README.md:{n}: {path} must live in {parent.parent}/, the folder of its parent page")
        if path in catalog:
            error(f"README.md:{n}: {path} is already listed on line {catalog[path].line}")
            continue
        catalog[path] = Entry(n, title, summary, parent, depth)
        stack.append(path)
    return catalog


def children(catalog, parent):
    return [path for path, e in catalog.items() if e.parent == parent]


def local_links(md):
    """Relative links in md: (line, href, file part, anchor, resolved target path)."""
    for n, line in enumerate(strip_code((ROOT / md).read_text(encoding="utf-8")), 1):
        for m in [*LINK_RE.finditer(line), *IMAGE_RE.finditer(line), *HTML_RE.finditer(line)]:
            href = m.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I):
                continue  # external: http, https, mailto, ...
            file_part, _, anchor = href.partition("#")
            target = (ROOT / md.parent / file_part).resolve() if file_part else ROOT / md
            yield n, href, file_part, anchor, target


def installed_signatures():
    """Read only extension-owned routines. Never execute SQL taken from Markdown."""
    query = """
        BEGIN READ ONLY;
        SET LOCAL statement_timeout = '10s';
        SELECT json_build_array(p.proname, pg_get_function_arguments(p.oid),
                                pg_get_function_result(p.oid))
        FROM pg_proc p JOIN pg_depend d ON d.objid = p.oid AND d.classid = 'pg_proc'::regclass
        JOIN pg_extension e ON e.oid = d.refobjid AND d.refclassid = 'pg_extension'::regclass
        WHERE d.deptype = 'e' AND e.extname = 'laplace' AND p.prokind IN ('f','a');
        ROLLBACK;
    """
    rows = subprocess.check_output(
        ["psql", "-XwqAt", "-v", "ON_ERROR_STOP=1", "-d", "laplace", "-c", query],
        text=True, timeout=20,
    )
    signatures = {}
    for row in rows.splitlines():
        name, args, result = json.loads(row)
        args = re.sub(r"(DEFAULT (?:NULL|'{}'))::[a-z0-9_]+(?:\[\])?", r"\1", args)
        parts = args.replace("double precision", "float8").split(", ") if args else []
        inputs = [part for part in parts if not part.startswith("OUT ")]
        outputs = [part[4:] for part in parts if part.startswith("OUT ")]
        if outputs:
            result = result.removesuffix("record") + "(" + ", ".join(outputs) + ")"
        signatures[f"{name}({', '.join(inputs)})"] = result.replace("double precision", "float8")
    if not signatures:
        raise ValueError("no routines found for extension laplace")
    return signatures


def check_sql_reference(text, signatures, errors):
    """Match each documented overload, including defaults and ordered OUT columns."""
    checked = set()
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.startswith("| `laplace_") or "(" not in line.split("|")[1]:
            continue
        location = f"Reference/SQL.md:{line_no}"
        calls, results = line.split("|")[1:3]
        calls = re.findall(r"`([^`]+)`", calls)
        results = re.findall(r"`([^`]+)`", results)
        if not calls or len(results) not in (1, len(calls)):
            errors.append(f"{location}: malformed function or result list")
            continue
        if len(results) == 1:
            results *= len(calls)
        for call, result in zip(calls, results):
            if call in checked:
                errors.append(f"{location}: duplicate signature {call}")
            checked.add(call)
            if call not in signatures:
                errors.append(f"{location}: no installed signature for {call}")
            elif signatures[call] != result:
                errors.append(f"{location}: {call} returns {signatures[call]}, documented {result}")
    if not checked:
        errors.append("Reference/SQL.md: no function signatures found")
    return len(checked)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-sql", action="store_true", help="check signatures via psql -d laplace")
    args = parser.parse_args()
    errors = []
    pages = [p for p in markdown_files() if p.name not in NOT_PAGES or p.parent != Path(".")]

    # Rule 1 and 2: the README catalog.
    catalog = read_catalog(errors)

    for page in pages:
        if page not in catalog:
            errors.append(f"{page}: page is not listed in README.md ## Pages")

    for target, (n, title, summary, *_) in catalog.items():
        path = ROOT / target
        if not path.is_file():
            errors.append(f"README.md:{n}: listed page {target} does not exist")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        if lines and lines[0] != f"# {title}":
            errors.append(f"README.md:{n}: title '{title}' does not match {target} H1 '{lines[0]}'")
        page_summary = summary_line(lines)
        if not same_summary(summary, page_summary):
            errors.append(
                f"README.md:{n}: summary does not match {target}\n"
                f"    README: {summary}\n"
                f"    page:   {page_summary}"
            )

    # Rule 3: one H1, on the first line.
    for page in pages:
        lines = strip_code((ROOT / page).read_text(encoding="utf-8"))
        h1s = [i for i, line in enumerate(lines, 1) if re.match(r"^#\s", line)]
        if not lines or not lines[0].startswith("# "):
            errors.append(f"{page}:1: first line must be the page's '# Title'")
        if len(h1s) > 1:
            errors.append(f"{page}:{h1s[1]}: page has more than one H1")

    # Rule 4: links resolve.
    anchor_cache = {}
    for md in markdown_files():
        for n, href, file_part, anchor, target in local_links(md):
            if not target.exists():
                errors.append(f"{md}:{n}: broken link {href}")
                continue
            if anchor and target.suffix == ".md":
                if target not in anchor_cache:
                    anchor_cache[target] = anchors(target)
                if anchor.lower() not in anchor_cache[target]:
                    errors.append(f"{md}:{n}: no heading for anchor #{anchor} in {file_part or md}")

    if args.live_sql:
        try:
            sql = (ROOT / "Reference/SQL.md").read_text(encoding="utf-8")
            count = check_sql_reference(sql, installed_signatures(), errors)
            print(f"Checked {count} documented SQL signatures against the installed extension.")
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            errors.append(f"Live SQL check failed: {exc}")

    for e in errors:
        print(e)
    if errors:
        print(f"\n{len(errors)} problem(s).")
        return 1
    print(f"OK: {len(pages)} page(s), catalog and links consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
