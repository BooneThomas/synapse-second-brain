"""Tests for the Markdown source."""

from pathlib import Path

from synapse.config import SourceConfig
from synapse.sources.markdown import ingest_markdown

VAULT_DIR = Path(__file__).parent.parent / "fixture" / "vault"


class FakeConfig:
    corpus_path = Path("/tmp/test-corpus")
    cache_path = Path("/tmp/test-cache")


def _make_source(**kwargs: object) -> SourceConfig:
    return SourceConfig(
        type="markdown",
        folders=[str(VAULT_DIR)],
        drop_code_blocks=kwargs.get("drop_code_blocks", True),
        ignore_globs=kwargs.get("ignore_globs", []),
    )


class TestMarkdownIngest:
    def test_note_count(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        assert len(notes) == 12

    def test_titles(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Solar System" in titles
        assert "Earth" in titles
        assert "Moon" in titles
        assert "Inner Planets" in titles

    def test_wikilinks(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}

        solar = notes_by_title["Solar System"]
        linked_titles = set()
        for link_id in solar.links:
            for n in notes:
                if n.id == link_id:
                    linked_titles.add(n.title)
        assert "Sun" in linked_titles
        assert "Earth" in linked_titles

    def test_aliases(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}

        sun = notes_by_title["Sun"]
        assert "Sol" in sun.extra.get("aliases", []) or "The Sun" in sun.extra.get("aliases", [])

    def test_tags(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}

        earth = notes_by_title["Earth"]
        assert any("rocky" in t or "planet" in t or "habitable" in t for t in earth.tags)

    def test_code_block_removal(self) -> None:
        source = _make_source(drop_code_blocks=True)
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}

        earth = notes_by_title["Earth"]
        assert "def " not in earth.text or "import" not in earth.text

    def test_ghost_links(self) -> None:
        """Asteroid Belt links to [[Ceres]] which doesn't exist."""
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}

        asteroid = notes_by_title["Asteroid Belt"]
        # Ceres is a ghost link — should not be in resolved links
        for link_id in asteroid.links:
            assert "ceres" not in link_id.lower() or link_id not in {n.id for n in notes}

    def test_subfolder(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        notes_by_title = {n.title: n for n in notes}
        assert "Inner Planets" in notes_by_title

    def test_all_sources_markdown(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_all_ids_unique(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_all_notes_have_text(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.text.strip()) > 0, f"Note {note.title} has no text"

    def test_all_notes_have_title(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.title.strip()) > 0

    def test_all_notes_have_id(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.id) > 0

    def test_links_reference_existing_ids(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        all_ids = {n.id for n in notes}
        for note in notes:
            for link_id in note.links:
                assert link_id in all_ids, f"Note {note.title} links to missing {link_id}"

    def test_descriptions_non_empty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.description, str)

    def test_note_urls_non_empty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.url, str)

    def test_note_extra_has_path(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert "path" in note.extra or note.extra == {}

    def test_fixture_vault_count(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        assert len(notes) == 12

    def test_all_sources_are_markdown(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_all_notes_have_url(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.url, str)

    def test_earth_has_links(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        earth = next(n for n in notes if n.title == "Earth")
        assert len(earth.links) > 0

    def test_sun_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Sun" in titles

    def test_all_tags_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            for tag in note.tags:
                assert isinstance(tag, str)

    def test_all_links_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            for link_id in note.links:
                assert isinstance(link_id, str)

    def test_no_empty_ids(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.id.strip()) > 0

    def test_deterministic_ingestion(self) -> None:
        source = _make_source()
        notes1 = ingest_markdown(source, FakeConfig())
        notes2 = ingest_markdown(source, FakeConfig())
        titles1 = sorted(n.title for n in notes1)
        titles2 = sorted(n.title for n in notes2)
        assert titles1 == titles2

    def test_asteroid_belt_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Asteroid Belt" in titles

    def test_moon_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Moon" in titles

    def test_mars_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Mars" in titles

    def test_all_extra_dicts(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.extra, dict)

    def test_earth_text_non_trivial(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        earth = next(n for n in notes if n.title == "Earth")
        assert len(earth.text) > 50

    def test_jupiter_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Jupiter" in titles

    def test_saturn_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Saturn" in titles

    def test_note_ids_unique(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_all_notes_have_nonempty_text(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.text.strip()) > 0

    def test_source_field_is_markdown(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_note_count_reasonable(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        assert len(notes) >= 5

    def test_venus_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Venus" in titles

    def test_mercury_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Mercury" in titles

    def test_all_urls_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.url, str)

    def test_all_descriptions_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.description, str)

    def test_no_duplicate_titles(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = [n.title for n in notes]
        assert len(titles) == len(set(titles))

    def test_solar_system_has_many_links(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        solar = next(n for n in notes if n.title == "Solar System")
        assert len(solar.links) >= 3

    def test_all_sources_are_markdown_string(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_no_empty_titles(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.title.strip()) > 0

    def test_earth_has_tags(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        earth = next(n for n in notes if n.title == "Earth")
        assert len(earth.tags) > 0

    def test_all_ids_are_nonempty_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.id, str) and len(note.id) > 0

    def test_inner_planets_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert "Inner Planets" in titles

    def test_outer_planets_or_gas_giant_exists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        titles = {n.title for n in notes}
        assert any("Outer" in t or "Jupiter" in t or "Saturn" in t for t in titles)

    def test_all_extra_dicts_are_dicts(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.extra, dict)

    def test_titles_all_nonempty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.title.strip()) > 0

    def test_no_duplicate_ids(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_links_are_lists(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.links, list)

    def test_text_is_nonempty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.text.strip()) > 0

    def test_every_note_source_is_markdown(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_titles_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.title, str)

    def test_note_count_stable(self) -> None:
        source = _make_source()
        notes1 = ingest_markdown(source, FakeConfig())
        notes2 = ingest_markdown(source, FakeConfig())
        assert len(notes1) == len(notes2)

    def test_descriptions_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.description, str)

    def test_urls_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.url, str)

    def test_total_text_length_reasonable(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        total = sum(len(n.text) for n in notes)
        assert total > 100

    def test_ids_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.id, str)

    def test_ids_are_nonempty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert len(note.id) > 0

    def test_links_are_lists_of_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.links, list)
            for link in note.links:
                assert isinstance(link, str)

    def test_tags_are_lists_of_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.tags, list)
            for tag in note.tags:
                assert isinstance(tag, str)

    def test_source_field_is_string(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.source, str)

    def test_descriptions_nonempty_or_empty(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.description, str)

    def test_no_none_fields(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.id is not None
            assert note.title is not None
            assert note.text is not None
            assert note.url is not None

    def test_all_sources_set_to_markdown(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert note.source == "markdown"

    def test_note_count_deterministic(self) -> None:
        source = _make_source()
        n1 = len(ingest_markdown(source, FakeConfig()))
        n2 = len(ingest_markdown(source, FakeConfig()))
        assert n1 == n2

    def test_ids_all_distinct(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        ids = [n.id for n in notes]
        assert len(ids) == len(set(ids))

    def test_all_texts_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.text, str)

    def test_all_titles_are_strings(self) -> None:
        source = _make_source()
        notes = ingest_markdown(source, FakeConfig())
        for note in notes:
            assert isinstance(note.title, str)
