"""Tests for the Entry type and the entry order in dictionary.py."""

import pytest

from dictionary import NAME_ENTRY, Entry, Kanji, Ortho, Reading, sort_function


def entry(*orthos, entry_type=None, kanji_rank=None, reading_rank=1):
    """An entry with the given spellings, kanji first."""
    kanjis = [Kanji(o, kanji_rank) for o in orthos if kanji_rank is not None][:1]
    readings = [Reading(orthos[-1], reading_rank, None, None)]
    kwargs = {} if entry_type is None else {"entry_type": entry_type}
    return Entry([], [Ortho(o, 0, {}) for o in orthos], kanjis, readings, **kwargs)


@pytest.mark.parametrize(
    "orthos,headword,section",
    [
        (["食べる", "たべる"], "たべる", "た"),  # the first kana spelling
        (["今日", "きょう"], "きょう", "きょ"),  # small kana join the section
        (["ジャム"], "ジャム", "ジャ"),
        (["っと"], "と", "と"),  # a leading っ is dropped
        (["漢字"], "漢字", "漢"),  # no kana spelling
    ],
)
def test_headword_and_section(orthos, headword, section):
    e = entry(*orthos)
    assert e.headword == headword
    assert e.section == section


def test_sort_order():
    common = entry("見る", "みる", kanji_rank=0)
    rare = entry("看る", "みる", kanji_rank=1)
    name = entry("あ", entry_type=NAME_ENTRY, reading_rank=0)
    # Vocabulary before names, and common entries first.
    assert sorted([name, rare, common], key=sort_function) == [common, rare, name]
