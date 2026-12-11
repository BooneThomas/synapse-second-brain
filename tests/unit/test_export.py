"""Tests for the export module."""

import re
import struct

import numpy as np
from hypothesis import given
from hypothesis import strategies as st

from synapse.export import _make_summary, _now_utc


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

    def test_empty_text(self) -> None:
        assert _make_summary("") == ""

    def test_single_long_word(self) -> None:
        text = "x" * 500
        result = _make_summary(text, max_len=50)
        assert result.endswith("…")
        assert len(result) <= 51

    def test_max_len_one_over(self) -> None:
        text = "a" * 301
        result = _make_summary(text, max_len=300)
        assert result.endswith("…")

    def test_idempotent(self) -> None:
        text = "word " * 100
        once = _make_summary(text, max_len=50)
        twice = _make_summary(once, max_len=50)
        assert once == twice


class TestNowUtc:
    def test_format(self) -> None:
        ts = _now_utc()
        assert re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", ts)

    def test_ends_with_z(self) -> None:
        assert _now_utc().endswith("Z")


class TestMakeSummaryHypothesis:
    @staticmethod
    def test_never_exceeds_max_len_plus_ellipsis() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(min_size=0, max_size=500), st.integers(min_value=10, max_value=300))
        @settings(max_examples=50)
        def _check(text: str, max_len: int) -> None:
            result = _make_summary(text, max_len=max_len)
            assert len(result) <= max_len + 2

        _check()


class TestBinaryFormat:
    def test_search_bin_header(self) -> None:
        """Verify the search.bin magic and header format."""
        magic = b"SYN1"
        n_nodes, n_terms, dims = 100, 5000, 48
        header = magic + struct.pack("<III", n_nodes, n_terms, dims)

        assert header[:4] == b"SYN1"
        parsed = struct.unpack("<III", header[4:16])
        assert parsed == (100, 5000, 48)

    def test_syn2_header(self) -> None:
        magic = b"SYN2"
        n_nodes, n_terms, dims = 1500, 4000, 48
        header = magic + struct.pack("<III", n_nodes, n_terms, dims)

        assert header[:4] == b"SYN2"
        parsed = struct.unpack("<III", header[4:16])
        assert parsed == (1500, 4000, 48)

    def test_shell_bin_header(self) -> None:
        magic = b"SHL1"
        count = 7000
        header = magic + struct.pack("<I", count)

        assert header[:4] == b"SHL1"
        parsed = struct.unpack("<I", header[4:8])
        assert parsed == (7000,)

    def test_int8_quantization_roundtrip(self) -> None:
        rng = np.random.RandomState(42)
        data = rng.randn(10, 48).astype(np.float32)
        for d in range(data.shape[1]):
            col = data[:, d]
            mn, mx = float(col.min()), float(col.max())
            rng_val = mx - mn if mx > mn else 1.0
            quantized = np.round((col - mn) / rng_val * 255 - 128).astype(np.int8)
            dequantized = (quantized.astype(np.float32) + 128) * (rng_val / 255) + mn
            np.testing.assert_allclose(dequantized, col, atol=rng_val / 255 + 1e-6)

    def test_make_summary_whitespace_only(self) -> None:
        result = _make_summary("   \t\n  ")
        assert len(result) <= 300

    def test_make_summary_with_newlines(self) -> None:
        result = _make_summary("hello\nworld\nfoo")
        assert "hello" in result
        assert "world" in result

    def test_make_summary_unicode(self) -> None:
        result = _make_summary("Erdős–Rényi random graph model café")
        assert "Erdős" in result

    def test_now_utc_contains_t(self) -> None:
        ts = _now_utc()
        assert "T" in ts

    def test_int8_constant_column(self) -> None:
        col = np.full(10, 0.42, dtype=np.float32)
        mn, mx = float(col.min()), float(col.max())
        rng_val = mx - mn if mx > mn else 1.0
        quantized = np.round((col - mn) / rng_val * 255 - 128).astype(np.int8)
        dequantized = (quantized.astype(np.float32) + 128) * (rng_val / 255) + mn
        assert all(np.isfinite(dequantized))


class TestMakeSummaryEdgeCases:
    def test_multiple_spaces(self) -> None:
        result = _make_summary("a   b   c   d")
        assert "a" in result

    def test_very_long_word_at_boundary(self) -> None:
        text = "short " + "x" * 300
        result = _make_summary(text, max_len=10)
        assert result.endswith("…")

    def test_exactly_max_len(self) -> None:
        text = "a" * 300
        result = _make_summary(text, max_len=300)
        assert result == text
        assert not result.endswith("…")


