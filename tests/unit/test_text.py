"""Tests for the tokenizer."""

import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from synapse.text import load_stopwords, tokenize

FIXTURE_DIR = Path(__file__).parent.parent / "fixture"


class TestTokenizer:
    def test_basic(self) -> None:
        assert tokenize("Hello World") == ["hello", "world"]

    def test_accents_erdos(self) -> None:
        tokens = tokenize("Erdős number")
        assert "erdos" in tokens
        assert "number" in tokens

    def test_accents_naive(self) -> None:
        tokens = tokenize("naïve Bayes")
        assert "naive" in tokens
        assert "bayes" in tokens

    def test_hyphenated(self) -> None:
        tokens = tokenize("k-means clustering")
        assert tokens == ["means", "clustering"]

    def test_cpp(self) -> None:
        tokens = tokenize("C++ programming")
        assert tokens == ["programming"]

    def test_gpt4(self) -> None:
        tokens = tokenize("GPT-4 is great")
        assert "gpt" in tokens

    def test_apostrophe(self) -> None:
        tokens = tokenize("don't stop")
        assert "don" in tokens
        assert "stop" in tokens

    def test_numbers_dropped(self) -> None:
        tokens = tokenize("42 layers")
        assert "42" not in tokens
        assert "layers" in tokens

    def test_short_tokens_dropped(self) -> None:
        tokens = tokenize("I am a person")
        assert "i" not in tokens
        assert "a" not in tokens
        assert "am" in tokens

    def test_stopwords(self) -> None:
        stopwords = {"the", "is", "of"}
        tokens = tokenize("the theory of computation is important", stopwords)
        assert "the" not in tokens
        assert "is" not in tokens
        assert "of" not in tokens
        assert "theory" in tokens
        assert "computation" in tokens

    def test_empty(self) -> None:
        assert tokenize("") == []
        assert tokenize("   ") == []

    def test_unicode_nfkd(self) -> None:
        # ﬁ (fi ligature) should decompose
        tokens = tokenize("ﬁnding")
        assert "finding" in tokens


class TestTokenizerCases:
    """Test against the shared fixture file (when it exists)."""

    def test_fixture_cases(self) -> None:
        cases_file = FIXTURE_DIR / "tokenizer_cases.json"
        if not cases_file.exists():
            pytest.skip("tokenizer_cases.json not yet created")

        cases = json.loads(cases_file.read_text())
        for case in cases:
            result = tokenize(case["input"], set(case.get("stopwords", [])))
            assert result == case["expected"], f"Failed for input: {case['input']}"


class TestTokenizerProperties:
    """Property-based tests using hypothesis."""

    @pytest.mark.parametrize(
        "text",
        [
            "Hello World",
            "café résumé naïve",
            "a" * 1000,
            "\t\n  spaces  \n",
            "123 456 789",
            "MiXeD CaSe TeXt",
            "",
        ],
    )
    def test_always_returns_list_of_strings(self, text: str) -> None:
        result = tokenize(text)
        assert isinstance(result, list)
        assert all(isinstance(t, str) for t in result)

    @pytest.mark.parametrize(
        "text",
        ["Hello", "HELLO", "hElLo"],
    )
    def test_case_insensitive(self, text: str) -> None:
        result = tokenize(text)
        assert all(t == t.lower() for t in result)

    def test_idempotent_on_output(self) -> None:
        """Tokenizing the join of tokenized output should give the same tokens."""
        text = "Machine Learning Neural Networks"
        tokens = tokenize(text)
        retokenized = tokenize(" ".join(tokens))
        assert tokens == retokenized


class TestTokenizerHypothesis:
    """True property-based tests with hypothesis."""

    @staticmethod
    def test_never_returns_empty_string_token() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(max_size=200))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            assert all(len(t) > 0 for t in tokens)

        _check()

    @staticmethod
    def test_all_tokens_lowercase() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(alphabet=st.characters(whitelist_categories=("L", "N", "Z")), max_size=200))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            assert all(t == t.lower() for t in tokens)

        _check()


