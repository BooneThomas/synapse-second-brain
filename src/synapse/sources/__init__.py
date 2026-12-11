"""Source registry for Synapse."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from synapse.config import SynapseConfig


def ingest_all(cfg: SynapseConfig) -> dict[str, int]:
    """Run all configured sources and return statistics."""
    from synapse.notes import write_corpus
    from synapse.sources.markdown import ingest_markdown
    from synapse.sources.repository import ingest_repository
    from synapse.sources.wikipedia import ingest_wikipedia

    all_notes = []
    for source in cfg.sources:
        if source.type == "wikipedia":
            notes = ingest_wikipedia(source, cfg)
            all_notes.extend(notes)
        elif source.type == "markdown":
            notes = ingest_markdown(source, cfg)
            all_notes.extend(notes)
        elif source.type == "repository":
            notes = ingest_repository(source, cfg)
            all_notes.extend(notes)

    write_corpus(all_notes, cfg.corpus_path)
    return {"total": len(all_notes)}
