"""Tests for kana.py."""

import pytest

from kana import is_hiragana, is_kana, is_katakana


@pytest.mark.parametrize(
    "word,hiragana,katakana,kana",
    [
        ("ひらがな", True, False, True),
        ("カタカナ", False, True, True),
        ("コーヒー", False, True, True),  # ー is in the katakana block
        ("ひらカタ", False, False, True),
        ("漢字", False, False, False),
        ("食べる", False, False, False),
        ("abc", False, False, False),
    ],
)
def test_kana(word, hiragana, katakana, kana):
    assert is_hiragana(word) == hiragana
    assert is_katakana(word) == katakana
    assert is_kana(word) == kana