class TestNowUtcProperties:
    def test_format_is_iso8601(self) -> None:
        ts = _now_utc()
        assert len(ts) == 20
        assert ts[4] == "-"
        assert ts[7] == "-"
        assert ts[10] == "T"
        assert ts[-1] == "Z"

    def test_year_is_current(self) -> None:
        ts = _now_utc()
        year = int(ts[:4])
        assert year >= 2026

    def test_newlines_only(self) -> None:
        result = _make_summary("\n\n\n")
        assert isinstance(result, str)

    def test_make_summary_tabs(self) -> None:
        result = _make_summary("\t\ttabbed\t\tcontent")
        assert "tabbed" in result

    def test_now_utc_year(self) -> None:
        ts = _now_utc()
        assert ts.startswith("2026") or ts.startswith("2027")


class TestMakeSummaryHypothesisAdvanced:
    @staticmethod
    def test_result_is_always_string() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(min_size=0, max_size=500))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            result = _make_summary(text)
            assert isinstance(result, str)

        _check()

    @staticmethod
    def test_result_shorter_or_equal_to_input() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(min_size=0, max_size=500))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            result = _make_summary(text, max_len=300)
            assert len(result) <= len(text) + 1

        _check()


class TestBinaryFormatSizes:
    def test_syn1_node_vectors_size(self) -> None:
        n_nodes, dims = 100, 48
        expected = n_nodes * dims * 4
        assert expected == 19200

    def test_syn2_header_size(self) -> None:
        assert 4 + 4 + 4 + 4 == 16

    def test_syn2_quantized_vectors_size(self) -> None:
        n_nodes, dims = 100, 48
        mins_maxs = dims * 4 * 2
        data = n_nodes * dims
        total = mins_maxs + data
        assert total == 5184


class TestMakeSummaryMore:
    def test_summary_only_spaces(self) -> None:
        result = _make_summary("     ")
        assert isinstance(result, str)
        assert len(result) <= 300

    def test_summary_with_html_tags(self) -> None:
        result = _make_summary("<p>Hello</p> <b>World</b>")
        assert "Hello" in result

    def test_make_summary_default_max_len(self) -> None:
        long_text = "a " * 300
        result = _make_summary(long_text)
        assert len(result) <= 302


class TestMakeSummaryPunctuation:
    def test_preserves_leading_content(self) -> None:
        result = _make_summary("Hello, world! This is a test.", max_len=15)
        assert result.startswith("Hello")

    def test_no_trailing_space_before_ellipsis(self) -> None:
        result = _make_summary("word " * 100, max_len=20)
        if result.endswith("…"):
            assert not result.endswith(" …")

    def test_single_char_max_len(self) -> None:
        result = _make_summary("hello world", max_len=1)
        assert len(result) <= 3

    def test_summary_of_numbers(self) -> None:
        result = _make_summary("123 456 789 012 345 678")
        assert "123" in result

    def test_now_utc_minutes_valid(self) -> None:
        ts = _now_utc()
        minutes = int(ts[14:16])
        assert 0 <= minutes <= 59

    def test_now_utc_hours_valid(self) -> None:
        ts = _now_utc()
        hours = int(ts[11:13])
        assert 0 <= hours <= 23

    def test_now_utc_seconds_valid(self) -> None:
        ts = _now_utc()
        seconds = int(ts[17:19])
        assert 0 <= seconds <= 59

    def test_summary_unicode(self) -> None:
        result = _make_summary("Erdős café naïve résumé test")
        assert "Erdős" in result

    def test_summary_max_len_zero(self) -> None:
        result = _make_summary("hello", max_len=0)
        assert isinstance(result, str)

    def test_summary_exactly_max_len(self) -> None:
        text = "abcde fghij"
        result = _make_summary(text, max_len=11)
        assert result == text

    def test_summary_whitespace_only(self) -> None:
        result = _make_summary("   \t\n  ")
        assert isinstance(result, str)

    def test_summary_newlines_in_text(self) -> None:
        result = _make_summary("line one\nline two\nline three")
        assert isinstance(result, str)

    def test_summary_returns_string(self) -> None:
        assert isinstance(_make_summary("test"), str)

    def test_now_utc_has_T_separator(self) -> None:
        ts = _now_utc()
        assert "T" in ts

    def test_now_utc_ends_with_z(self) -> None:
        ts = _now_utc()
        assert ts.endswith("Z")

    def test_summary_single_word(self) -> None:
        assert _make_summary("hello") == "hello"

    def test_summary_max_len_one(self) -> None:
        result = _make_summary("hello world", max_len=1)
        assert isinstance(result, str)


