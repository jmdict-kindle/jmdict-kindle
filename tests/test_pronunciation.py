"""Tests for format_pronunciations() in pronunciation.py."""

import pytest

from dictionary import Reading
from pronunciation import format_pronunciations

DROP = "&#42780;"
NASAL = "&#176;"


def fmt(reb, ac, nasal="", nopronounce=""):
    pronunciation = {"ac": ac, "nasalsoundpos": nasal, "nopronouncepos": nopronounce}
    return format_pronunciations(Reading(reb, 0, None, pronunciation))


@pytest.mark.parametrize(
    "reb,ac,expected",
    [
        # "ac" has one digit per character, right-aligned: 0 low, 1 high,
        # 2 high followed by a drop.
        ("さくら", "11", "<u>さ</u>くら [0]"),  # heiban
        ("いのち", "2", f"<u>いの</u>ち<u>{DROP}</u> [3]"),  # odaka
        ("ことば", "12", f"<u>こ</u>とば<u>{DROP}</u> [3]"),
        ("こころ", "20", f"<u>こ</u>こ<u>{DROP}ろ</u> [2]"),  # nakadaka
        ("いのち", "200", f"い<u>{DROP}のち</u> [1]"),  # atamadaka
        # The drop position counts morae, and きょ is one mora (今日 and
        # 醤油 as in ACCDB_unicode.csv).
        ("きょう", "120", f"きょ<u>{DROP}う</u> [1]"),
        ("しょうゆ", "11", "<u>しょ</u>うゆ [0]"),
        ("きって", "020", f"<u>き</u>っ<u>{DROP}て</u> [2]"),
    ],
)
def test_accent(reb, ac, expected):
    assert fmt(reb, ac) == expected


def test_nasal():
    # The second character is nasal.
    assert fmt("かがみ", "11", nasal="2") == f"<u>か</u>が{NASAL}み [0]"


def test_no_pronunciation():
    assert format_pronunciations(Reading("<あ>", 0, None, None)) == "&lt;あ&gt;"
