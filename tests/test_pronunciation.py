"""Tests for format_pronunciations() in pronunciation.py."""

import pytest

from dictionary import Reading
from pronunciation import format_pronunciations

H = '<span class="h">'
L = '<span class="l">'
DROP = "&#42780;"
NASAL = '<span class="nas">&#176;</span>'


def fmt(reb, ac, nasal="", nopronounce=""):
    pronunciation = {"ac": ac, "nasalsoundpos": nasal, "nopronouncepos": nopronounce}
    return format_pronunciations(Reading(reb, 0, None, pronunciation))


@pytest.mark.parametrize(
    "reb,ac,expected",
    [
        # "ac" has one digit per character, right-aligned: 0 low, 1 high,
        # 2 high followed by a drop.
        ("さくら", "11", f"{L}さ</span>{H}くら</span> [0]"),  # heiban
        ("いのち", "2", f"{L}いの</span>{H}ち</span>{L}{DROP}</span> [3]"),  # odaka
        ("ことば", "12", f"{L}こ</span>{H}とば</span>{L}{DROP}</span> [3]"),
        ("こころ", "20", f"{L}こ</span>{H}こ</span>{L}{DROP}ろ</span> [2]"),  # nakadaka
        ("いのち", "200", f"{H}い</span>{L}{DROP}のち</span> [1]"),  # atamadaka
        # The drop position counts morae, and きょ is one mora (今日 and
        # 醤油 as in ACCDB_unicode.csv).
        ("きょう", "120", f"{H}きょ</span>{L}{DROP}う</span> [1]"),
        ("しょうゆ", "11", f"{L}しょ</span>{H}うゆ</span> [0]"),
        ("きって", "020", f"{L}き</span>{H}っ</span>{L}{DROP}て</span> [2]"),
    ],
)
def test_accent(reb, ac, expected):
    assert fmt(reb, ac) == expected


def test_nasal():
    # The second character is nasal.
    assert fmt("かがみ", "11", nasal="2") == (f"{L}か</span>{H}が{NASAL}み</span> [0]")


def test_no_pronunciation():
    assert format_pronunciations(Reading("<あ>", 0, None, None)) == "&lt;あ&gt;"
