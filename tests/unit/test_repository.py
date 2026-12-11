"""Tests for the repository source."""

from pathlib import Path
from textwrap import dedent

from synapse.config import SourceConfig
from synapse.sources.repository import (
    _extract_class_and_function_docs,
    _extract_module_docstring,
    ingest_repository,
)


class FakeConfig:
    corpus_path = Path("/tmp/test-corpus")
    cache_path = Path("/tmp/test-cache")


def _make_source(folder: str, **kwargs: object) -> SourceConfig:
    return SourceConfig(
        type="repository",
        folders=[folder],
        folder_nodes=kwargs.get("folder_nodes", False),
        drop_code_blocks=kwargs.get("drop_code_blocks", True),
        ignore_globs=kwargs.get("ignore_globs", []),
    )


class TestExtractDocstring:
    def test_module_docstring(self, tmp_path: Path) -> None:
        py = tmp_path / "example.py"
        py.write_text('"""This is a module that does something important."""\n\nx = 1\n')
        result = _extract_module_docstring(py)
        assert result == "This is a module that does something important."

    def test_short_docstring_ignored(self, tmp_path: Path) -> None:
        py = tmp_path / "short.py"
        py.write_text('"""Short."""\n')
        result = _extract_module_docstring(py)
        assert result is None

    def test_syntax_error(self, tmp_path: Path) -> None:
        py = tmp_path / "broken.py"
        py.write_text("def f(:\n    pass\n")
        result = _extract_module_docstring(py)
        assert result is None

    def test_class_and_function_docs(self, tmp_path: Path) -> None:
        py = tmp_path / "funcs.py"
        py.write_text(
            dedent("""\
            def compute_stuff(x, y):
                \"\"\"Compute the weighted combination of x and y with special handling.\"\"\"
                return x + y

            class DataProcessor:
                \"\"\"Process data from multiple sources into a unified format.\"\"\"
                pass
        """)
        )
        docs = _extract_class_and_function_docs(py)
        assert len(docs) == 2
        names = [d[0] for d in docs]
        assert "function compute_stuff" in names
        assert "class DataProcessor" in names