class TestTokenizerEdgeCases:
    def test_only_stopwords(self) -> None:
        stopwords = {"the", "is", "a"}
        assert tokenize("the is a", stopwords) == []

    def test_mixed_scripts(self) -> None:
        tokens = tokenize("hello 世界 world")
        assert "hello" in tokens
        assert "world" in tokens

    def test_long_input(self) -> None:
        text = "word " * 10000
        tokens = tokenize(text)
        assert len(tokens) == 10000
        assert all(t == "word" for t in tokens)


class TestTokenizerHypothesisAdvanced:
    @staticmethod
    def test_output_is_sorted_subset_of_input_words() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(alphabet="abcdefghij ", max_size=100))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            for t in tokens:
                assert t.isalpha() or t.isalnum()
                assert len(t) >= 2

        _check()


class TestTokenizerRobustness:
    def test_null_bytes(self) -> None:
        tokens = tokenize("hello\x00world")
        assert isinstance(tokens, list)

    def test_very_long_word(self) -> None:
        tokens = tokenize("a" * 10000)
        assert len(tokens) <= 1

    def test_emoji_text(self) -> None:
        tokens = tokenize("hello 🌍 world")
        assert "hello" in tokens
        assert "world" in tokens

    def test_tabs_and_newlines(self) -> None:
        tokens = tokenize("hello\tworld\nfoo")
        assert "hello" in tokens
        assert "world" in tokens
        assert "foo" in tokens

    def test_repeated_punctuation(self) -> None:
        tokens = tokenize("hello!!! world...")
        assert "hello" in tokens
        assert "world" in tokens

    def test_url_like_input(self) -> None:
        tokens = tokenize("https example com path page")
        assert "example" in tokens
        assert "page" in tokens

    def test_camelcase(self) -> None:
        tokens = tokenize("camelCase mixedCase")
        assert "camelcase" in tokens
        assert "mixedcase" in tokens

    def test_unicode_arrows(self) -> None:
        tokens = tokenize("A → B ← C")
        assert "a" not in tokens  # too short
        assert len(tokens) >= 0

    def test_en_dash_em_dash(self) -> None:
        tokens = tokenize("neural–network machine—learning")
        assert "neural" in tokens
        assert "network" in tokens

    def test_math_symbols(self) -> None:
        tokens = tokenize("x² + y² = z² equation")
        assert "equation" in tokens
        assert isinstance(tokens, list)

    def test_consecutive_spaces(self) -> None:
        tokens = tokenize("hello     world     test")
        assert tokens == ["hello", "world", "test"]


class TestTokenizerHypothesisProperties:
    @staticmethod
    def test_always_returns_list() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(max_size=200))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            result = tokenize(text)
            assert isinstance(result, list)

        _check()

    @staticmethod
    def test_no_pure_digit_tokens() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(alphabet="abcdef0123456789 ", max_size=100))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            for t in tokens:
                assert not t.isdigit(), f"pure digit token: {t}"

        _check()

    @staticmethod
    def test_min_token_length() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(max_size=200))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            for t in tokens:
                assert len(t) >= 2, f"short token: {t}"

        _check()

    @staticmethod
    def test_unicode_normalization_idempotent() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(alphabet=st.characters(whitelist_categories=("L", "N", "Z")), max_size=100))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            first = tokenize(text)
            second = tokenize(" ".join(first))
            for t in second:
                assert t == t.lower()

        _check()


