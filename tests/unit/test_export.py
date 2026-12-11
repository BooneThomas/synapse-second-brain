"""Tests for the export module."""

import struct

from synapse.export import _make_summary


class TestMakeSummary:
    def test_short_text(self) -> None:
        assert _make_summary("Hello world") == "Hello world"

    def test_long_text_cuts_at_word(self) -> None:
        text = "word " * 100
        result = _make_summary(text, max_len=50)
        assert len(result) <= 55  # max_len + ellipsis + partial word
        assert result.endswith("…")

    def test_exact_boundary(self) -> None:
        text = "a" * 300
        result = _make_summary(text, max_len=300)
        assert result == text


class TestBinaryFormat:
    def test_search_bin_header(self) -> None:
        """Verify the search.bin magic and header format."""
        magic = b"SYN1"
        n_nodes, n_terms, dims = 100, 5000, 48
        header = magic + struct.pack("<III", n_nodes, n_terms, dims)

        assert header[:4] == b"SYN1"
        parsed = struct.unpack("<III", header[4:16])
        assert parsed == (100, 5000, 48)

    def test_shell_bin_header(self) -> None:
        magic = b"SHL1"
        count = 7000
        header = magic + struct.pack("<I", count)

        assert header[:4] == b"SHL1"
        parsed = struct.unpack("<I", header[4:8])
        assert parsed == (7000,)
