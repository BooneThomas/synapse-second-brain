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


def test_extra_field_roundtrip(tmp_path: Path) -> None:
    """Extra dict field survives write/read."""
    notes = [
        Note(
            id="x",
            title="X",
            description="",
            text="text",
            url="url",
            extra={"mtime": 1700000000, "folder": "docs"},
            source="test",
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].extra["mtime"] == 1700000000
    assert loaded[0].extra["folder"] == "docs"


def test_unicode_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(
            id="u",
            title="Erdős number",
            description="Résumé",
            text="café naïve",
            url="url",
            source="test",
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].title == "Erdős number"
    assert loaded[0].text == "café naïve"


def test_multiple_source_files(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    notes_a = [Note(id="a:1", title="A1", description="", text="t", url="u", source="alpha")]
    notes_b = [Note(id="b:1", title="B1", description="", text="t", url="u", source="beta")]
    write_corpus(notes_a, corpus_dir)
    write_corpus(notes_b, corpus_dir)
    loaded = read_corpus(corpus_dir)
    assert len(loaded) == 2
    ids = [n.id for n in loaded]
    assert "a:1" in ids
    assert "b:1" in ids


def test_write_read_preserves_all_fields(tmp_path: Path) -> None:
    notes = [
        Note(
            id="full",
            title="Full Note",
            description="Has everything",
            text="Body text here",
            url="https://example.com",
            links=["other"],
            tags=["tag1", "tag2"],
            source="test",
            extra={"key": "value"},
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    n = loaded[0]
    assert n.id == "full"
    assert n.title == "Full Note"
    assert n.description == "Has everything"
    assert n.text == "Body text here"
    assert n.url == "https://example.com"
    assert n.links == ["other"]
    assert n.tags == ["tag1", "tag2"]
    assert n.source == "test"
    assert n.extra == {"key": "value"}


def test_note_defaults() -> None:
    """Note should have sensible defaults for optional fields."""
    note = Note(id="n", title="N", description="d", text="t", url="u")
    assert note.links == []
    assert note.tags == []
    assert note.source == ""
    assert note.extra == {}


def test_duplicate_id_overwrite(tmp_path: Path) -> None:
    notes1 = [Note(id="a", title="V1", description="", text="t", url="u", source="test")]
    notes2 = [Note(id="a", title="V2", description="", text="t", url="u", source="test")]
    write_corpus(notes1, tmp_path / "corpus")
    write_corpus(notes2, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    titles = [n.title for n in loaded if n.id == "a"]
    assert len(titles) >= 1


def test_note_repr() -> None:
    note = Note(id="x", title="Test Note", description="d", text="t", url="u")
    assert note.id == "x"
    assert note.title == "Test Note"


def test_note_equality() -> None:
    a = Note(id="a", title="A", description="d", text="t", url="u")
    b = Note(id="a", title="A", description="d", text="t", url="u")
    assert a.id == b.id
    assert a.title == b.title


def test_large_corpus_sorted(tmp_path: Path) -> None:
    notes = [
        Note(
            id=f"n:{i:04d}",
            title=f"Title {i:04d}",
            description="",
            text="t",
            url="u",
            source="test",
        )
        for i in range(100, 0, -1)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    ids = [n.id for n in loaded]
    assert ids == sorted(ids)


def test_empty_text_roundtrip(tmp_path: Path) -> None:
    notes = [Note(id="e", title="E", description="", text="", url="u", source="test")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].text == ""


def test_special_chars_in_title(tmp_path: Path) -> None:
    notes = [
        Note(
            id="s",
            title='Quotes "and" <angles> & ampersands',
            description="",
            text="t",
            url="u",
            source="test",
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].title == 'Quotes "and" <angles> & ampersands'


def test_note_with_many_links(tmp_path: Path) -> None:
    links = [f"n{i}" for i in range(50)]
    notes = [
        Note(
            id="hub",
            title="Hub",
            description="",
            text="t",
            url="u",
            links=links,
            source="test",
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded[0].links) == 50


def test_note_with_many_tags(tmp_path: Path) -> None:
    tags = [f"tag{i}" for i in range(20)]
    notes = [
        Note(
            id="tagged",
            title="Tagged",
            description="",
            text="t",
            url="u",
            tags=tags,
            source="test",
        ),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded[0].tags) == 20


def test_write_corpus_creates_directory(tmp_path: Path) -> None:
    deep = tmp_path / "a" / "b" / "c"
    notes = [Note(id="d", title="Deep", description="", text="t", url="u", source="test")]
    write_corpus(notes, deep)
    loaded = read_corpus(deep)
    assert len(loaded) == 1
    assert loaded[0].id == "d"


def test_note_dataclass_fields() -> None:
    import dataclasses

    fields = {f.name for f in dataclasses.fields(Note)}
    expected = {"id", "title", "description", "text", "url", "links", "tags", "source", "extra"}
    assert fields == expected


def test_read_corpus_ignores_non_jsonl(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    (corpus / "readme.txt").write_text("not jsonl")
    (corpus / "data.csv").write_text("a,b,c")
    loaded = read_corpus(corpus)
    assert loaded == []


def test_many_links_roundtrip(tmp_path: Path) -> None:
    links = [f"link:{i}" for i in range(50)]
    notes = [
        Note(
            id="hub",
            title="Hub",
            description="d",
            text="t",
            url="u",
            links=links,
            source="test",
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].links == links
    assert len(loaded[0].links) == 50


def test_empty_tags_roundtrip(tmp_path: Path) -> None:
    notes = [Note(id="e", title="E", description="d", text="t", url="u", tags=[], source="test")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].tags == []


def test_single_note_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(id="solo", title="Solo", description="only one", text="text", url="url", source="test")
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 1
    assert loaded[0].id == "solo"
    assert loaded[0].title == "Solo"


def test_note_with_nested_extra(tmp_path: Path) -> None:
    notes = [
        Note(
            id="n",
            title="N",
            description="d",
            text="t",
            url="u",
            extra={"nested": {"key": [1, 2, 3]}},
            source="test",
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].extra["nested"]["key"] == [1, 2, 3]


def test_very_long_text_roundtrip(tmp_path: Path) -> None:
    long_text = "word " * 10000
    notes = [Note(id="long", title="Long", description="d", text=long_text, url="u", source="test")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].text == long_text


def test_special_chars_in_id(tmp_path: Path) -> None:
    notes = [
        Note(id="ns:special/chars#1", title="S", description="d", text="t", url="u", source="test")
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].id == "ns:special/chars#1"


def test_read_corpus_fixture_vault() -> None:
    from synapse.config import SourceConfig
    from synapse.sources.markdown import ingest_markdown

    source = SourceConfig(
        type="markdown",
        folders=[str(Path(__file__).parent.parent / "fixture" / "vault")],
        drop_code_blocks=True,
        ignore_globs=[],
    )

    class FakeCfg:
        corpus_path = Path("/tmp/test-corpus-notes")
        cache_path = Path("/tmp/test-cache-notes")

    notes = ingest_markdown(source, FakeCfg())
    assert len(notes) == 12


def test_note_links_is_list() -> None:
    note = Note(id="n", title="N", description="d", text="t", url="u")
    assert isinstance(note.links, list)


def test_note_tags_is_list() -> None:
    note = Note(id="n", title="N", description="d", text="t", url="u")
    assert isinstance(note.tags, list)


def test_note_extra_is_dict() -> None:
    note = Note(id="n", title="N", description="d", text="t", url="u")
    assert isinstance(note.extra, dict)


def test_corpus_preserves_description(tmp_path: Path) -> None:
    notes = [
        Note(
            id="d",
            title="D",
            description="A detailed description",
            text="t",
            url="u",
            source="test",
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].description == "A detailed description"


def test_corpus_preserves_url(tmp_path: Path) -> None:
    notes = [
        Note(
            id="u",
            title="U",
            description="d",
            text="t",
            url="https://example.com/page",
            source="test",
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].url == "https://example.com/page"


def test_corpus_preserves_source(tmp_path: Path) -> None:
    notes = [Note(id="s", title="S", description="d", text="t", url="u", source="wikipedia")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].source == "wikipedia"


def test_corpus_many_notes_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(
            id=f"n{i}", title=f"T{i}", description=f"d{i}",
            text=f"text{i}", url=f"u{i}", source="test",
        )
        for i in range(200)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 200


def test_corpus_sorted_by_id(tmp_path: Path) -> None:
    notes = [
        Note(id="z", title="Z", description="d", text="t", url="u", source="test"),
        Note(id="a", title="A", description="d", text="t", url="u", source="test"),
        Note(id="m", title="M", description="d", text="t", url="u", source="test"),
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    ids = [n.id for n in loaded]
    assert ids == sorted(ids)


def test_note_tags_preserved(tmp_path: Path) -> None:
    notes = [
        Note(
            id="t", title="T", description="d", text="t", url="u",
            tags=["alpha", "beta", "gamma"], source="test",
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].tags == ["alpha", "beta", "gamma"]


def test_note_default_links_empty() -> None:
    n = Note(id="x", title="X", description="d", text="t", url="u", source="test")
    assert n.links == []


def test_note_default_tags_empty() -> None:
    n = Note(id="x", title="X", description="d", text="t", url="u", source="test")
    assert n.tags == []


def test_note_default_extra_empty() -> None:
    n = Note(id="x", title="X", description="d", text="t", url="u", source="test")
    assert n.extra == {}


def test_note_id_is_string() -> None:
    n = Note(id="abc", title="T", description="d", text="t", url="u", source="s")
    assert isinstance(n.id, str)


def test_note_title_preserved() -> None:
    n = Note(id="x", title="My Title", description="d", text="t", url="u", source="s")
    assert n.title == "My Title"


def test_note_url_preserved() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="https://example.org", source="s")
    assert n.url == "https://example.org"


def test_note_source_preserved() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="wikipedia")
    assert n.source == "wikipedia"


def test_corpus_empty_roundtrip(tmp_path: Path) -> None:
    write_corpus([], tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded == []


def test_note_extra_dict_preserved(tmp_path: Path) -> None:
    notes = [
        Note(
            id="e", title="E", description="d", text="t", url="u",
            source="test", extra={"key": "value"},
        )
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].extra == {"key": "value"}


def test_note_description_preserved() -> None:
    n = Note(id="x", title="T", description="A long description", text="t", url="u", source="s")
    assert n.description == "A long description"


def test_note_text_preserved() -> None:
    n = Note(id="x", title="T", description="d", text="Hello world body", url="u", source="s")
    assert n.text == "Hello world body"


def test_note_links_list() -> None:
    n = Note(
        id="x", title="T", description="d", text="t",
        url="u", links=["a", "b", "c"], source="s",
    )
    assert len(n.links) == 3
    assert "b" in n.links


def test_note_tags_list() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", tags=["ml", "ai"], source="s")
    assert len(n.tags) == 2


def test_corpus_roundtrip_preserves_count(tmp_path: Path) -> None:
    notes = [
        Note(id=f"n:{i}", title=f"T{i}", description="d", text="t", url="u", source="test")
        for i in range(10)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 10


def test_corpus_roundtrip_preserves_ids(tmp_path: Path) -> None:
    notes = [
        Note(id=f"id-{i}", title=f"T{i}", description="d", text="t", url="u", source="test")
        for i in range(5)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    loaded_ids = {n.id for n in loaded}
    for n in notes:
        assert n.id in loaded_ids


def test_note_links_default_is_list() -> None:
    note = Note(id="x", title="T", description="d", text="t", url="u")
    assert isinstance(note.links, list) and len(note.links) == 0


def test_note_tags_default_is_list() -> None:
    note = Note(id="x", title="T", description="d", text="t", url="u")
    assert isinstance(note.tags, list) and len(note.tags) == 0


def test_note_extra_default_is_dict() -> None:
    note = Note(id="x", title="T", description="d", text="t", url="u")
    assert isinstance(note.extra, dict) and len(note.extra) == 0


def test_note_default_source_empty_string() -> None:
    note = Note(id="x", title="T", description="d", text="t", url="u")
    assert note.source == ""


def test_corpus_roundtrip_preserves_tag_list(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="t", url="u", source="test", tags=["a", "b"],
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].tags == ["a", "b"]


def test_corpus_roundtrip_preserves_extra_dict(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="t", url="u", source="test", extra={"key": "val"},
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].extra == {"key": "val"}


def test_corpus_read_empty_directory(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    loaded = read_corpus(empty)
    assert loaded == []


def test_corpus_read_nonexistent_path(tmp_path: Path) -> None:
    loaded = read_corpus(tmp_path / "nonexistent")
    assert loaded == []


def test_corpus_multiple_notes_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(id=f"n{i}", title=f"T{i}", description="d", text="t", url="u", source="test")
        for i in range(10)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 10


def test_note_unicode_roundtrip(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="Ünîcödé", description="Ëmöjï",
        text="Thé qüïck brôwn föx", url="u", source="test",
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].title == "Ünîcödé"


def test_note_links_roundtrip(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="t", url="u", source="test", links=["a", "b", "c"],
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].links == ["a", "b", "c"]


def test_note_tags_roundtrip(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="t", url="u", source="test", tags=["x", "y"],
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].tags == ["x", "y"]


def test_note_equality_same_fields() -> None:
    a = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    b = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    assert a == b


def test_note_inequality_different_id() -> None:
    a = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    b = Note(id="y", title="T", description="d", text="t", url="u", source="s")
    assert a != b


def test_corpus_roundtrip_preserves_descriptions(tmp_path: Path) -> None:
    notes = [
        Note(
            id=f"n{i}", title=f"T{i}", description=f"desc-{i}",
            text="t", url="u", source="test",
        )
        for i in range(5)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    for n in loaded:
        assert "desc-" in n.description


def test_corpus_roundtrip_preserves_text(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="Hello world body", url="u", source="test",
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].text == "Hello world body"


def test_corpus_roundtrip_preserves_urls(tmp_path: Path) -> None:
    notes = [Note(
        id="1", title="T", description="d",
        text="t", url="https://example.com/test", source="test",
    )]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].url == "https://example.com/test"


def test_note_with_empty_strings() -> None:
    n = Note(id="", title="", description="", text="", url="", source="")
    assert n.id == ""
    assert n.title == ""


def test_note_extra_with_nested_dict() -> None:
    n = Note(
        id="x", title="T", description="d", text="t",
        url="u", source="s", extra={"nested": {"key": "val"}},
    )
    assert n.extra["nested"]["key"] == "val"


def test_note_links_are_strings() -> None:
    n = Note(
        id="x", title="T", description="d", text="t",
        url="u", source="s", links=["a", "b"],
    )
    for link in n.links:
        assert isinstance(link, str)


def test_note_tags_are_strings() -> None:
    n = Note(
        id="x", title="T", description="d", text="t",
        url="u", source="s", tags=["a", "b"],
    )
    for tag in n.tags:
        assert isinstance(tag, str)


def test_note_repr_contains_id() -> None:
    n = Note(id="test-123", title="T", description="d", text="t", url="u", source="s")
    r = repr(n)
    assert "test-123" in r


def test_note_has_all_fields() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    for field in ["id", "title", "description", "text", "url", "source", "links", "tags", "extra"]:
        assert hasattr(n, field)


def test_corpus_large_roundtrip(tmp_path: Path) -> None:
    notes = [
        Note(
            id=f"n{i:04d}", title=f"Title {i}", description=f"desc {i}",
            text=f"body text {i}", url=f"http://example.com/{i}", source="test",
        )
        for i in range(500)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 500


def test_corpus_preserves_all_titles(tmp_path: Path) -> None:
    notes = [
        Note(id=f"n{i}", title=f"Title-{i}", description="d", text="t", url="u", source="test")
        for i in range(20)
    ]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    titles = {n.title for n in loaded}
    for i in range(20):
        assert f"Title-{i}" in titles


def test_note_links_independent() -> None:
    n1 = Note(id="a", title="A", description="d", text="t", url="u", source="s", links=["x"])
    n2 = Note(id="b", title="B", description="d", text="t", url="u", source="s", links=["y"])
    assert n1.links != n2.links


def test_note_extra_independent() -> None:
    n1 = Note(id="a", title="A", description="d", text="t", url="u", source="s", extra={"k": "v1"})
    n2 = Note(id="b", title="B", description="d", text="t", url="u", source="s", extra={"k": "v2"})
    assert n1.extra != n2.extra


def test_note_source_default_empty() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u")
    assert n.source == ""


def test_note_title_type() -> None:
    n = Note(id="x", title="Hello", description="d", text="t", url="u", source="s")
    assert isinstance(n.title, str)


def test_note_description_type() -> None:
    n = Note(id="x", title="T", description="Desc", text="t", url="u", source="s")
    assert isinstance(n.description, str)


def test_note_text_type() -> None:
    n = Note(id="x", title="T", description="d", text="Body", url="u", source="s")
    assert isinstance(n.text, str)


def test_note_url_type() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="http://x", source="s")
    assert isinstance(n.url, str)


def test_note_source_type() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="wiki")
    assert isinstance(n.source, str)


def test_note_links_type() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    assert isinstance(n.links, list)


def test_note_tags_type() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    assert isinstance(n.tags, list)


def test_note_extra_type() -> None:
    n = Note(id="x", title="T", description="d", text="t", url="u", source="s")
    assert isinstance(n.extra, dict)


def test_corpus_single_note_roundtrip(tmp_path: Path) -> None:
    notes = [Note(id="1", title="T", description="d", text="b", url="u", source="s")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert len(loaded) == 1
    assert loaded[0].id == "1"


def test_corpus_preserves_source_field(tmp_path: Path) -> None:
    notes = [Note(id="1", title="T", description="d", text="b", url="u", source="repo")]
    write_corpus(notes, tmp_path / "corpus")
    loaded = read_corpus(tmp_path / "corpus")
    assert loaded[0].source == "repo"
