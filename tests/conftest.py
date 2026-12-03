"""Shared fixtures: a build of all three dictionaries from tests/data."""

import contextlib
import gzip
import os
import tarfile

import pytest

import jmdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "data")


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        help="rewrite the files in tests/golden instead of comparing with them",
    )


@pytest.fixture(scope="session")
def output(tmp_path_factory):
    """Pack the fixtures like the real downloads, and run jmdict.py on them."""
    tmp = tmp_path_factory.mktemp("smoke")
    inputs = tmp / "in"
    inputs.mkdir()
    for name, packed in (
        ("JMdict_e.xml", "JMdict_e.gz"),
        ("JMnedict.xml", "JMnedict.xml.gz"),
    ):
        with (
            open(os.path.join(DATA, name), "rb") as src,
            gzip.open(inputs / packed, "wb") as dst,
        ):
            dst.write(src.read())
    for name in ("sentences.csv", "jpn_indices.csv"):
        with tarfile.open(inputs / (name[: -len(".csv")] + ".tar.bz2"), "w:bz2") as tar:
            tar.add(os.path.join(DATA, name), arcname=name)

    out = tmp / "out"
    # Run in-process, so that coverage sees the generator, and from the
    # scratch directory, so that nothing can land in the repository.
    with contextlib.chdir(tmp):
        jmdict.main(
            [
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
            ]
        )
    return out
