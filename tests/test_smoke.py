"""Build all three dictionaries from the fixtures in tests/data and check
the generated files.

This covers the Python generation step (what `make jmdict.opf` and friends
run), not kindlegen.
"""

import glob
import gzip
import os
import re
import subprocess
import sys
import tarfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data")


def created_date(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return re.search(r"<!-- \w+ created: (\S+) -->", f.read()).group(1)


@pytest.fixture(scope="module")
def output(tmp_path_factory):
    """Pack the fixtures like the real downloads, and run jmdict.py on them."""
    tmp = tmp_path_factory.mktemp("smoke")
    inputs = tmp / "in"
    inputs.mkdir()
    for name, packed in (
        ("JMdict_e.xml", "JMdict_e.gz"),
        ("JMnedict.xml", "JMnedict.xml.gz"),
    ):
        with open(os.path.join(DATA, name), "rb") as src:
            with gzip.open(inputs / packed, "wb") as dst:
                dst.write(src.read())
    for name in ("sentences.csv", "jpn_indices.csv"):
        with tarfile.open(inputs / (name[: -len(".csv")] + ".tar.bz2"), "w:bz2") as tar:
            tar.add(os.path.join(DATA, name), arcname=name)

    out = tmp / "out"
    # Run from the scratch directory, so that nothing can land in the
    # repository.
    subprocess.run(
        [
            sys.executable,
            os.path.join(ROOT, "jmdict.py"),
            "-d",
            "jnc",
            "-s",
            "2",
            "-a",
            "-p",
            "-i",
            "--jmdict",
            str(inputs / "JMdict_e.gz"),
            "--jmnedict",
            str(inputs / "JMnedict.xml.gz"),
            "--tatoeba-sentences",
            str(inputs / "sentences.tar.bz2"),
            "--tatoeba-indices",
            str(inputs / "jpn_indices.tar.bz2"),
            "-o",
            str(out),
        ],
        cwd=tmp,
        check=True,
    )
    return out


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
    [("jmdict", 32), ("jmnedict", 7), ("combined", 39)],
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


# inflections.py doesn't handle these classes yet (see its TODOs), so these
# verbs get no inflected forms. Strict, so that fixing one fails the test
# until its mark is removed.
def unsupported(pos):
    return pytest.mark.xfail(reason=f"inflections.py doesn't handle {pos}", strict=True)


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
        pytest.param("行く", ["行った", "行かない"], marks=unsupported("v5k-s")),
        pytest.param("有る", ["有った"], marks=unsupported("v5r-i")),
        pytest.param("問う", ["問うた", "問わない"], marks=unsupported("v5u-s")),
        pytest.param("下さる", ["下さった", "下さい"], marks=unsupported("v5aru")),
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
