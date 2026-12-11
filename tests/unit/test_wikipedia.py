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

    def test_negative_number(self) -> None:
        excluded, _ = _is_excluded("-42", {})
        assert not excluded

    def test_list_prefix_case_sensitive(self) -> None:
        excluded, _ = _is_excluded("list of things", {})
        assert not excluded

    def test_List_of_uppercase(self) -> None:
        excluded, reason = _is_excluded("List of things", {})
        assert excluded
        assert "prefix" in reason

    def test_mixed_disambiguation(self) -> None:
        excluded, reason = _is_excluded("List of things", {"disambiguation": ""})
        assert excluded

    def test_outline_case(self) -> None:
        excluded, _ = _is_excluded("Outline of physics", {})
        assert excluded

    def test_multiple_words_number(self) -> None:
        excluded, _ = _is_excluded("42 is the answer", {})
        assert not excluded

    def test_glossary_prefix(self) -> None:
        excluded, reason = _is_excluded("Glossary of chemistry", {})
        assert excluded
        assert "prefix" in reason

    def test_index_prefix(self) -> None:
        excluded, reason = _is_excluded("Index of physics articles", {})
        assert excluded
        assert "prefix" in reason

    def test_timeline_prefix(self) -> None:
        excluded, reason = _is_excluded("Timeline of computing", {})
        assert excluded
        assert "prefix" in reason

    def test_valid_title_no_properties(self) -> None:
        excluded, reason = _is_excluded("Gradient descent", {})
        assert not excluded
        assert reason == ""

    def test_unicode_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Ångström", {})
        assert not excluded

    def test_very_long_number_string(self) -> None:
        excluded, reason = _is_excluded("123456789", {})
        assert excluded
        assert reason == "number"

    def test_title_with_ampersand(self) -> None:
        excluded, _ = _is_excluded("Research & Development", {})
        assert not excluded

    def test_hyphenated_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Self-driving car", {})
        assert not excluded

    def test_parenthetical_disambiguation_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Python (programming language)", {})
        assert not excluded

    def test_blank_string_not_excluded(self) -> None:
        excluded, _ = _is_excluded("", {})
        assert not excluded

    def test_spaces_only_not_excluded(self) -> None:
        excluded, _ = _is_excluded("   ", {})
        assert not excluded

    def test_category_colon_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Category:Science", {})
        assert not excluded

    def test_list_of_case_exact_match(self) -> None:
        excluded, _ = _is_excluded("list of algorithms", {})
        assert not excluded

    def test_outline_of_prefix(self) -> None:
        excluded, _ = _is_excluded("Outline of physics", {})
        assert excluded

    def test_normal_title_with_number(self) -> None:
        excluded, _ = _is_excluded("Apollo 11", {})
        assert not excluded

    def test_title_with_special_chars(self) -> None:
        excluded, _ = _is_excluded("C++ (programming language)", {})
        assert not excluded

    def test_disambiguation_with_extra_props(self) -> None:
        excluded, reason = _is_excluded("Test", {"disambiguation": "", "wikibase_item": "Q1"})
        assert excluded
        assert reason == "disambiguation"

    def test_list_of_with_double_space(self) -> None:
        excluded, _ = _is_excluded("List of  algorithms", {})
        assert excluded

    def test_list_of_exact(self) -> None:
        excluded, _ = _is_excluded("List of", {})
        assert excluded

    def test_number_leading_zeros(self) -> None:
        excluded, reason = _is_excluded("007", {})
        assert excluded
        assert reason == "number"

    def test_mixed_alphanumeric_not_excluded(self) -> None:
        excluded, _ = _is_excluded("3D printing", {})
        assert not excluded

    def test_exclusion_returns_tuple(self) -> None:
        result = _is_excluded("Test", {})
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_valid_title_returns_empty_reason(self) -> None:
        _, reason = _is_excluded("Quantum mechanics", {})
        assert reason == ""

    def test_all_prefixes_excluded(self) -> None:
        prefixes = ["List of", "Index of", "Outline of", "Timeline of", "Glossary of"]
        for prefix in prefixes:
            excluded, reason = _is_excluded(f"{prefix} test items", {})
            assert excluded, f"{prefix} should be excluded"
            assert "prefix" in reason

    def test_disambiguation_takes_precedence(self) -> None:
        excluded, reason = _is_excluded("List of things", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_number_with_plus_not_excluded(self) -> None:
        excluded, _ = _is_excluded("+42", {})
        assert not excluded

    def test_normal_title_not_excluded(self) -> None:
        excluded, reason = _is_excluded("Machine learning", {})
        assert not excluded
        assert reason == ""

    def test_single_word_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Algorithm", {})
        assert not excluded

    def test_number_excluded(self) -> None:
        excluded, reason = _is_excluded("2024", {})
        assert excluded
        assert reason == "number"

    def test_zero_excluded(self) -> None:
        excluded, reason = _is_excluded("0", {})
        assert excluded
        assert reason == "number"

    def test_year_excluded(self) -> None:
        excluded, reason = _is_excluded("1999", {})
        assert excluded
        assert reason == "number"

    def test_case_sensitive_prefix(self) -> None:
        excluded, _ = _is_excluded("list of things", {})
        assert not excluded

    def test_disambiguation_with_prefix(self) -> None:
        excluded, reason = _is_excluded("List of items", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_title_with_parentheses(self) -> None:
        excluded, _ = _is_excluded("Python (programming language)", {})
        assert not excluded

    def test_empty_pageprops(self) -> None:
        excluded, _ = _is_excluded("Normal title", {})
        assert not excluded

    def test_other_pageprops_ignored(self) -> None:
        excluded, _ = _is_excluded("Normal title", {"wikibase_item": "Q123"})
        assert not excluded

    def test_index_of_prefix_excluded(self) -> None:
        excluded, reason = _is_excluded("Index of chemistry articles", {})
        assert excluded
        assert "prefix" in reason

    def test_outline_of_prefix_excluded(self) -> None:
        excluded, reason = _is_excluded("Outline of computer science", {})
        assert excluded
        assert "prefix" in reason

    def test_timeline_of_prefix_excluded(self) -> None:
        excluded, reason = _is_excluded("Timeline of World War II", {})
        assert excluded
        assert "prefix" in reason

    def test_glossary_of_prefix_excluded(self) -> None:
        excluded, reason = _is_excluded("Glossary of biology", {})
        assert excluded
        assert "prefix" in reason

    def test_disambiguation_pageprops(self) -> None:
        excluded, reason = _is_excluded("Mercury", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_multiple_pageprops_disambiguation_wins(self) -> None:
        excluded, reason = _is_excluded("Test", {"disambiguation": "", "wikibase_item": "Q1"})
        assert excluded
        assert reason == "disambiguation"

    def test_title_with_numbers_not_excluded(self) -> None:
        excluded, _ = _is_excluded("HTTP 404", {})
        assert not excluded

    def test_returns_tuple(self) -> None:
        result = _is_excluded("Test", {})
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_reason_is_string(self) -> None:
        _, reason = _is_excluded("Test", {})
        assert isinstance(reason, str)

    def test_excluded_is_bool(self) -> None:
        excluded, _ = _is_excluded("Test", {})
        assert isinstance(excluded, bool)

    def test_list_of_prefix_excluded(self) -> None:
        excluded, reason = _is_excluded("List of countries", {})
        assert excluded
        assert "prefix" in reason

    def test_mixed_case_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("MacHine Learning", {})
        assert not excluded

    def test_title_with_colon_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Python: A Language", {})
        assert not excluded

    def test_title_with_dash_not_excluded(self) -> None:
        excluded, _ = _is_excluded("K-nearest neighbors", {})
        assert not excluded

    def test_very_long_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("A" * 200, {})
        assert not excluded

    def test_title_with_unicode_not_excluded(self) -> None:
        excluded, _ = _is_excluded("Erdos-Renyi model", {})
        assert not excluded

    def test_leading_space_title(self) -> None:
        excluded, _ = _is_excluded(" Machine Learning", {})
        assert not excluded

    def test_three_digit_number_excluded(self) -> None:
        excluded, reason = _is_excluded("123", {})
        assert excluded
        assert reason == "number"

    def test_mixed_alphanumeric_not_digit_only(self) -> None:
        excluded, _ = _is_excluded("HTTP2", {})
        assert not excluded

    def test_single_letter_title_not_excluded(self) -> None:
        excluded, _ = _is_excluded("X", {})
        assert not excluded

    def test_title_with_apostrophe(self) -> None:
        excluded, _ = _is_excluded("Euler's formula", {})
        assert not excluded

    def test_empty_disambiguation_value(self) -> None:
        excluded, reason = _is_excluded("Test", {"disambiguation": ""})
        assert excluded
        assert reason == "disambiguation"

    def test_five_digit_number_excluded(self) -> None:
        excluded, reason = _is_excluded("12345", {})
        assert excluded
        assert reason == "number"

    def test_negative_number_title_not_digit_only(self) -> None:
        excluded, _ = _is_excluded("-42", {})
        assert not excluded

    def test_decimal_number_title_not_digit_only(self) -> None:
        excluded, _ = _is_excluded("3.14", {})
        assert not excluded

    def test_list_of_with_extra_spaces(self) -> None:
        excluded, _ = _is_excluded("List  of things", {})
        assert not excluded

    def test_glossary_prefix_case_sensitive(self) -> None:
        excluded, _ = _is_excluded("glossary of terms", {})
        assert not excluded

    def test_exclusion_first_return_is_bool(self) -> None:
        result = _is_excluded("Test", {})
        assert isinstance(result[0], bool)

    def test_exclusion_second_return_is_str(self) -> None:
        result = _is_excluded("Test", {})
        assert isinstance(result[1], str)
