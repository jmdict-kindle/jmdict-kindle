"""Build all three dictionaries from the fixtures in tests/data and check
the generated files.

This covers the Python generation step (what `make jmdict.opf` and friends
run), not kindlegen. The `output` fixture, in conftest.py, does the build.
"""

import glob
import os
import re

import pytest
from conftest import DATA


def created_date(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return re.search(r"<!-- \w+ created: (\S+) -->", f.read()).group(1)


def entries(output, dictionary):
    """The <idx:entry> elements of a dictionary, as minified HTML."""
    html = ""
    for path in sorted(glob.glob(str(output / f"entry-{dictionary}-*.html"))):
        with open(path, encoding="utf-8") as f:
            html += f.read()
    return re.findall(r"<idx:entry.*?</idx:entry>", html, re.DOTALL)


def orthos(entry):
    # htmlmin drops the quotes around attribute values.
    return re.findall(r"<idx:orth value=\"?([^\" />]+)", entry)


def iforms(entry):
    return re.findall(r"<idx:iform [^>]*value=\"?([^\" />]+)", entry)


def find_entry(entries, ortho):
    matches = [entry for entry in entries if ortho in orthos(entry)]
    assert len(matches) == 1, f"{len(matches)} entries for {ortho}"
    return matches[0]


@pytest.mark.parametrize(
    "dictionary,count",
    [("jmdict", 37), ("jmnedict", 7), ("combined", 44)],
)
def test_opf(output, dictionary, count):
    with open(output / f"{dictionary}.opf", encoding="utf-8") as f:
        opf = f.read()

    # Every file the .opf lists that the generator writes exists.
    for href in re.findall(r'href="([^"]+)"', opf):
        if href.startswith("entry-") or href.endswith("-cover.jpg"):
            assert (output / href).exists(), href

    if dictionary == "jmnedict":
        date = created_date("JMnedict.xml")
    elif dictionary == "jmdict":
        date = created_date("JMdict_e.xml")
    else:
        date = max(created_date("JMdict_e.xml"), created_date("JMnedict.xml"))
    assert f"<dc:Date>{date}</dc:Date>" in opf

    assert len(entries(output, dictionary)) == count


@pytest.mark.parametrize(
    "headword,forms",
    [
        ("食べる", ["食べた", "食べない", "食べます", "食べて"]),  # v1
        ("書く", ["書いた", "書かない", "書きます"]),  # v5k
        ("泳ぐ", ["泳いだ", "泳がない"]),  # v5g
        ("話す", ["話した", "話さない"]),  # v5s
        ("待つ", ["待った", "待たない"]),  # v5t
        ("死ぬ", ["死んだ", "死なない"]),  # v5n
        ("遊ぶ", ["遊んだ", "遊ばない"]),  # v5b
        ("読む", ["読んだ", "読まない"]),  # v5m
        ("帰る", ["帰った", "帰らない"]),  # v5r
        ("買う", ["買った", "買わない"]),  # v5u
        ("来る", ["来た", "来ない"]),  # vk
        ("する", ["した", "しない"]),  # vs-i
        ("高い", ["高かった", "高くない"]),  # adj-i
        ("行く", ["行った", "行かない"]),  # v5k-s
        ("有る", ["有った", "有ります"]),  # v5r-i
        ("問う", ["問うた", "問わない"]),  # v5u-s
        ("下さる", ["下さった", "下さい", "下さいます"]),  # v5aru
        ("いらっしゃる", ["いらっしゃった", "いらっしゃい"]),  # v5aru
        ("呉れる", ["呉れた", "呉れ"]),  # v1-s
        ("愛する", ["愛した", "愛さない", "愛しない"]),  # vs-s
        ("演ずる", ["演じた", "演じない"]),  # vz
        ("気持ちいい", ["気持ちよかった", "気持ちよくない"]),  # adj-ix
        ("気持ち良い", ["気持ち良かった"]),  # adj-ix
    ],
)
def test_inflections(output, headword, forms):
    entry = find_entry(entries(output, "jmdict"), headword)
    assert set(forms) <= set(iforms(entry))


def test_uncommon_kanji_pruning(output):
    jmdict = entries(output, "jmdict")
    # 外 is a priority spelling of そと, so it is dropped from ほか, where it
    # is not.
    assert "外" in orthos(find_entry(jmdict, "そと"))
    assert "外" not in orthos(find_entry(jmdict, "ほか"))
    assert "他" in orthos(find_entry(jmdict, "ほか"))


def test_enrichment(output):
    jmdict = entries(output, "jmdict")
    html = "".join(jmdict)
    # Pitch accent (low/high spans) and example sentences.
    assert "class=l" in html or 'class="l"' in html
    assert "class=sen" in html or 'class="sen"' in html
    # No entry has more sentences than asked for.
    for entry in jmdict:
        assert len(re.findall(r"class=\"?sen\b", entry)) <= 2


def test_names(output):
    jmnedict = entries(output, "jmnedict")
    for name in ("田中", "太郎", "東京", "任天堂", "ジョン"):
        find_entry(jmnedict, name)


@pytest.mark.parametrize("dictionary", ["jmdict", "jmnedict", "combined"])
def test_cover(output, dictionary):
    from PIL import Image

    with Image.open(output / f"{dictionary}-cover.jpg") as cover:
        # A grayscale JPEG: Kindle doesn't show thumbnails for PNG covers.
        assert cover.format == "JPEG"
        assert cover.mode == "L"
        assert cover.size == (768, 1024)
