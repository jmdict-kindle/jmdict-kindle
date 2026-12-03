"""Tests for the JMdict parser in jmdict.py, on small inline documents."""

import gzip

from jmdict import JMdictParser

HEADER = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE JMdict [
<!ENTITY v5k "Godan verb with 'ku' ending">
<!ENTITY n "noun (common) (futsuumeishi)">
<!ENTITY ksb "Kansai-ben">
<!ENTITY v5u "Godan verb with 'u' ending">
<!ENTITY v5u-s "Godan verb with 'u' ending (special class)">
]>
<!-- JMdict created: 2026-01-02 -->
<JMdict>
"""


def parse(tmp_path, body):
    path = tmp_path / "JMdict_e.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(HEADER + body + "</JMdict>\n")
    parser = JMdictParser(path)
    return parser, parser.parse()


def test_entities_and_date(tmp_path):
    parser, entries = parse(
        tmp_path,
        """<entry><k_ele><keb>書く</keb><ke_pri>ichi1</ke_pri></k_ele>
<r_ele><reb>かく</reb><re_pri>ichi1</re_pri></r_ele>
<sense><pos>&v5k;</pos><dial>&ksb;</dial><gloss>to write</gloss></sense></entry>
""",
    )
    assert parser.tokenizer.created == "2026-01-02"
    [entry] = entries
    [sense] = entry.senses
    # POS and dialect go back to their entity names.
    assert sense.pos == ["v5k"]
    assert sense.dial == ["ksb"]
    assert sense.gloss == ["to write"]
    assert [o.value for o in entry.orthos] == ["書く", "かく"]
    assert "書いた" in entry.orthos[0].inflgrps["v5k"]
    assert "かいた" in entry.orthos[1].inflgrps["v5k"]


def test_katakana_is_not_inflected(tmp_path, capsys):
    # The POS doesn't match the る ending, so trying to inflect warns.
    _, [entry] = parse(
        tmp_path,
        """<entry><r_ele><reb>ググる</reb></r_ele><r_ele><reb>ググル</reb></r_ele>
<sense><pos>&v5k;</pos><gloss>to google</gloss></sense></entry>
""",
    )
    warnings = capsys.readouterr().err
    assert "ググる" in warnings
    # The all-katakana spelling is skipped.
    assert "ググル" not in warnings
    assert [o.inflgrps for o in entry.orthos] == [{}, {}]


def test_inflection_group_order(tmp_path):
    # The inflection groups follow the order of the POS in the senses.
    # Both orders in one run: a set would get one of them wrong.
    _, [first, second] = parse(
        tmp_path,
        """<entry><r_ele><reb>いとう</reb></r_ele>
<sense><pos>&v5u;</pos><gloss>a</gloss></sense>
<sense><pos>&v5u-s;</pos><gloss>b</gloss></sense></entry>
<entry><r_ele><reb>とう</reb></r_ele>
<sense><pos>&v5u-s;</pos><pos>&n;</pos><gloss>a</gloss></sense>
<sense><pos>&v5u;</pos><gloss>b</gloss></sense></entry>
""",
    )
    assert list(first.orthos[0].inflgrps) == ["v5u", "v5u-s"]
    assert list(second.orthos[0].inflgrps) == ["v5u-s", "v5u"]


def test_uncommon_kanji_pruning(tmp_path):
    _, [common, rare] = parse(
        tmp_path,
        """<entry><k_ele><keb>外</keb><ke_pri>ichi1</ke_pri></k_ele>
<r_ele><reb>そと</reb><re_pri>ichi1</re_pri></r_ele>
<sense><pos>&n;</pos><gloss>outside</gloss></sense></entry>
<entry><k_ele><keb>外</keb></k_ele><k_ele><keb>他</keb><ke_pri>ichi1</ke_pri></k_ele>
<r_ele><reb>ほか</reb><re_pri>ichi1</re_pri></r_ele>
<sense><pos>&n;</pos><gloss>other</gloss></sense></entry>
""",
    )
    assert [o.value for o in common.orthos] == ["外", "そと"]
    # 外 is a common spelling of そと but not of ほか.
    assert [o.value for o in rare.orthos] == ["他", "ほか"]


def test_max_entries(tmp_path):
    path = tmp_path / "JMdict_e.gz"
    body = "".join(
        f"<entry><r_ele><reb>{kana}</reb></r_ele><sense><gloss>x</gloss></sense></entry>"
        for kana in "あいう"
    )
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(HEADER + body + "</JMdict>\n")
    assert len(JMdictParser(path, max_entries=2).parse()) == 2
