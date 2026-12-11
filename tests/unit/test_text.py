"""Tests for the tokenizer."""

import json
from pathlib import Path

import pytest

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


class TestLoadStopwords:
    def test_load(self, tmp_path: Path) -> None:
        sw_file = tmp_path / "sw.txt"
        sw_file.write_text("# comment\nthe\nis\n\nof\n")
        result = load_stopwords(str(sw_file))
        assert result == {"the", "is", "of"}

    def test_missing_file(self) -> None:
        result = load_stopwords("/nonexistent/path.txt")
        assert result == set()
