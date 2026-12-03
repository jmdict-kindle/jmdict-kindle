# Contributing

Thanks for helping to improve these dictionaries. This page explains how to
report problems and how to send changes.

## Reporting problems

### Wrong or missing translations, readings or entries

The dictionary content comes from upstream projects, so please report content
errors there. A fix upstream reaches every user of the data, and it's included
here in the next release.

- Words and names (JMdict and JMnedict): submit a correction through
  [JMdictDB](https://www.edrdg.org/jmwsgi/srchform.py).
- Example sentences: comment on the sentence at [Tatoeba](https://tatoeba.org/).

Problems with pitch accent data, inflections, formatting or the way entries are
put together do belong here.

### Lookups or the dictionary not working on a Kindle

[Open an issue](https://github.com/jmdict-kindle/jmdict-kindle/issues/new/choose)
with the bug report form. It asks for:

- your Kindle model and firmware version (on the Kindle: _Settings_, then
  _Device Options_, then _Device Info_);
- which dictionary file you use (`jmdict.mobi`, `jmnedict.mobi` or
  `combined.mobi`) and its release version;
- the word you looked up, what you expected and what you got. A screenshot
  helps.

Lookup behaviour depends a lot on the device and firmware, so these details
save a round of questions.

Note that the dictionaries are made for _e-Ink_ Kindles. They don't work well
on Kindle Fire or the Kindle apps (see the README).

## Changing the code

- See [Building from source](README.md#building-from-source) for the
  requirements and `make` targets. [AGENTS.md](AGENTS.md) gives an overview of
  the code.
- Run `make test` (needs [pytest](https://pytest.org/)). It builds all three
  dictionaries from the small excerpts in `tests/data` in about a second.
  `make coverage` (needs
  [pytest-cov](https://pytest-cov.readthedocs.io/)) also shows which lines and
  branches the tests miss, and writes a browsable report to
  `htmlcov/index.html`.
- For quick iterations on the full data, run `make jmdict.opf`, which skips the
  slow `kindlegen` step. To parse only part of the dictionary, run
  `python3 jmdict.py --max-entries N` (see `--help`).
- If your change is meant to change the generated dictionaries, the golden-file
  test fails and shows the difference. Check that it is what you meant, then
  run `pytest --update-golden` and commit the files in `tests/golden` with your
  change.
- To check your change against the full data: build the `entry-*.html` files
  before and after it, pretty-print them with
  `sed -f entry-pretty-print.sed entry-<dict>-<section>.html` (needs GNU sed),
  and compare.
- Run the checks with [pre-commit](https://pre-commit.com/)
  (`pre-commit run --all-files`, or `pre-commit install` once to run them on
  every commit). They lint and format the Python code with ruff, among other things.
  The CI fails otherwise.
- Keep each pull request to one change, and say what it changes, why, and how
  you checked it.

The code is under the MIT license, except `inflections.py`, which is GPL-2.0 or
later. Contributions are accepted under the same licenses.
