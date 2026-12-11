"""The Note model and corpus I/O."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Note:
    id: str
    title: str
    description: str
    text: str
    url: str
    links: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    source: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def write_corpus(notes: list[Note], path: Path) -> None:
    """Write notes as JSONL."""
    path.mkdir(parents=True, exist_ok=True)
    source = notes[0].source if notes else "unknown"
    out = path / f"{source}.jsonl"
    with open(out, "w") as f:
        for note in sorted(notes, key=lambda n: n.id):
            f.write(json.dumps(asdict(note), ensure_ascii=False, sort_keys=True) + "\n")


def read_corpus(path: Path) -> list[Note]:
    """Read all JSONL files in a corpus directory."""
    notes: list[Note] = []
    if not path.exists():
        return notes
    for jsonl in sorted(path.glob("*.jsonl")):
        with open(jsonl) as f:
            for line in f:
                raw = json.loads(line)
                notes.append(Note(**raw))
    return sorted(notes, key=lambda n: n.id)
