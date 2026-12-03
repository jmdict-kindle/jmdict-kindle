"""Compare the dictionaries built from tests/data with the files in
tests/golden.

The golden files hold the generated HTML, pretty-printed (one entry,
sense, orthography and inflected form per line) and concatenated, and the
.opf files. When a change to the output is intended, rewrite them with

    pytest --update-golden

and review the diff of tests/golden along with the code.
"""

import difflib
import glob
import os
import re

import pytest

from conftest import ROOT

GOLDEN = os.path.join(ROOT, "tests", "golden")

# The same rules as entry-pretty-print.sed.
LINE_AFTER_OPENING = re.compile(
    r"<(?:DOCTYPE|head|body|br|hr|mbp:pagebreak|idx:entry|idx:orth|idx:infl"
    r"|idx:iform|ul)\b[^>]*>"
)
LINE_AFTER_CLOSING = re.compile(
    r"</(?:html|head|body|idx:entry|idx:orth|idx:infl|div|ul|li|p)>"
)


def pretty_print(html):
    html = LINE_AFTER_OPENING.sub(lambda mo: mo.group(0) + "\n", html)
    return LINE_AFTER_CLOSING.sub(lambda mo: mo.group(0) + "\n", html)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def entries_text(output, dictionary):
    text = ""
    for path in sorted(glob.glob(str(output / f"entry-{dictionary}-*.html"))):
        text += f"==> {os.path.basename(path)} <==\n"
        text += pretty_print(read(path))
    return text


def opf_text(output, dictionary):
    # The identifier is Python's hash of the title, which changes from run to
    # run unless PYTHONHASHSEED is set.
    return re.sub(
        r'(<dc:Identifier id="uid">)[0-9a-f]+(</dc:Identifier>)',
        r"\1...\2",
        read(output / f"{dictionary}.opf"),
    )


# The combined dictionary's entries are those of the other two, with a
# different index name, so only its .opf is kept.
CASES = [
    ("jmdict.html", lambda output: entries_text(output, "jmdict")),
    ("jmnedict.html", lambda output: entries_text(output, "jmnedict")),
    ("jmdict.opf", lambda output: opf_text(output, "jmdict")),
    ("jmnedict.opf", lambda output: opf_text(output, "jmnedict")),
    ("combined.opf", lambda output: opf_text(output, "combined")),
]


@pytest.mark.parametrize("name,generate", CASES, ids=[name for name, _ in CASES])
def test_golden(output, request, name, generate):
    actual = generate(output)
    path = os.path.join(GOLDEN, name)
    if request.config.getoption("--update-golden"):
        os.makedirs(GOLDEN, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(actual)
        return
    assert os.path.exists(path), f"{path} is missing; run pytest --update-golden"
    diff = list(
        difflib.unified_diff(
            read(path).splitlines(),
            actual.splitlines(),
            f"tests/golden/{name}",
            "generated",
            lineterm="",
        )
    )
    assert not diff, (
        "the output differs from the golden file (run pytest --update-golden"
        " if the change is intended):\n" + "\n".join(diff[:200])
    )