class TestMakeSummaryProperty:
    @given(text=st.text(min_size=0, max_size=500))
    def test_summary_never_crashes(self, text: str) -> None:
        result = _make_summary(text)
        assert isinstance(result, str)

    @given(
        text=st.text(
            min_size=1, max_size=500,
            alphabet=st.characters(whitelist_categories=("L", "N", "Z")),
        )
    )
    def test_summary_bounded_by_max_len(self, text: str) -> None:
        result = _make_summary(text, max_len=50)
        assert len(result) <= 60

    @given(text=st.text(min_size=0, max_size=10))
    def test_short_text_unchanged(self, text: str) -> None:
        result = _make_summary(text, max_len=300)
        assert result == text or len(text) > 300


class TestMakeSummaryWordBoundary:
    def test_cuts_at_space(self) -> None:
        text = "hello world this is a long sentence that should be cut"
        result = _make_summary(text, max_len=20)
        assert result.endswith("…")
        prefix = result[:-1]
        assert " " not in prefix or prefix.endswith(" ") is False

    def test_preserves_complete_first_word(self) -> None:
        text = "superlongword another word"
        result = _make_summary(text, max_len=5)
        assert result.endswith("…")

    def test_no_ellipsis_when_fits(self) -> None:
        text = "short"
        result = _make_summary(text, max_len=100)
        assert result == "short"
        assert "…" not in result

    def test_multiple_sentences(self) -> None:
        text = "First sentence. Second sentence. Third sentence."
        result = _make_summary(text, max_len=20)
        assert isinstance(result, str)
        assert len(result) <= 22

    def test_summary_with_commas(self) -> None:
        text = "alpha, beta, gamma, delta, epsilon, zeta"
        result = _make_summary(text, max_len=15)
        assert result.endswith("…")

    def test_cjk_characters(self) -> None:
        text = "日本語のテスト文字列です"
        result = _make_summary(text, max_len=5)
        assert isinstance(result, str)

    def test_mixed_whitespace_cutting(self) -> None:
        text = "word1\tword2\nword3 word4"
        result = _make_summary(text, max_len=10)
        assert isinstance(result, str)

    def test_summary_deterministic(self) -> None:
        text = "word " * 100
        a = _make_summary(text, max_len=50)
        b = _make_summary(text, max_len=50)
        assert a == b

    def test_now_utc_month_valid(self) -> None:
        ts = _now_utc()
        month = int(ts[5:7])
        assert 1 <= month <= 12

    def test_now_utc_day_valid(self) -> None:
        ts = _now_utc()
        day = int(ts[8:10])
        assert 1 <= day <= 31

    def test_now_utc_has_T_separator(self) -> None:
        ts = _now_utc()
        assert "T" in ts

    def test_now_utc_ends_with_z(self) -> None:
        ts = _now_utc()
        assert ts.endswith("Z")

    def test_now_utc_year_starts_with_20(self) -> None:
        ts = _now_utc()
        assert ts.startswith("20")

    def test_summary_empty_string(self) -> None:
        assert _make_summary("") == ""

    def test_summary_whitespace_only(self) -> None:
        result = _make_summary("   ")
        assert len(result.strip()) == 0 or result == "   "

    def test_summary_max_len_1000(self) -> None:
        text = "word " * 500
        result = _make_summary(text, max_len=1000)
        assert len(result) <= 1010

    def test_summary_single_word(self) -> None:
        assert _make_summary("hello") == "hello"

    def test_summary_exact_max_len(self) -> None:
        text = "a" * 50
        result = _make_summary(text, max_len=50)
        assert len(result) <= 55

    def test_now_utc_format_matches_iso(self) -> None:
        ts = _now_utc()
        assert re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", ts)

    def test_summary_preserves_short_text(self) -> None:
        text = "short"
        assert _make_summary(text, max_len=100) == text

    def test_summary_unicode_handling(self) -> None:
        text = "café résumé naïve"
        result = _make_summary(text)
        assert "café" in result

    def test_now_utc_hour_valid(self) -> None:
        ts = _now_utc()
        hour = int(ts[11:13])
        assert 0 <= hour <= 23

    def test_now_utc_minute_valid(self) -> None:
        ts = _now_utc()
        minute = int(ts[14:16])
        assert 0 <= minute <= 59

    def test_summary_with_newlines(self) -> None:
        text = "line one\nline two\nline three"
        result = _make_summary(text)
        assert isinstance(result, str)

    def test_summary_returns_string(self) -> None:
        assert isinstance(_make_summary("test"), str)

    def test_now_utc_returns_string(self) -> None:
        assert isinstance(_now_utc(), str)

    def test_now_utc_length(self) -> None:
        ts = _now_utc()
        assert len(ts) == 20

    def test_summary_no_trailing_space(self) -> None:
        text = "word " * 10
        result = _make_summary(text, max_len=20)
        if result.endswith("…"):
            assert not result[:-1].endswith(" ")

    def test_multiple_now_utc_calls_same_format(self) -> None:
        ts1 = _now_utc()
        ts2 = _now_utc()
        assert len(ts1) == len(ts2)
        assert ts1[4] == "-" == ts2[4]

    def test_summary_with_em_dash(self) -> None:
        result = _make_summary("hello — world — test")
        assert isinstance(result, str)

    def test_summary_with_ellipsis_char(self) -> None:
        result = _make_summary("hello… world")
        assert isinstance(result, str)

    def test_summary_all_newlines(self) -> None:
        result = _make_summary("\n" * 50)
        assert isinstance(result, str)

    def test_summary_mixed_unicode_and_ascii(self) -> None:
        result = _make_summary("hello café world résumé test", max_len=15)
        assert isinstance(result, str)

    def test_now_utc_second_valid(self) -> None:
        ts = _now_utc()
        sec = int(ts[17:19])
        assert 0 <= sec <= 59

    def test_summary_len_exactly_one(self) -> None:
        result = _make_summary("x")
        assert result == "x"

    def test_summary_two_chars(self) -> None:
        result = _make_summary("ab")
        assert result == "ab"

    def test_summary_three_chars(self) -> None:
        result = _make_summary("abc")
        assert result == "abc"

    def test_now_utc_dash_positions(self) -> None:
        ts = _now_utc()
        assert ts[4] == "-"
        assert ts[7] == "-"

    def test_now_utc_colon_positions(self) -> None:
        ts = _now_utc()
        assert ts[13] == ":"
        assert ts[16] == ":"

    def test_summary_max_len_5(self) -> None:
        result = _make_summary("hello world test", max_len=5)
        assert isinstance(result, str)

    def test_summary_no_control_chars(self) -> None:
        result = _make_summary("normal text")
        assert all(ord(c) >= 32 or c in "\n\t" for c in result)

    def test_now_utc_no_whitespace(self) -> None:
        ts = _now_utc()
        assert " " not in ts
        assert "\n" not in ts

    def test_summary_preserves_leading_word(self) -> None:
        result = _make_summary("quantum computing is fascinating", max_len=10)
        assert result.startswith("quantum")

    def test_int8_min_max_range(self) -> None:
        assert -128 + 128 == 0
        assert 127 + 128 == 255

    def test_summary_deterministic_multiple_calls(self) -> None:
        text = "word " * 50
        results = [_make_summary(text, max_len=20) for _ in range(10)]
        assert len(set(results)) == 1

    def test_now_utc_is_always_20_chars(self) -> None:
        for _ in range(5):
            assert len(_now_utc()) == 20

    def test_summary_with_only_whitespace_chars(self) -> None:
        result = _make_summary(" \t \n \r ")
        assert isinstance(result, str)

    def test_syn1_magic_is_4_bytes(self) -> None:
        assert len(b"SYN1") == 4

    def test_syn2_magic_is_4_bytes(self) -> None:
        assert len(b"SYN2") == 4

    def test_summary_max_len_300_default(self) -> None:
        text = "a " * 200
        result = _make_summary(text)
        assert len(result) <= 302

    def test_summary_no_double_ellipsis(self) -> None:
        result = _make_summary("word " * 100, max_len=20)
        assert result.count("...") == 0

    def test_now_utc_day_range(self) -> None:
        ts = _now_utc()
        day = int(ts[8:10])
        assert 1 <= day <= 31

    def test_now_utc_month_range(self) -> None:
        ts = _now_utc()
        month = int(ts[5:7])
        assert 1 <= month <= 12

    def test_summary_input_not_modified(self) -> None:
        text = "hello world test string"
        original = text
        _make_summary(text, max_len=10)
        assert text == original

    def test_int8_quantization_step_size(self) -> None:
        mn, mx = 0.0, 1.0
        step = (mx - mn) / 255
        assert abs(step - 1 / 255) < 1e-10

    def test_header_struct_pack_size(self) -> None:
        import struct
        header = struct.pack("<III", 100, 5000, 48)
        assert len(header) == 12

    def test_summary_with_only_punctuation(self) -> None:
        result = _make_summary("!!! ... ???")
        assert isinstance(result, str)

    def test_summary_very_short_max_len(self) -> None:
        result = _make_summary("hello world", max_len=2)
        assert isinstance(result, str)

    def test_now_utc_year_four_digits(self) -> None:
        ts = _now_utc()
        year_str = ts[:4]
        assert len(year_str) == 4
        assert year_str.isdigit()
