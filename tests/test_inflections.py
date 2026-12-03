"""Table-driven tests for inflections.inflect()."""

import pytest

from inflections import InflectionError, inflect

# For each class, a dictionary form and the forms it must produce, by the
# name inflect() gives them. Only a selection of the forms is checked.
CASES = [
    (
        "adj-i",
        "高い",
        {
            "nominal": "高く",
            "past": "高かった",
            "negative": "高くない",
            "participle": "高くて",
            "provisional-conditional": "高ければ",
            "noun": "高さ",
        },
    ),
    (
        "v1",
        "食べる",
        {
            "nominal": "食べ",
            "past": "食べた",
            "negative": "食べない",
            "participle": "食べて",
            "potential": "食べれる",
            "passive": "食べられる",
            "causative": "食べさせる",
            "provisional-conditional": "食べれば",
            "imperative": "食べろ",
            "volitional": "食べよう",
            "polite": "食べます",
            "negative-past": "食べなかった",
            "conditional": "食べたら",
            "wish": "食べたい",
        },
    ),
    (
        "v5b",
        "遊ぶ",
        {"past": "遊んだ", "negative": "遊ばない", "volitional": "遊ぼう"},
    ),
    (
        "v5g",
        "泳ぐ",
        {"past": "泳いだ", "participle": "泳いで", "negative": "泳がない"},
    ),
    (
        "v5k",
        "書く",
        {
            "nominal": "書き",
            "past": "書いた",
            "negative": "書かない",
            "participle": "書いて",
            "potential": "書ける",
            "passive": "書かれる",
            "causative": "書かせる",
            "provisional-conditional": "書けば",
            "imperative": "書け",
            "volitional": "書こう",
            "polite": "書きます",
        },
    ),
    ("v5m", "読む", {"past": "読んだ", "negative": "読まない", "volitional": "読もう"}),
    ("v5n", "死ぬ", {"past": "死んだ", "negative": "死なない", "volitional": "死のう"}),
    ("v5r", "帰る", {"past": "帰った", "negative": "帰らない", "volitional": "帰ろう"}),
    (
        "v5s",
        "話す",
        {
            "nominal": "話し",
            "past": "話した",
            "negative": "話さない",
            "participle": "話して",
            "potential": "話せる",
            "imperative": "話せ",
            "volitional": "話そう",
        },
    ),
    ("v5t", "待つ", {"past": "待った", "negative": "待たない", "volitional": "待とう"}),
    ("v5u", "買う", {"past": "買った", "negative": "買わない", "volitional": "買おう"}),
    (
        "vk",
        "来る",
        {
            "past": "来た",
            "negative": "来ない",
            "provisional-conditional": "来れば",
            "imperative": "来い",
            "volitional": "来よう",
        },
    ),
    (
        "vk",
        "くる",
        {
            "past": "きた",
            "negative": "こない",
            "provisional-conditional": "くれば",
            "imperative": "こい",
        },
    ),
    (
        "vs-i",
        "する",
        {
            "past": "した",
            "negative": "しない",
            "potential": "できる",
            "passive": "される",
            "provisional-conditional": "すれば",
            "imperative": "しろ",
            "volitional": "しよう",
        },
    ),
    ("vs-i", "勉強為る", {"past": "勉強為た", "negative": "勉強為ない"}),
    (
        "adj-ix",
        "いい",
        {
            "past": "よかった",
            "negative": "よくない",
            "provisional-conditional": "よければ",
        },
    ),
    ("adj-ix", "気持ち良い", {"past": "気持ち良かった", "participle": "気持ち良くて"}),
    (
        "v1-s",
        "くれる",
        {"past": "くれた", "negative": "くれない", "imperative": "くれ"},
    ),
    (
        "v5aru",
        "下さる",
        {
            "past": "下さった",
            "negative": "下さらない",
            "imperative": "下さい",
            "polite-aru": "下さいます",
        },
    ),
    (
        "v5k-s",
        "行く",
        {
            "nominal": "行き",
            "past": "行った",
            "participle": "行って",
            "negative": "行かない",
            "conditional": "行ったら",
            "volitional": "行こう",
        },
    ),
    (
        "v5r-i",
        "有る",
        {
            "past": "有った",
            "participle": "有って",
            "polite": "有ります",
            "negative-polite": "有りません",
            "negative": None,
        },
    ),
    (
        "v5r-i",
        "ことがある",
        {
            "past": "ことがあった",
            "negative": "ことがない",
            "negative-past": "ことがなかった",
        },
    ),
    (
        "v5u-s",
        "問う",
        {
            "past": "問うた",
            "participle": "問うて",
            "negative": "問わない",
            "volitional": "問おう",
        },
    ),
    (
        "vs-s",
        "愛する",
        {
            "past": "愛した",
            "negative": "愛さない",
            "negative-shi": "愛しない",
            "potential": "愛せる",
            "passive": "愛される",
            "volitional": "愛そう",
            "polite": "愛します",
        },
    ),
    (
        "vz",
        "演ずる",
        {
            "past": "演じた",
            "negative": "演じない",
            "potential": "演じられる",
            "provisional-conditional": "演ずれば",
            "volitional": "演じよう",
            "polite": "演じます",
        },
    ),
]


def test_v5r_i_has_no_bare_negative():
    # A bare ない would take over lookups of the adjective ない.
    for form in inflect("ある", "v5r-i").values():
        assert not form.startswith("な")


@pytest.mark.parametrize(
    "pos,dict_form,forms", CASES, ids=[f"{pos}-{word}" for pos, word, _ in CASES]
)
def test_inflect(pos, dict_form, forms):
    infl = inflect(dict_form, pos)
    assert {name: infl.get(name) for name in forms} == forms


@pytest.mark.parametrize("pos", ["n", "adj-na", "adv", "exp"])
def test_no_inflections(pos):
    assert inflect("静か", pos) == {}


@pytest.mark.parametrize(
    "pos,dict_form",
    [("v5k", "書る"), ("v1", "食べく"), ("adj-i", "静か"), ("vk", "行く")],
)
def test_wrong_ending(pos, dict_form):
    with pytest.raises(InflectionError):
        inflect(dict_form, pos)
