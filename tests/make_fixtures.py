#!/usr/bin/env python3
"""Extract the small test fixtures in tests/data from the full downloads.

Run it from the repository root after `make JMdict_e.gz JMnedict.xml.gz
sentences.tar.bz2 jpn_indices.tar.bz2`:

    python3 tests/make_fixtures.py

It keeps each XML file's header (the DTD, whose entity declarations the
parser needs, and the "created" comment) and only the entries whose
headword is listed below. From Tatoeba it keeps a few indexed sentences
for those entries' spellings, plus the Japanese and English sentences
they point to.
"""

import argparse
import csv
import gzip
import os
import re
import sys
import tarfile

# Headwords (the first kanji spelling, or the first reading if there is no
# kanji) of the JMdict entries to keep.  Chosen to cover each inflection
# class, adjectives, nouns that take する, katakana words, dialect and
# usage tags, restricted readings, and the uncommon-kanji pruning (外 is a
# non-priority spelling of ほか, but a priority spelling of そと).
JMDICT_HEADWORDS = [
    # verbs
    "食べる",  # v1
    "書く",  # v5k
    "行く",  # v5k-s
    "泳ぐ",  # v5g
    "話す",  # v5s
    "待つ",  # v5t
    "死ぬ",  # v5n
    "遊ぶ",  # v5b
    "読む",  # v5m
    "帰る",  # v5r
    "有る",  # v5r-i
    "買う",  # v5u
    "問う",  # v5u-s
    "下さる",  # v5aru
    "来る",  # vk
    "為る",  # vs-i
    "愛する",  # vs-s
    "演ずる",  # vz
    "呉れる",  # v1-s
    "居らっしゃる",  # v5aru
    "勉強",  # n, vs
    # adjectives
    "高い",  # adj-i
    "良い",  # adj-i
    "気持ちいい",  # adj-ix
    "静か",  # adj-na
    # katakana and kana-only words
    "テレビ",
    "コンピュータ",
    "大きに",  # Kansai dialect
    # common words with several readings
    "日本",
    "今日",
    # restricted readings (re_restr)
    "汚す",
    "果物",
    # the uncommon-kanji pruning
    "外",
    "他",
]

# Headwords of the JMnedict entries to keep: surnames, given names, places,
# a company and a katakana name.  Only the first entry for each is kept, as
# names often have many.
JMNEDICT_HEADWORDS = [
    "田中",
    "太郎",
    "花子",
    "東京",
    "大阪",
    "任天堂",
    "ジョン",
]

# How many indexed sentences to keep for each spelling.
SENTENCES_PER_WORD = 3


def read_entries(path, root):
    """Split a JMdict-style file into its header, entries and footer."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        text = f.read()
    start = text.index(f"<{root}>\n") + len(f"<{root}>\n")
    end = text.rindex(f"</{root}>")
    header, body, footer = text[:start], text[start:end], text[end:]
    entries = re.findall(r"<entry>\n.*?</entry>\n", body, re.DOTALL)
    return header, entries, footer


def headword(entry):
    mo = re.search(r"<keb>(.*?)</keb>", entry) or re.search(r"<reb>(.*?)</reb>", entry)
    return mo.group(1)


def spellings(entry):
    return re.findall(r"<[kr]eb>(.*?)</[kr]eb>", entry)


def extract_xml(source, root, headwords, output, first_only=False):
    header, entries, footer = read_entries(source, root)
    kept = []
    seen = set()
    for entry in entries:
        word = headword(entry)
        if word in headwords and not (first_only and word in seen):
            kept.append(entry)
            seen.add(word)
    missing = set(headwords) - {headword(entry) for entry in kept}
    if missing:
        sys.exit(f"error: no {root} entries for {', '.join(sorted(missing))}")
    with open(output, "w", encoding="utf-8") as f:
        f.write(header + "".join(kept) + footer)
    sys.stderr.write(f"{output}: {len(kept)} entries\n")
    return kept


def read_lines(path, name):
    """Read a CSV from a Tatoeba archive, as lines ending in "\\n".

    Split on "\\n" only, as linecache does: some sentences contain other
    characters that str.splitlines() treats as line breaks."""
    with tarfile.open(path, "r:bz2") as tar:
        text = tar.extractfile(name).read().decode("utf-8")
    return [line + "\n" for line in text.split("\n")[:-1]]


def index_keywords(index):
    # The same parsing as exampleSentences.py: each keyword is the leading
    # word characters, before any reading, form, sense number or ~.
    for keyword in index.split(" "):
        mo = re.match(r".+?(?=\W|$|~)", keyword)
        if mo:
            yield mo.group(0)


def extract_tatoeba(source_dir, words, output_dir):
    indices = read_lines(
        os.path.join(source_dir, "jpn_indices.tar.bz2"), "jpn_indices.csv"
    )
    count = dict.fromkeys(words, 0)
    kept_indices = []
    for line in indices:
        ja_id, eng_id, index = line.rstrip("\n").split("\t")
        if int(ja_id) <= 0 or int(eng_id) <= 0:
            continue
        matched = [
            w for w in index_keywords(index) if count.get(w, 99) < SENTENCES_PER_WORD
        ]
        if matched:
            for word in matched:
                count[word] += 1
            kept_indices.append((int(ja_id), int(eng_id), line))
    kept_indices.sort()

    ids = {i for ja_id, eng_id, line in kept_indices for i in (ja_id, eng_id)}
    sentences = read_lines(
        os.path.join(source_dir, "sentences.tar.bz2"), "sentences.csv"
    )
    kept_sentences = [line for line in sentences if int(line.split("\t", 1)[0]) in ids]

    with open(os.path.join(output_dir, "jpn_indices.csv"), "w", encoding="utf-8") as f:
        f.writelines(line for ja_id, eng_id, line in kept_indices)
    with open(os.path.join(output_dir, "sentences.csv"), "w", encoding="utf-8") as f:
        f.writelines(kept_sentences)
    sys.stderr.write(
        f"Tatoeba: {len(kept_indices)} indices, {len(kept_sentences)} sentences\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--source-dir", default=".", help="Where the downloads are")
    parser.add_argument(
        "--output-dir",
        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
        help="Where to write the fixtures",
    )
    args = parser.parse_args()
    os.makedirs(args.output_dir, exist_ok=True)

    jmdict = extract_xml(
        os.path.join(args.source_dir, "JMdict_e.gz"),
        "JMdict",
        JMDICT_HEADWORDS,
        os.path.join(args.output_dir, "JMdict_e.xml"),
    )
    extract_xml(
        os.path.join(args.source_dir, "JMnedict.xml.gz"),
        "JMnedict",
        JMNEDICT_HEADWORDS,
        os.path.join(args.output_dir, "JMnedict.xml"),
        first_only=True,
    )
    words = [s for entry in jmdict for s in spellings(entry)]
    extract_tatoeba(args.source_dir, words, args.output_dir)


if __name__ == "__main__":
    main()
