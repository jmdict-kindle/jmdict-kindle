# AGENTS.md

This file provides guidance to AI coding agents (Claude Code, Codex, Copilot, etc.) when working with code in this repository.

## What this is

A build pipeline that turns the JMdict (Japanese–English), JMnedict (Japanese names) and Tatoeba (example sentences) databases into Kindle `.mobi` dictionaries for e-Ink devices. There are three outputs: `jmdict.mobi`, `jmnedict.mobi` and `combined.mobi` (both data sets, but with sentences and pronunciations reduced or removed to stay under the size limit).

## Commands

- `make`: download the source data, generate everything and build all `.mobi` files. On Linux, it downloads the legacy `kindlegen` binary into `cache/`. On Windows, run it inside WSL 2 (WSL 1 can't run the 32-bit `kindlegen`).
- `make jmdict.mobi` / `make jmnedict.mobi` / `make combined.mobi`: build a single dictionary.
- `make jmdict.opf`: run only the Python generation step. It writes the `.opf`, the `entry-*.html` files and the cover. This is the step to iterate on, since the `kindlegen` step is slow.
- Make variables (see the top of `Makefile`): `SENTENCES` (5 by default, at most 2 for combined), `ONLY_CHECKED_SENTENCES`, `PRONUNCIATIONS` (passes `-p`), `ADDITIONAL_INFO` (passes `-i`), `COMPRESSION`.
- Run the generator directly: `python3 jmdict.py -d j|n|c [-s N] [-a] [-p] [-i]`. By default it reads the downloaded `JMdict_e.gz`, `JMnedict.xml.gz`, `sentences.tar.bz2` and `jpn_indices.tar.bz2` from the current directory and writes its output there; `--jmdict`, `--jmnedict`, `--tatoeba-sentences`, `--tatoeba-indices`, `--pronunciation-dir` and `-o`/`--output-dir` change that (see `--help`).
- For quick experiments, `--max-entries N` parses only the first N entries of each source. It skips the uncommon-kanji pruning, which needs the whole dictionary.
- The date in each `.opf` comes from the `<!-- JMdict created: YYYY-MM-DD -->` comment in the source XML (the later of the two dates for the combined dictionary). The `.opf` identifier is a hash of the title and that date, so building the same data twice gives identical output.
- Dependencies and the supported Python versions (3.11 and later) are declared in `pyproject.toml`.
- Checks: CI runs the `pre-commit` hooks in `.pre-commit-config.yaml` (`ruff check`, `ruff format`, whitespace and end-of-file fixes, `codespell`, `mypy` (lenient, settings in `pyproject.toml`; only annotated code is checked), and `actionlint` and `check-dependabot` on the `.github` files) on all files and fails if they change or flag anything. Run `pre-commit run --all-files` before committing, or `pre-commit install` once to run them on every commit.
- `make test` (or `pytest`): build all three dictionaries from the small excerpts in `tests/data` and check the output. It takes about a second and needs no downloads. `tests/make_fixtures.py` regenerates the excerpts from the full downloads; edit its headword lists to change what they cover. `tests/test_golden.py` compares the output with the files in `tests/golden` (the entry HTML, pretty-printed, and the `.opf` files); when a change to the output is intended, run `pytest --update-golden` and commit the updated golden files with the change, so the diff shows its effect. Regenerating the fixtures also needs `--update-golden`. `tests/test_inflections.py` has table-driven tests of `inflect()`, one case per inflection class, and the other `tests/test_<module>.py` files have unit tests of the parser, `kana.py`, the entry order and `format_pronunciations()`. `make coverage` runs the same tests under `pytest-cov` with branch coverage (settings in `pyproject.toml`) and lists the missed lines; it also writes an HTML report to `htmlcov/index.html` (`coverage.xml` instead in CI).
- `make clean` removes generated files and downloads. `make clean_all` also removes the `.mobi` files.

CI (`.github/workflows/build.yml`) runs the `pre-commit` checks and `make coverage` (the report goes in the job summary and to Codecov; coverage is informational, with no threshold, see `codecov.yml`) with Ubuntu's Python packages, and `make test` on the oldest and newest supported Python with the latest dependencies from PyPI (through `uv`); then it runs a full `make` on Ubuntu. A scheduled build runs on the 1st of every month; in January, April, July and October it also creates a draft GitHub release with the three `.mobi` files, named `<project version>.<data date>` (for example `3.0.20270101`, from `pyproject.toml` and `combined.opf`), unless that release or tag already exists; a manual run with the `release` option does the same, and pushing a tag creates a draft release with the tag's name. The release notes list the commit subjects since the latest published release (so write them to read well there), then GitHub's generated list of pull requests. Publishing the draft creates the tag on the commit that was built. `.github/workflows/codeql.yml` runs CodeQL code scanning on the Python code and the workflows (on pushes to `main`, pull requests and monthly); results are under Security > Code scanning. Dependabot (`.github/dependabot.yml`) opens a monthly pull request each for the GitHub Actions and the pre-commit hook versions.

The golden files only cover the fixtures. To check a change against the full data, compare the generated `entry-*.html` files before and after it. The HTML is minified, so it can help to pretty-print it first. The `entry-pretty-print.sed` script (`sed -f entry-pretty-print.sed entry-<dict>-<section>.html`) inserts line breaks around the main tags (one sense, orthography and inflected form per line) for this purpose. It needs GNU sed (`gsed` on macOS).

## Architecture

The data flows in one direction, all driven by `jmdict.py:main()`:

1. **Parsing** (`jmdict.py`): an Expat-based streaming tokenizer (`XmlTokenizer`) feeds a small recursive-descent parser (`XmlParser`). `JMdictParser` and `JMnedictParser` build `Entry` objects. The XML encodes POS and dialect tags as DTD entities. The tokenizer records the entity declarations so the parser can map expanded text back to the short entity names (for example `v5k`). The inflection and POS code depends on those short names.
2. **Inflections** (`inflections.py`): while parsing, `inflect(word, pos)` generates the conjugated forms of each non-katakana orthography for each POS. The forms are stored in `Ortho.inflgrps` and become `<idx:infl>/<idx:iform>` entries, which is how Kindle finds inflected words. An `InflectionError` is a warning (the word doesn't match the expected ending for its POS), not a fatal error.
3. **Uncommon-kanji pruning**: `remove_orthos_for_uncommon_kanji` drops non-priority orthographies that are also a common spelling of another entry. This prevents rare entries from taking over lookups.
4. **Enrichment** (optional): `pronunciation.py` adds pitch-accent data from `pronunciation/ACCDB_unicode.csv` and `pronunciation/accents.tsv` to `Reading.pronunciation`, and `format_pronunciations` renders it (underline = low, ꜜ = drop, ° = nasal). `exampleSentences.py` extracts the Tatoeba tarballs and attaches `Sentence`s to entries by matching orthographies, preferring "good"/verified sentences.
5. **Output** (`dictionary.py:write_index`): sorts the entries, splits them into one `entry-<dict>-<section>.html` per leading kana section, writes the Kindle `idx:` markup, minifies the HTML with `htmlmin`, draws the cover with `cover.py` (Pillow, with its bundled font, so the cover is the same on every machine) and writes `<dict>.opf`. The `.opf` references `style.css` and the hand-written `*-[Ff]rontmatter.html` files. Vocabulary entries go in index `v` and names in index `n`. The combined dictionary uses no named default index.

The core data types (`Entry`, `Ortho`, `Kanji`, `Reading`, `Sense`, `Sentence`) are defined in `dictionary.py`. Modules import the names they use explicitly.

## Constraints

- Kindle size limit: the combined dictionary must stay under about 650MB, which is why the Makefile caps its sentences. Keep size in mind when adding per-entry content.
- Generated files (`*.opf`, `entry-*.html`, covers, downloads, `*.mobi`) are git-ignored and clutter the repo root. Don't commit them.
- `inflections.py` is GPL-2+ (it comes from the Choplair Nihongo conjugator). The rest of the code is MIT.
