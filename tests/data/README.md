Test data
=========

Small excerpts of the source data, so the tests run in seconds and offline.
`tests/make_fixtures.py` extracts them from the full downloads; edit its
lists of headwords and run it again to change what they cover.

* `JMdict_e.xml` and `JMnedict.xml` are excerpts of the
  [JMdict](https://www.edrdg.org/jmdict/j_jmdict.html) and
  [JMnedict](https://www.edrdg.org/enamdict/enamdict_doc.html) files of the
  [Electronic Dictionary Research and Development Group](https://www.edrdg.org/),
  used in conformance with the Group's
  [licence](https://www.edrdg.org/edrdg/licence.html)
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
  They keep the files' headers (DTD and creation date) unchanged.

* `sentences.csv` and `jpn_indices.csv` are excerpts of the
  [Tatoeba](https://tatoeba.org/) exports, under
  [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
