# ADR-013: Repository Preset Source

**Status:** Accepted (Phase X3). Proposed by the builder; owner review pending.

## Context

Synapse supports Markdown notes (Obsidian-style vaults) and Wikipedia as sources. Code
repositories are a natural third source: developers keep knowledge in README files, docstrings,
and folder structure. A repository preset should turn a code project into a knowledge graph
with minimal configuration.

## Options Considered

1. **Reuse Markdown source with extra globs:** treat .py files as Markdown, strip code.
   - Pro: no new code.
   - Con: loses Python-specific structure (docstrings, class/function hierarchy).

2. **Dedicated repository source:** parse READMEs as hub notes, extract Python module/class/
   function docstrings via `ast`, create optional folder hub nodes.
   - Pro: preserves code structure, meaningful titles ("class DataProcessor"), ignores build
     folders by default.
   - Con: more code; currently Python-only for docstrings.

3. **Language Server Protocol integration:** extract symbols from any language.
   - Pro: language-agnostic.
   - Con: heavy dependency, complex setup, overkill for the current scope.

## Decision

Option 2: a `repository` source type with README hubs, Python docstring extraction, and
optional folder hub nodes. Build-folder ignore globs are built in.

## Consequences

- **Positive:** any Python project can be visualized with a 5-line config.
- **Negative:** only Python docstrings; other languages only get READMEs.
- **Extension path:** add `_extract_jsdoc`, `_extract_rust_doc`, etc. for other languages.

## When I Would Choose Differently

If the target audience primarily uses non-Python languages, option 3 (LSP) would be worth the
complexity. For a Python-first project like this one, AST parsing is simpler and faster.
