"""Tests for Wikipedia source (using recorded API responses, no network)."""

from __future__ import annotations

from synapse.sources.wikipedia import _is_excluded


class TestExclusionRules:
    def test_disambiguation(self) -> None:
        excluded, reason = _is_excluded("Test", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_list_of(self) -> None:
        excluded, reason = _is_excluded("List of algorithms", {})
        assert excluded
        assert "prefix" in reason

    def test_index_of(self) -> None:
        excluded, reason = _is_excluded("Index of computing articles", {})
        assert excluded

    def test_outline_of(self) -> None:
        excluded, reason = _is_excluded("Outline of computer science", {})
        assert excluded

    def test_timeline_of(self) -> None:
        excluded, reason = _is_excluded("Timeline of artificial intelligence", {})
        assert excluded

    def test_glossary_of(self) -> None:
        excluded, reason = _is_excluded("Glossary of machine learning", {})
        assert excluded

    def test_number_only(self) -> None:
        excluded, reason = _is_excluded("2024", {})
        assert excluded
        assert reason == "number"

    def test_valid_title(self) -> None:
        excluded, reason = _is_excluded("Machine learning", {})
        assert not excluded
        assert reason == ""

    def test_title_with_number(self) -> None:
        excluded, reason = _is_excluded("GPT-4", {})
        assert not excluded

    def test_valid_title_with_parentheses(self) -> None:
        excluded, reason = _is_excluded("Python (programming language)", {})
        assert not excluded

    def test_comparison_not_excluded(self) -> None:
        excluded, reason = _is_excluded("Comparison of programming languages", {})
        assert not excluded

    def test_whitespace_number(self) -> None:
        excluded, reason = _is_excluded("  2024  ", {})
        assert excluded
        assert reason == "number"

    def test_empty_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("", {})
        assert not excluded

    def test_history_of_not_excluded(self) -> None:
        excluded, _ = _is_excluded("History of artificial intelligence", {})
        assert not excluded

    def test_introduction_to_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Introduction to algorithms", {})
        assert not excluded

    def test_valid_title_with_dash(self) -> None:
        excluded, _ = _is_excluded("K-nearest neighbors", {})
        assert not excluded

    def test_disambiguation_key(self) -> None:
        excluded, reason = _is_excluded("Test (disambiguation)", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_category_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Category:Machine learning", {})
        assert not excluded

    def test_draft_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Draft:Neural network", {})
        assert not excluded

    def test_number_with_decimal_not_excluded(self) -> None:
        excluded, _ = _is_excluded("3.14", {})
        assert not excluded

    def test_large_year_number(self) -> None:
        excluded, reason = _is_excluded("1999", {})
        assert excluded
        assert reason == "number"

    def test_bibliography_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Bibliography of machine learning", {})
        assert not excluded

    def test_normal_title_with_colon(self) -> None:
        excluded, _ = _is_excluded("Python: A Programming Language", {})
        assert not excluded

    def test_number_zero(self) -> None:
        excluded, reason = _is_excluded("0", {})
        assert excluded
        assert reason == "number"

    def test_year_with_text_not_excluded(self) -> None:
        excluded, _ = _is_excluded("2024 in science", {})
        assert not excluded

    def test_special_chars_in_title(self) -> None:
        excluded, _ = _is_excluded("C++ programming", {})
        assert not excluded

    def test_all_caps_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("BERT", {})
        assert not excluded

    def test_single_letter_not_excluded(self) -> None:
        excluded, _ = _is_excluded("R", {})
        assert not excluded
