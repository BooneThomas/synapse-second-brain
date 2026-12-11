"""Repository source: code repos → notes from READMEs and Python docstrings."""

from __future__ import annotations

import ast
import logging
from fnmatch import fnmatch
from pathlib import Path
from typing import Any

from synapse.notes import Note

logger = logging.getLogger("synapse.sources.repository")

DEFAULT_IGNORE = [
    ".git/**",
    "node_modules/**",
    ".venv/**",
    "venv/**",
    "__pycache__/**",
    "**/__pycache__/**",
    "dist/**",
    "build/**",
    ".tox/**",
    ".mypy_cache/**",
    ".pytest_cache/**",
    "*.egg-info/**",
    ".eggs/**",
]


def _should_ignore(path: Path, base: Path, ignore_globs: list[str]) -> bool:
    rel = str(path.relative_to(base))
    return any(fnmatch(rel, glob) for glob in ignore_globs)


def _extract_module_docstring(py_path: Path) -> str | None:
    """Extract the module-level docstring from a Python file."""
    try:
        source = py_path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source, filename=str(py_path))
    except (SyntaxError, ValueError):
        return None

    docstring = ast.get_docstring(tree)
    if docstring and len(docstring.strip()) > 20:
        return docstring.strip()
    return None


def _extract_class_and_function_docs(py_path: Path) -> list[tuple[str, str]]:
    """Extract docstrings from top-level classes and functions."""
    try:
        source = py_path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source, filename=str(py_path))
    except (SyntaxError, ValueError):
        return []

    docs: list[tuple[str, str]] = []
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            docstring = ast.get_docstring(node)
            if docstring and len(docstring.strip()) > 30:
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                docs.append((f"{kind} {node.name}", docstring.strip()))
    return docs


def ingest_repository(source: Any, cfg: Any) -> list[Note]:
    """Ingest a code repository: READMEs as hubs, Python docstrings as notes."""
    all_notes: list[Note] = []
    ignore_globs = source.ignore_globs if source.ignore_globs else DEFAULT_IGNORE

    for folder_str in source.folders:
        folder = Path(folder_str).expanduser().resolve()
        if not folder.exists():
            logger.warning("folder not found: %s", folder)
            continue

        repo_name = folder.name
        readme_ids: dict[str, str] = {}
        folder_children: dict[str, list[str]] = {}

        # Pass 1: README files as hub notes
        for readme in sorted(folder.rglob("README*")):
            if not readme.is_file():
                continue
            if readme.suffix.lower() not in (".md", ".rst", ".txt", ""):
                continue
            if _should_ignore(readme, folder, ignore_globs):
                continue

            rel = str(readme.relative_to(folder))
            content = readme.read_text(encoding="utf-8", errors="replace")
            if len(content.strip()) < 20:
                continue

            title_line = ""
            for line in content.split("\n"):
                stripped = line.strip()
                if stripped.startswith("# "):
                    title_line = stripped[2:].strip()
                    break

            parent_dir = str(readme.parent.relative_to(folder))
            if parent_dir == ".":
                parent_dir = ""

            note_id = f"repo:{repo_name}/{rel}"
            title = title_line or f"{repo_name}/{parent_dir or 'README'}"

            note = Note(
                id=note_id,
                title=title,
                description=(
                    f"README from {repo_name}/{parent_dir}"
                    if parent_dir
                    else f"Root README of {repo_name}"
                ),
                text=content[:5000],
                url=rel,
                links=[],
                tags=["readme", "hub"],
                source="repository",
                extra={"path": rel, "repo": repo_name, "mtime": readme.stat().st_mtime},
            )
            all_notes.append(note)
            readme_ids[parent_dir] = note_id

            # Track for folder hubs
            if parent_dir:
                parts = Path(parent_dir).parts
                for i in range(len(parts)):
                    parent_key = str(Path(*parts[:i])) if i > 0 else ""
                    folder_children.setdefault(parent_key, []).append(note_id)

        # Pass 2: Python module docstrings
        for py_file in sorted(folder.rglob("*.py")):
            if _should_ignore(py_file, folder, ignore_globs):
                continue

            rel = str(py_file.relative_to(folder))
            module_doc = _extract_module_docstring(py_file)

            if module_doc:
                note_id = f"repo:{repo_name}/{rel}"
                module_name = py_file.stem
                parent_dir = str(py_file.parent.relative_to(folder))

                note = Note(
                    id=note_id,
                    title=f"{module_name} module",
                    description=module_doc[:200],
                    text=module_doc,
                    url=rel,
                    links=[],
                    tags=["python", "module"],
                    source="repository",
                    extra={"path": rel, "repo": repo_name, "mtime": py_file.stat().st_mtime},
                )
                all_notes.append(note)

                parent_key = parent_dir if parent_dir != "." else ""
                folder_children.setdefault(parent_key, []).append(note_id)

            # Top-level class/function docs (only for files with substantial content)
            class_func_docs = _extract_class_and_function_docs(py_file)
            for name, doc in class_func_docs[:10]:
                note_id = f"repo:{repo_name}/{rel}::{name}"
                note = Note(
                    id=note_id,
                    title=f"{name} ({py_file.stem})",
                    description=doc[:200],
                    text=doc,
                    url=rel,
                    links=[],
                    tags=["python", name.split()[0]],
                    source="repository",
                    extra={
                        "path": rel,
                        "repo": repo_name,
                        "symbol": name,
                        "mtime": py_file.stat().st_mtime,
                    },
                )
                all_notes.append(note)

        # Pass 3: Folder hub nodes (optional)
        if source.folder_nodes:
            seen_dirs: set[str] = set()
            for note in all_notes:
                if note.source != "repository":
                    continue
                note_dir = str(Path(note.extra["path"]).parent)
                if note_dir == ".":
                    note_dir = ""
                seen_dirs.add(note_dir)

            for dir_path in sorted(seen_dirs):
                if not dir_path or dir_path in readme_ids:
                    continue

                note_id = f"repo:{repo_name}/{dir_path}/"
                children = folder_children.get(dir_path, [])

                note = Note(
                    id=note_id,
                    title=f"{Path(dir_path).name}/",
                    description=f"Folder in {repo_name}",
                    text=f"Folder {dir_path} containing {len(children)} items",
                    url=dir_path,
                    links=children,
                    tags=["folder", "hub"],
                    source="repository",
                    extra={"path": dir_path, "repo": repo_name, "is_folder": True},
                )
                all_notes.append(note)

        # Link README hubs to their children
        for note in all_notes:
            if "readme" in note.tags and note.source == "repository":
                parent_dir = str(Path(note.extra["path"]).parent)
                if parent_dir == ".":
                    parent_dir = ""
                children = folder_children.get(parent_dir, [])
                note.links = [c for c in children if c != note.id]

    logger.info("repository ingest: %d notes from %d folders", len(all_notes), len(source.folders))
    return all_notes