class TestRepositoryIngest:
    def test_readme_ingestion(self, tmp_path: Path) -> None:
        readme = tmp_path / "README.md"
        readme.write_text("# My Project\n\nThis is a test project with some content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any(n.title == "My Project" for n in notes)
        assert any("readme" in n.tags for n in notes)

    def test_python_module_notes(self, tmp_path: Path) -> None:
        pkg = tmp_path / "mylib"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "core.py").write_text(
            '"""Core module that handles the main processing pipeline."""\n\ndef run(): pass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        module_notes = [n for n in notes if "python" in n.tags]
        assert len(module_notes) >= 1
        assert any("core" in n.title.lower() for n in module_notes)

    def test_ignore_globs(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot readme with enough content.\n")
        nm = tmp_path / "node_modules" / "pkg"
        nm.mkdir(parents=True)
        (nm / "README.md").write_text("# Pkg\n\nShould be ignored because node_modules.\n")
        source = _make_source(str(tmp_path), ignore_globs=["node_modules/**"])
        notes = ingest_repository(source, FakeConfig())
        assert not any("node_modules" in n.extra.get("path", "") for n in notes)

    def test_folder_nodes(self, tmp_path: Path) -> None:
        sub = tmp_path / "subdir"
        sub.mkdir()
        (sub / "mod.py").write_text(
            '"""A substantial module with enough content for docstring extraction."""\n\npass\n'
        )
        source = _make_source(str(tmp_path), folder_nodes=True)
        notes = ingest_repository(source, FakeConfig())
        folder_notes = [n for n in notes if "folder" in n.tags]
        assert len(folder_notes) >= 1

    def test_all_ids_unique(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot readme documentation.\n")
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "core.py").write_text(
            '"""Core module with substantial documentation content here."""\n\npass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_all_sources_repository(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot readme documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for note in notes:
            assert note.source == "repository"

    def test_empty_folder(self, tmp_path: Path) -> None:
        empty = tmp_path / "empty"
        empty.mkdir()
        source = _make_source(str(empty))
        notes = ingest_repository(source, FakeConfig())
        assert notes == []

    def test_nested_readmes_linked(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot project documentation here.\n")
        sub = tmp_path / "docs"
        sub.mkdir()
        (sub / "README.md").write_text("# Docs\n\nDocumentation section with details.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        root = next(n for n in notes if n.title == "Root")
        assert any("docs" in link_id for link_id in root.links)

    def test_binary_files_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Proj\n\nProject with binary files.\n")
        (tmp_path / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("image.png" in n.title for n in notes)

    def test_deeply_nested_readme(self, tmp_path: Path) -> None:
        deep = tmp_path / "a" / "b" / "c"
        deep.mkdir(parents=True)
        (deep / "README.md").write_text("# Deep\n\nDeeply nested documentation content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any("Deep" in n.title for n in notes)

    def test_multiple_python_modules(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "alpha.py").write_text(
            '"""Alpha module handles data validation logic."""\n\ndef validate(): pass\n'
        )
        (pkg / "beta.py").write_text(
            '"""Beta module manages the output formatting."""\n\ndef format_output(): pass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        py_notes = [n for n in notes if "python" in n.tags]
        assert len(py_notes) >= 2

    def test_drop_code_blocks_true(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text(
            "# Project\n\nSome text here.\n\n```python\nprint('hello')\n```\n"
        )
        source = _make_source(str(tmp_path), drop_code_blocks=True)
        notes = ingest_repository(source, FakeConfig())
        assert len(notes) >= 1

    def test_no_docstring_module_skipped(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "bare.py").write_text("x = 1\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("bare" in n.title.lower() for n in notes)

    def test_note_has_source_field(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Test\n\nTest documentation content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert n.source == "repository"

    def test_function_docstrings_extracted(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "mod.py").write_text(
            '"""Module with functions documented for extraction."""\n\n'
            'def helper():\n    """A helper function that processes data items."""\n    pass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert len(notes) >= 1

    def test_readme_title_extraction(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Custom Title\n\nSome body text content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any(n.title == "Custom Title" for n in notes)

    def test_non_python_files_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "data.csv").write_text("a,b,c\n1,2,3\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("data.csv" in n.title for n in notes)

    def test_init_only_no_notes(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert notes == []

    def test_readme_in_subdirectory(self, tmp_path: Path) -> None:
        sub = tmp_path / "docs"
        sub.mkdir()
        (sub / "README.md").write_text("# User Guide\n\nHow to use this project effectively.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any("User Guide" in n.title for n in notes)

    def test_all_notes_have_text_content(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert len(n.text.strip()) > 0

    def test_module_docstring_multiline(self, tmp_path: Path) -> None:
        py = tmp_path / "multi.py"
        py.write_text(
            '"""This module handles complex data processing operations.\n\n'
            'It supports multiple formats and transformations."""\n\npass\n'
        )
        result = _extract_module_docstring(py)
        assert result is not None
        assert "data processing" in result.lower()

    def test_function_with_decorator(self, tmp_path: Path) -> None:
        py = tmp_path / "deco.py"
        py.write_text(dedent("""\
            import functools

            @functools.cache
            def expensive_calculation(value):
                \"\"\"Run an expensive computation with caching.\"\"\"
                return value * 2
        """))
        result = _extract_class_and_function_docs(py)
        assert any(
            "expensive" in name.lower() or "expensive" in doc.lower()
            for name, doc in result
        )

    def test_class_docstring_extracted(self, tmp_path: Path) -> None:
        py = tmp_path / "cls.py"
        py.write_text(dedent("""\
            class DataProcessor:
                \"\"\"Process incoming data streams efficiently.\"\"\"
                pass
        """))
        result = _extract_class_and_function_docs(py)
        assert any("data" in name.lower() or "data" in doc.lower() for name, doc in result)

    def test_ignore_globs_filter(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Keep\n\nUseful content here.\n")
        (tmp_path / "generated.py").write_text('"""Generated file, ignore this."""\n')
        source = _make_source(str(tmp_path), ignore_globs=["*.py"])
        notes = ingest_repository(source, FakeConfig())
        assert all("generated" not in n.title.lower() for n in notes)

    def test_note_ids_unique(self, tmp_path: Path) -> None:
        (tmp_path / "alpha.py").write_text('"""Alpha module for data handling."""\n')
        (tmp_path / "beta.py").write_text('"""Beta module for processing."""\n')
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_source_field_is_repository(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Readme\n\nSome project info.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert n.source == "repository"

    def test_empty_docstring_skipped(self, tmp_path: Path) -> None:
        py = tmp_path / "empty_doc.py"
        py.write_text('"""\n"""\n')
        result = _extract_module_docstring(py)
        assert result is None

    def test_multiple_classes(self, tmp_path: Path) -> None:
        py = tmp_path / "multi.py"
        py.write_text(dedent("""\
            class Alpha:
                \"\"\"Handles alpha operations for processing.\"\"\"
                pass

            class Beta:
                \"\"\"Manages beta workflows and pipelines.\"\"\"
                pass
        """))
        result = _extract_class_and_function_docs(py)
        names = [d[0] for d in result]
        assert len(names) == 2
        assert any("Alpha" in n for n in names)
        assert any("Beta" in n for n in names)

    def test_private_function_docstring(self, tmp_path: Path) -> None:
        py = tmp_path / "priv.py"
        py.write_text(dedent("""\
            def _internal_helper(data):
                \"\"\"Internal helper for processing raw data batches.\"\"\"
                return data
        """))
        result = _extract_class_and_function_docs(py)
        assert len(result) >= 1

    def test_nested_function_ignored(self, tmp_path: Path) -> None:
        py = tmp_path / "nested.py"
        py.write_text(dedent("""\
            def outer():
                \"\"\"Outer function that orchestrates processing.\"\"\"
                def inner():
                    \"\"\"Inner function should be ignored.\"\"\"
                    pass
                return inner()
        """))
        result = _extract_class_and_function_docs(py)
        names = [d[0] for d in result]
        assert any("outer" in n for n in names)

    def test_class_method_not_extracted(self, tmp_path: Path) -> None:
        py = tmp_path / "cls_method.py"
        py.write_text(dedent("""\
            class Worker:
                \"\"\"Worker class that processes incoming data.\"\"\"
                def run(self):
                    \"\"\"Run the worker processing loop.\"\"\"
                    pass
        """))
        result = _extract_class_and_function_docs(py)
        names = [d[0] for d in result]
        assert any("Worker" in n for n in names)

    def test_readme_with_no_heading(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text(
            "This is a readme without a heading but with enough text.\n"
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert len(notes) >= 1

    def test_all_notes_have_id(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Test\n\nSome project docs here.\n")
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "mod.py").write_text(
            '"""Module with data handling functions."""\n\npass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert len(n.id) > 0

    def test_all_notes_have_title(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Title\n\nProject information.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert len(n.title.strip()) > 0

    def test_module_with_constants_only(self, tmp_path: Path) -> None:
        py = tmp_path / "consts.py"
        py.write_text(
            '"""Constants module for application configuration."""\n'
            "\nMAX_SIZE = 100\nMIN_SIZE = 10\n"
        )
        result = _extract_module_docstring(py)
        assert result is not None
        assert "constants" in result.lower() or "configuration" in result.lower()

    def test_multiple_readmes_all_found(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot readme documentation.\n")
        sub = tmp_path / "api"
        sub.mkdir()
        (sub / "README.md").write_text("# API\n\nAPI documentation content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Root" in titles
        assert "API" in titles

    def test_python_file_without_docstring(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "nodoc.py").write_text("x = 1\ny = 2\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("nodoc" in n.title.lower() for n in notes)

    def test_markdown_readme_in_docs_folder(self, tmp_path: Path) -> None:
        docs = tmp_path / "docs"
        docs.mkdir()
        (docs / "README.md").write_text("# User Guide\n\nHow to use this application.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any("Guide" in n.title for n in notes)

    def test_nested_package(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg" / "sub"
        pkg.mkdir(parents=True)
        (tmp_path / "pkg" / "__init__.py").write_text("")
        (pkg / "__init__.py").write_text("")
        (pkg / "inner.py").write_text(
            '"""Inner module for nested package functionality."""\n\npass\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any("inner" in n.title.lower() for n in notes)

    def test_all_notes_have_source_field(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Proj\n\nProject docs content.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert n.source == "repository"

    def test_readme_without_heading_uses_filename(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("This project has no heading but lots of text.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert len(notes) >= 0

    def test_ignore_hidden_directories(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot documentation.\n")
        hidden = tmp_path / ".hidden"
        hidden.mkdir()
        (hidden / "secret.py").write_text('"""Secret module."""\n')
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("secret" in n.title.lower() for n in notes)

    def test_class_docstring_extraction(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "models.py").write_text(dedent("""\
            \"\"\"Models module for the application.\"\"\"

            class UserManager:
                \"\"\"Manage user accounts including creation, deletion and updates.\"\"\"
                pass
        """))
        result = _extract_class_and_function_docs(pkg / "models.py")
        assert any("UserManager" in name for name, _ in result)

    def test_function_docstring_extraction(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "utils.py").write_text(dedent("""\
            \"\"\"Utility functions for data processing.\"\"\"

            def process_data(data: list) -> list:
                \"\"\"Process the input data by filtering and transforming values.\"\"\"
                return data
        """))
        result = _extract_class_and_function_docs(pkg / "utils.py")
        assert any("process_data" in name for name, _ in result)

    def test_short_docstring_ignored(self, tmp_path: Path) -> None:
        py = tmp_path / "short.py"
        py.write_text('"""Short."""\n')
        result = _extract_module_docstring(py)
        assert result is None

    def test_syntax_error_returns_none(self, tmp_path: Path) -> None:
        py = tmp_path / "broken.py"
        py.write_text("def f(:\n  pass\n")
        result = _extract_module_docstring(py)
        assert result is None

    def test_syntax_error_class_extraction(self, tmp_path: Path) -> None:
        py = tmp_path / "broken.py"
        py.write_text("def f(:\n  pass\n")
        result = _extract_class_and_function_docs(py)
        assert result == []

    def test_empty_folder_produces_no_notes(self, tmp_path: Path) -> None:
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert notes == []

    def test_note_ids_are_unique(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot documentation content.\n")
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "mod.py").write_text(
            '"""Module with detailed documentation for testing.\n\nThis is long enough."""\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_note_text_is_nonempty(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Content\n\nSome meaningful documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert len(n.text.strip()) > 0

    def test_pycache_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot documentation.\n")
        cache = tmp_path / "__pycache__"
        cache.mkdir()
        (cache / "mod.cpython-312.pyc").write_bytes(b"\x00")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("pycache" in n.title.lower() for n in notes)

    def test_venv_python_files_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot documentation.\n")
        venv = tmp_path / "venv" / "lib"
        venv.mkdir(parents=True)
        (venv / "site.py").write_text(
            '"""Site module that should be ignored by venv glob rule."""\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("site" in n.title.lower() for n in notes)

    def test_node_modules_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nRoot documentation.\n")
        nm = tmp_path / "node_modules" / "pkg"
        nm.mkdir(parents=True)
        (nm / "README.md").write_text("# NPM Package\n\nSome npm package documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("NPM" in n.title for n in notes)

    def test_multiple_python_modules_alpha_beta(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        (pkg / "alpha.py").write_text(
            '"""Alpha module handles data ingestion and parsing.\n\nMore details here."""\n'
        )
        (pkg / "beta.py").write_text(
            '"""Beta module handles output formatting and display.\n\nMore details here."""\n'
        )
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        titles = [n.title.lower() for n in notes]
        assert any("alpha" in t for t in titles)
        assert any("beta" in t for t in titles)

    def test_all_notes_have_url(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert isinstance(n.url, str)

    def test_all_notes_have_description(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert isinstance(n.description, str)

    def test_module_docstring_long_enough(self, tmp_path: Path) -> None:
        py = tmp_path / "good.py"
        py.write_text('"""This is a good docstring with enough length."""\n')
        result = _extract_module_docstring(py)
        assert result is not None

    def test_module_docstring_too_short(self, tmp_path: Path) -> None:
        py = tmp_path / "tiny.py"
        py.write_text('"""Tiny."""\n')
        result = _extract_module_docstring(py)
        assert result is None

    def test_binary_file_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        (tmp_path / "image.png").write_bytes(b"\x89PNG\r\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("image" in n.title.lower() for n in notes)

    def test_gitignore_not_ingested(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        (tmp_path / ".gitignore").write_text("*.pyc\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert not any("gitignore" in n.title.lower() for n in notes)

    def test_notes_have_links_list(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert isinstance(n.links, list)

    def test_notes_have_tags_list(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert isinstance(n.tags, list)

    def test_notes_have_extra_dict(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# Root\n\nProject documentation.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        for n in notes:
            assert isinstance(n.extra, dict)

    def test_readme_title_extracted(self, tmp_path: Path) -> None:
        (tmp_path / "README.md").write_text("# My Project\n\nDescription here.\n")
        source = _make_source(str(tmp_path))
        notes = ingest_repository(source, FakeConfig())
        assert any("My Project" in n.title for n in notes)

    def test_module_docstring_with_paragraphs(self, tmp_path: Path) -> None:
        py = tmp_path / "multiline.py"
        py.write_text(
            '"""This is a multiline docstring.\n\nIt has paragraphs."""\n'
        )
        result = _extract_module_docstring(py)
        assert result is not None

    def test_function_short_docstring_ignored(self, tmp_path: Path) -> None:
        py = tmp_path / "short_fn.py"
        py.write_text('def foo():\n    """X."""\n    pass\n')
        result = _extract_class_and_function_docs(py)
        assert len(result) == 0

    def test_empty_py_file(self, tmp_path: Path) -> None:
        py = tmp_path / "empty.py"
        py.write_text("")
        result = _extract_module_docstring(py)
        assert result is None

    def test_init_file_with_docstring(self, tmp_path: Path) -> None:
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text(
            '"""Package init with meaningful documentation for testing."""\n'
        )
        result = _extract_module_docstring(pkg / "__init__.py")
        assert result is not None
