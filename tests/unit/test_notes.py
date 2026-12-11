"""Tests for the Note model and corpus I/O."""

from pathlib import Path

from synapse.notes import Note, read_corpus, write_corpus


def test_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(
            id="test:1",
            title="First Note",
            description="A test note",
            text="This is some text.",
            url="https://example.com/1",
            links=["test:2"],
            tags=["test"],
            source="test",
        ),
        Note(
            id="test:2",
            title="Second Note",
            description="Another test note",
            text="More text here.",
            url="https://example.com/2",
            links=[],
            tags=["test"],
            source="test",
        ),
    ]

    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")

    assert len(loaded) == 2
    assert loaded[0].id == "test:1"
    assert loaded[0].title == "First Note"
    assert loaded[0].links == ["test:2"]
    assert loaded[1].id == "test:2"


def test_empty_corpus(tmp_path: Path) -> None:
    loaded = read_corpus(tmp_path / "nonexistent")
    assert loaded == []


def test_sorted_output(tmp_path: Path) -> None:
    notes = [
        Note(id="b", title="B", description="", text="b", url="b", source="test"),
        Note(id="a", title="A", description="", text="a", url="a", source="test"),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].id == "a"
    assert loaded[1].id == "b"
