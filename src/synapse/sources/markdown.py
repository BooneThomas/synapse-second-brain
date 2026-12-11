"""Markdown/Obsidian source: folders of .md files → notes."""

from __future__ import annotations

import logging
import re
from fnmatch import fnmatch
from pathlib import Path
from typing import Any

import yaml

from synapse.notes import Note

logger = logging.getLogger("synapse.sources.markdown")

# Patterns for link extraction
WIKILINK_RE = re.compile(r"\[\[([^\]|#^]+?)(?:[|#^][^\]]*?)?\]\]")
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+\.md(?:#[^)]*)?)\)")
TAG_RE = re.compile(r"(?:^|\s)#([a-zA-Z][a-zA-Z0-9_/-]*)")
FENCED_CODE_RE = re.compile(r"^```[^\n]*\n.*?^```", re.MULTILINE | re.DOTALL)


def _parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    """Parse YAML front matter from Markdown content."""
    if not content.startswith("---"):
        return {}, content

    end = content.find("\n---", 3)
    if end == -1:
        return {}, content

    yaml_str = content[3:end].strip()
    body = content[end + 4 :].strip()

    try:
        fm = yaml.safe_load(yaml_str) or {}
    except yaml.YAMLError:
        fm = {}

    return fm, body


def _extract_title(fm: dict[str, Any], body: str, path: Path) -> str:
    """Extract title from front matter, first H1, or file name."""
    if fm.get("title"):
        return str(fm["title"])

    # First H1
    for line in body.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()

    return path.stem


def _extract_tags(fm: dict[str, Any], body: str) -> list[str]:
    """Extract tags from front matter and inline #tags."""
    tags = set()

    # Front matter tags
    fm_tags = fm.get("tags", [])
    if isinstance(fm_tags, list):
        for t in fm_tags:
            tags.add(str(t).lower())
    elif isinstance(fm_tags, str):
        tags.add(fm_tags.lower())

    # Inline tags
    for match in TAG_RE.finditer(body):
        tags.add(match.group(1).lower())

    return sorted(tags)


def _extract_wikilinks(body: str) -> list[str]:
    """Extract [[wikilink]] targets from body text."""
    return [m.group(1).strip() for m in WIKILINK_RE.finditer(body)]


def _extract_md_links(body: str) -> list[str]:
    """Extract Markdown link targets to .md files."""
    return [m.group(2).split("#")[0] for m in MD_LINK_RE.finditer(body)]


def _should_ignore(path: Path, base: Path, ignore_globs: list[str]) -> bool:
    """Check if a file should be ignored."""
    rel = str(path.relative_to(base))
    return any(fnmatch(rel, glob) for glob in ignore_globs)


def ingest_markdown(source: Any, cfg: Any) -> list[Note]:
    """Ingest Markdown files from configured folders."""
    all_notes: list[Note] = []
    all_files: list[tuple[Path, Path]] = []  # (file_path, base_folder)

    for folder_str in source.folders:
        folder = Path(folder_str).expanduser().resolve()
        if not folder.exists():
            logger.warning("folder not found: %s", folder)
            continue

        for md_file in sorted(folder.rglob("*.md")):
            if _should_ignore(md_file, folder, source.ignore_globs):
                continue
            all_files.append((md_file, folder))

    logger.info("found %d .md files", len(all_files))

    # First pass: build note objects with raw link targets
    notes_by_path: dict[str, Note] = {}
    title_to_id: dict[str, str] = {}
    stem_to_id: dict[str, str] = {}
    alias_to_id: dict[str, str] = {}

    for md_file, base_folder in all_files:
        content = md_file.read_text(encoding="utf-8", errors="replace")
        fm, body = _parse_frontmatter(content)

        title = _extract_title(fm, body, md_file)
        tags = _extract_tags(fm, body)

        body_clean = FENCED_CODE_RE.sub("", body) if source.drop_code_blocks else body

        # Text for embedding
        text = body_clean.strip()

        note_id = f"md:{md_file.relative_to(base_folder)}"
        rel_path = str(md_file.relative_to(base_folder))
        mtime = md_file.stat().st_mtime

        note = Note(
            id=note_id,
            title=title,
            description="",
            text=text,
            url=rel_path,
            links=[],  # resolved later
            tags=tags,
            source="markdown",
            extra={
                "path": rel_path,
                "aliases": fm.get("aliases", []),
                "raw_wikilinks": _extract_wikilinks(body),
                "raw_md_links": _extract_md_links(body),
                "mtime": mtime,
            },
        )

        notes_by_path[rel_path] = note
        title_to_id[title.lower()] = note_id
        stem_to_id[md_file.stem.lower()] = note_id

        for alias in fm.get("aliases", []):
            alias_to_id[str(alias).lower()] = note_id

    # Second pass: resolve links
    all_note_ids = {n.id for n in notes_by_path.values()}
    ghost_links: set[str] = set()

    for note in notes_by_path.values():
        resolved_links: list[str] = []

        # Resolve wikilinks
        for target in note.extra.get("raw_wikilinks", []):
            target_lower = target.lower()
            resolved_id = (
                title_to_id.get(target_lower)
                or stem_to_id.get(target_lower)
                or alias_to_id.get(target_lower)
            )
            if resolved_id and resolved_id != note.id and resolved_id in all_note_ids:
                if resolved_id not in resolved_links:
                    resolved_links.append(resolved_id)
            else:
                ghost_links.add(target)

        # Resolve Markdown links
        for target_path in note.extra.get("raw_md_links", []):
            # Resolve relative to the note's directory
            note_dir = Path(note.extra["path"]).parent
            resolved_path = str((note_dir / target_path).as_posix())
            # Normalize
            resolved_path = str(Path(resolved_path))

            target_note = notes_by_path.get(resolved_path)
            if target_note and target_note.id != note.id and target_note.id not in resolved_links:
                resolved_links.append(target_note.id)

        note.links = resolved_links

        # Clean up extra (don't export raw links)
        note.extra = {
            "path": note.extra["path"],
            "aliases": note.extra.get("aliases", []),
            "mtime": note.extra.get("mtime"),
        }

    all_notes = sorted(notes_by_path.values(), key=lambda n: n.id)

    if ghost_links:
        logger.info("ghost links: %d (%s)", len(ghost_links), ", ".join(sorted(ghost_links)[:5]))

    logger.info("markdown ingest: %d notes, %d ghost links", len(all_notes), len(ghost_links))
    return all_notes