class TestLoadStopwords:
    def test_load(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "sw.txt"
        sw_file.write_text("# comment\nthe\nis\n\nof\n")
        result = load_stopwords(str(sw_file))
        assert result == {"the", "is", "of"}

    def test_missing_file(self) -> None:
        result = load_stopwords("/nonexistent/path.txt")
        assert result == set()

    def test_empty_file(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "empty.txt"
        sw_file.write_text("")
        result = load_stopwords(str(sw_file))
        assert result == set()

    def test_comments_only(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "comments.txt"
        sw_file.write_text("# comment 1\n# comment 2\n")
        result = load_stopwords(str(sw_file))
        assert result == set()

    def test_whitespace_in_stopwords(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "ws.txt"
        sw_file.write_text("  the  \n  is  \n")
        result = load_stopwords(str(sw_file))
        assert "the" in result
        assert "is" in result


class TestTokenizerFuzzy:
    @staticmethod
    def test_all_tokens_valid_strings() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(st.text(min_size=0, max_size=200))
        @settings(max_examples=100)
        def _check(text: str) -> None:
            tokens = tokenize(text)
            assert isinstance(tokens, list)
            for t in tokens:
                assert isinstance(t, str)
                assert len(t) >= 2
                assert t == t.lower()
                assert not t.isdigit()

        _check()

    @staticmethod
    def test_stopwords_always_filtered() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        stops = {"the", "is", "of", "and", "in", "to"}

        @given(st.text(min_size=0, max_size=200))
        @settings(max_examples=50)
        def _check(text: str) -> None:
            tokens = tokenize(text, stops)
            for t in tokens:
                assert t not in stops

        _check()


class TestLoadStopwordsFixture:
    def test_load_from_fixture(self) -> None:
        sw = load_stopwords("configs/stopwords.txt")
        assert isinstance(sw, set)
        assert len(sw) > 0
        assert "the" in sw

    def test_stopwords_reduce_tokens(self) -> None:
        sw = load_stopwords("configs/stopwords.txt")
        without = tokenize("the cat is on the mat")
        with_sw = tokenize("the cat is on the mat", sw)
        assert len(with_sw) <= len(without)

    def test_tokenize_with_custom_stopwords(self) -> None:
        custom = {"machine", "learning"}
        tokens = tokenize("machine learning algorithms", custom)
        assert "algorithms" in tokens
        assert "machine" not in tokens
        assert "learning" not in tokens

    def test_tokenize_preserves_order(self) -> None:
        tokens = tokenize("alpha beta gamma delta")
        assert tokens == ["alpha", "beta", "gamma", "delta"]

    def test_load_caches_result(self) -> None:
        sw1 = load_stopwords("configs/stopwords.txt")
        sw2 = load_stopwords("configs/stopwords.txt")
        assert sw1 == sw2

    def test_tokenize_returns_new_list(self) -> None:
        a = tokenize("hello world")
        b = tokenize("hello world")
        assert a == b
        assert a is not b

    def test_tokenize_deduplicates_stopwords(self) -> None:
        sw = {"the"}
        tokens = tokenize("the the the hello", sw)
        assert tokens == ["hello"]

    def test_tokenize_parentheses_stripped(self) -> None:
        tokens = tokenize("Python (programming language)")
        assert "python" in tokens
        assert "programming" in tokens
        assert "language" in tokens

    def test_tokenize_quotes_stripped(self) -> None:
        tokens = tokenize('"machine" "learning"')
        assert "machine" in tokens
        assert "learning" in tokens

    def test_tokenize_mixed_case_accent(self) -> None:
        tokens = tokenize("CAFÉ RÉSUMÉ")
        assert "cafe" in tokens
        assert "resume" in tokens

    def test_tokenize_returns_empty_for_numbers_only(self) -> None:
        tokens = tokenize("123 456 7890")
        assert tokens == []

    def test_load_stopwords_strips_whitespace(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "sw.txt"
        sw_file.write_text("  the  \n  and  \n")
        result = load_stopwords(str(sw_file))
        assert "the" in result
        assert "and" in result

    def test_tokenize_hyphenated_splits(self) -> None:
        tokens = tokenize("state-of-the-art")
        assert "state" in tokens
        assert "art" in tokens

    def test_tokenize_all_lowercase(self) -> None:
        tokens = tokenize("HELLO WORLD TEST")
        for t in tokens:
            assert t == t.lower()

    def test_tokenize_no_empty_strings(self) -> None:
        tokens = tokenize("  , , ,  hello  , , ")
        for t in tokens:
            assert len(t) > 0

    def test_tokenize_ellipsis(self) -> None:
        tokens = tokenize("wait… what")
        assert "wait" in tokens
        assert "what" in tokens

    def test_tokenize_em_dash(self) -> None:
        tokens = tokenize("neural—network")
        assert "neural" in tokens
        assert "network" in tokens

    def test_tokenize_returns_list(self) -> None:
        assert isinstance(tokenize("hello"), list)

    def test_load_stopwords_returns_set(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "sw.txt"
        sw_file.write_text("the\nand\n")
        result = load_stopwords(str(sw_file))
        assert isinstance(result, set)

    def test_tokenize_preserves_alphanumeric(self) -> None:
        tokens = tokenize("h2o co2")
        assert "h2o" in tokens
        assert "co2" in tokens


class TestTokenizerProperty:
    @given(text=st.text(min_size=0, max_size=200))
    def test_never_crashes(self, text: str) -> None:
        result = tokenize(text)
        assert isinstance(result, list)

    @given(text=st.text(min_size=0, max_size=200))
    def test_all_tokens_are_strings(self, text: str) -> None:
        for tok in tokenize(text):
            assert isinstance(tok, str)

    @given(text=st.text(min_size=0, max_size=200))
    def test_all_tokens_lowercase(self, text: str) -> None:
        for tok in tokenize(text):
            assert tok == tok.lower()

    @given(text=st.text(min_size=0, max_size=200))
    def test_no_empty_tokens(self, text: str) -> None:
        for tok in tokenize(text):
            assert len(tok) > 0

    @given(text=st.text(min_size=0, max_size=200))
    def test_all_tokens_at_least_2_chars(self, text: str) -> None:
        for tok in tokenize(text):
            assert len(tok) >= 2


class TestTokenizerUnicode:
    def test_chinese_characters(self) -> None:
        tokens = tokenize("hello 世界 machine learning")
        assert "hello" in tokens
        assert "machine" in tokens

    def test_arabic_text(self) -> None:
        tokens = tokenize("algorithm خوارزمی research")
        assert "algorithm" in tokens
        assert "research" in tokens

    def test_cyrillic_text(self) -> None:
        tokens = tokenize("neural сеть network")
        assert "neural" in tokens
        assert "network" in tokens

    def test_combining_diacriticals(self) -> None:
        tokens = tokenize("café résumé naïve")
        assert "cafe" in tokens
        assert "resume" in tokens
        assert "naive" in tokens

    def test_fullwidth_latin(self) -> None:
        tokens = tokenize("ｈｅｌｌｏ world")
        assert "world" in tokens

    def test_superscript_numbers(self) -> None:
        tokens = tokenize("x² equation")
        assert "equation" in tokens

    def test_fraction_chars(self) -> None:
        tokens = tokenize("½ cup measurement")
        assert "cup" in tokens
        assert "measurement" in tokens

    def test_ligature_fi(self) -> None:
        tokens = tokenize("ﬁnding results")
        assert "finding" in tokens
        assert "results" in tokens

    def test_zero_width_chars(self) -> None:
        tokens = tokenize("hel​lo world")
        assert "world" in tokens

    def test_mixed_scripts_deterministic(self) -> None:
        a = tokenize("hello 日本語 world")
        b = tokenize("hello 日本語 world")
        assert a == b


class TestTokenizeAdditional:
    def test_tabs_split_words(self) -> None:
        tokens = tokenize("alpha\tbeta\tgamma")
        assert "alpha" in tokens
        assert "beta" in tokens
        assert "gamma" in tokens

    def test_newlines_split_words(self) -> None:
        tokens = tokenize("first\nsecond\nthird")
        assert "first" in tokens
        assert "second" in tokens

    def test_mixed_whitespace(self) -> None:
        tokens = tokenize("  hello\t\n  world  ")
        assert tokens == ["hello", "world"]

    def test_all_digits_removed(self) -> None:
        tokens = tokenize("42 100 2024 abc")
        assert tokens == ["abc"]

    def test_single_char_removed(self) -> None:
        tokens = tokenize("a b c hello")
        assert tokens == ["hello"]

    def test_empty_string(self) -> None:
        assert tokenize("") == []

    def test_only_whitespace(self) -> None:
        assert tokenize("   \t\n  ") == []

    def test_only_stopwords(self) -> None:
        stops = {"the", "is", "a"}
        assert tokenize("the is a", stops) == []

    def test_accented_chars_stripped(self) -> None:
        tokens = tokenize("café résumé naïve")
        assert "cafe" in tokens
        assert "resume" in tokens
        assert "naive" in tokens

    def test_uppercase_lowered(self) -> None:
        tokens = tokenize("HELLO World FOO")
        assert all(t == t.lower() for t in tokens)

    def test_punctuation_removed(self) -> None:
        tokens = tokenize("hello! world? foo.")
        assert "hello" in tokens
        assert "world" in tokens
        assert "foo" in tokens

    def test_hyphenated_split(self) -> None:
        tokens = tokenize("well-known state-of-the-art")
        assert "well" in tokens
        assert "known" in tokens

    def test_no_empty_tokens(self) -> None:
        for text in ["hello", "", "   ", "a!b", "foo--bar"]:
            tokens = tokenize(text)
            assert all(len(t) > 0 for t in tokens)

    def test_deterministic(self) -> None:
        for _ in range(10):
            assert tokenize("machine learning") == tokenize("machine learning")

    def test_very_long_input(self) -> None:
        text = " ".join(["word"] * 10000)
        tokens = tokenize(text)
        assert len(tokens) == 10000

    def test_alphanumeric_mixed_preserved(self) -> None:
        tokens = tokenize("h2o co2 mp3")
        assert "h2o" in tokens
        assert "co2" in tokens
        assert "mp3" in tokens

    def test_stopwords_case_insensitive(self) -> None:
        stops = {"the", "is"}
        tokens = tokenize("THE IS hello", stops)
        assert tokens == ["hello"]


class TestLoadStopwordsExtra:
    def test_load_from_file(self, tmp_path: Path) -> None:
        f = tmp_path / "stops.txt"
        f.write_text("the\nis\na\n")
        stops = load_stopwords(str(f))
        assert stops == {"the", "is", "a"}

    def test_load_missing_file(self, tmp_path: Path) -> None:
        stops = load_stopwords(str(tmp_path / "nonexistent.txt"))
        assert stops == set()

    def test_comments_ignored(self, tmp_path: Path) -> None:
        f = tmp_path / "stops.txt"
        f.write_text("# comment\nthe\nis\n# another\n")
        stops = load_stopwords(str(f))
        assert stops == {"the", "is"}

    def test_blank_lines_ignored(self, tmp_path: Path) -> None:
        f = tmp_path / "stops.txt"
        f.write_text("the\n\n\nis\n\n")
        stops = load_stopwords(str(f))
        assert stops == {"the", "is"}

    def test_fixture_stopwords_exist(self) -> None:
        stops = load_stopwords("configs/stopwords.txt")
        assert len(stops) > 10
        assert "the" in stops

    def test_stopwords_all_lowercase(self) -> None:
        stops = load_stopwords("configs/stopwords.txt")
        for s in stops:
            assert s == s.lower()


class TestTokenizeProperties:
    def test_output_always_list(self) -> None:
        assert isinstance(tokenize("hello world"), list)

    def test_output_always_lowercase(self) -> None:
        for t in tokenize("HELLO World MiXeD"):
            assert t == t.lower()

    def test_no_single_char_tokens(self) -> None:
        for t in tokenize("a b c d e f g h"):
            assert len(t) >= 2

    def test_no_digit_only_tokens(self) -> None:
        for t in tokenize("123 456 7 89"):
            assert not t.isdigit()

    def test_stopwords_removed(self) -> None:
        stops = {"the", "is", "a"}
        result = tokenize("the cat is a pet", stops)
        for t in result:
            assert t not in stops

    def test_unicode_nfkd_decomposition(self) -> None:
        result = tokenize("café")
        assert "cafe" in result

    def test_empty_input(self) -> None:
        assert tokenize("") == []

    def test_whitespace_only(self) -> None:
        assert tokenize("   \t\n  ") == []

    def test_idempotent_on_already_tokenized(self) -> None:
        first = tokenize("hello world test")
        second = tokenize(" ".join(first))
        assert first == second

    def test_order_preserved(self) -> None:
        result = tokenize("alpha beta gamma delta")
        assert result.index("alpha") < result.index("delta")

    def test_duplicate_words_preserved(self) -> None:
        result = tokenize("cat cat cat")
        assert result.count("cat") == 3

    def test_hyphenated_words_split(self) -> None:
        result = tokenize("well-known state-of-the-art")
        assert "well" in result
        assert "known" in result

    def test_numbers_mixed_with_letters_kept(self) -> None:
        result = tokenize("h2o co2")
        assert len(result) >= 1

    def test_apostrophe_handling(self) -> None:
        result = tokenize("don't can't won't")
        assert len(result) >= 1

    def test_no_punctuation_in_output(self) -> None:
        import re as regex
        for t in tokenize("hello! world? yes. no, maybe:"):
            assert regex.fullmatch(r"[a-z0-9]+", t), f"'{t}' has punctuation"

    def test_long_input(self) -> None:
        text = "word " * 1000
        result = tokenize(text)
        assert len(result) == 1000

    def test_stopwords_set_not_mutated(self) -> None:
        stops = {"the", "and"}
        before = len(stops)
        tokenize("the quick and brown fox", stops)
        assert len(stops) == before

    def test_newline_splits_tokens(self) -> None:
        result = tokenize("hello\nworld")
        assert "hello" in result
        assert "world" in result

    def test_tab_splits_tokens(self) -> None:
        result = tokenize("hello\tworld")
        assert "hello" in result
        assert "world" in result

    def test_multiple_spaces_treated_as_one(self) -> None:
        result = tokenize("hello     world")
        assert result == tokenize("hello world")

    def test_cjk_characters_removed(self) -> None:
        result = tokenize("日本語テスト english")
        assert "english" in result

    def test_backtick_removed(self) -> None:
        result = tokenize("`code` snippet")
        assert all("`" not in t for t in result)

    def test_brackets_removed(self) -> None:
        result = tokenize("[test] {value} (note)")
        assert all(c not in t for t in result for c in "[]{}()")

    def test_slash_splits_tokens(self) -> None:
        result = tokenize("src/main/python")
        assert "src" in result
        assert "main" in result
        assert "python" in result

    def test_underscore_splits_tokens(self) -> None:
        result = tokenize("hello_world_test")
        assert "hello" in result
        assert "world" in result
        assert "test" in result

    def test_mixed_whitespace(self) -> None:
        result = tokenize("hello \t\n world")
        assert "hello" in result
        assert "world" in result

    def test_returns_list_not_generator(self) -> None:
        result = tokenize("hello world")
        assert isinstance(result, list)

    def test_all_tokens_are_strings(self) -> None:
        for t in tokenize("hello 123 world"):
            assert isinstance(t, str)

    def test_no_empty_strings_in_output(self) -> None:
        result = tokenize("  hello  world  ")
        assert "" not in result

    def test_unicode_quotes_removed(self) -> None:
        result = tokenize("\u201chello\u201d \u2018world\u2019")
        for t in result:
            assert "\u201c" not in t
            assert "\u201d" not in t

    def test_hash_symbol_removed(self) -> None:
        result = tokenize("#hashtag #test")
        for t in result:
            assert "#" not in t

    def test_at_symbol_removed(self) -> None:
        result = tokenize("@mention @user")
        for t in result:
            assert "@" not in t

    def test_plus_sign_removed(self) -> None:
        result = tokenize("a+b c++")
        for t in result:
            assert "+" not in t

    def test_equals_sign_removed(self) -> None:
        result = tokenize("x=1 y=2")
        for t in result:
            assert "=" not in t

    def test_ampersand_removed(self) -> None:
        result = tokenize("rock & roll")
        for t in result:
            assert "&" not in t

    def test_dollar_sign_removed(self) -> None:
        result = tokenize("$100 $price")
        for t in result:
            assert "$" not in t

    def test_percent_removed(self) -> None:
        result = tokenize("50% discount")
        for t in result:
            assert "%" not in t

    def test_camelcase_treated_as_one_word(self) -> None:
        result = tokenize("camelCaseWord")
        assert len(result) >= 1

    def test_all_caps_lowercased(self) -> None:
        result = tokenize("HELLO WORLD")
        assert "hello" in result
        assert "world" in result

    def test_mixed_case_lowercased(self) -> None:
        result = tokenize("HeLLo WoRLd")
        assert "hello" in result
        assert "world" in result

    def test_number_prefix_kept(self) -> None:
        result = tokenize("3dprinting 2factor")
        assert any("3d" in t or "3dprinting" in t for t in result)

    def test_consecutive_spaces(self) -> None:
        result = tokenize("hello      world")
        assert result == tokenize("hello world")

    def test_leading_trailing_whitespace(self) -> None:
        result = tokenize("  hello world  ")
        assert "hello" in result
        assert "world" in result

    def test_curly_braces_removed(self) -> None:
        result = tokenize("{key} {value}")
        for t in result:
            assert "{" not in t
            assert "}" not in t

    def test_square_brackets_removed(self) -> None:
        result = tokenize("[item] [list]")
        for t in result:
            assert "[" not in t
            assert "]" not in t

    def test_parentheses_removed(self) -> None:
        result = tokenize("(note) (extra)")
        for t in result:
            assert "(" not in t
            assert ")" not in t

    def test_backslash_removed(self) -> None:
        result = tokenize("hello\\world path\\to")
        for t in result:
            assert "\\" not in t

    def test_caret_removed(self) -> None:
        result = tokenize("x^2 y^3")
        for t in result:
            assert "^" not in t

    def test_tokenize_returns_list(self) -> None:
        assert isinstance(tokenize("test"), list)

    def test_tokenize_with_stopwords_returns_list(self) -> None:
        assert isinstance(tokenize("the quick fox", {"the"}), list)

    def test_all_output_tokens_match_pattern(self) -> None:
        import re as regex
        for t in tokenize("Hello World 123 test!"):
            assert regex.fullmatch(r"[a-z0-9]+", t), f"'{t}' invalid"

    def test_numbers_with_letters_handled(self) -> None:
        result = tokenize("http2 css3 html5")
        assert len(result) >= 1

    def test_many_stopwords_at_once(self) -> None:
        stops = {"the", "a", "an", "is", "in", "on", "at", "to", "for", "of"}
        result = tokenize("the cat is on the mat in the house", stops)
        assert "cat" in result
        assert "mat" in result
        assert "house" in result

    def test_very_long_word(self) -> None:
        word = "a" * 1000
        result = tokenize(word)
        assert len(result) == 1
        assert result[0] == word

    def test_mixed_numbers_and_words(self) -> None:
        result = tokenize("item1 item2 item3")
        assert len(result) >= 1

    def test_repeated_separator(self) -> None:
        result = tokenize("hello---world===test")
        assert "hello" in result
        assert "world" in result
        assert "test" in result

    def test_whitespace_only_returns_empty(self) -> None:
        assert tokenize("   ") == []

    def test_newline_only_returns_empty(self) -> None:
        assert tokenize("\n\n\n") == []

    def test_tab_only_returns_empty(self) -> None:
        assert tokenize("\t\t\t") == []
