# The Kindle Publishing Guidelines recommend -c2 (huffdic compression),
# but it is excruciatingly slow. That's why -c1 is selected by default.
COMPRESSION ?= 1

# Sets the max example sentences per entry (jmdict.mobi and combined.mobi).
SENTENCES ?= 5

# This flag determines whether only good and verified sentences are used in the
# dictionary. Set it to TRUE if you only want those sentences.
ONLY_CHECKED_SENTENCES ?= FALSE

# If true adds pronunciations to entries.
PRONUNCIATIONS ?= TRUE

# If true adds additional information to entries.
ADDITIONAL_INFO ?= TRUE

# Fail fast and retry on stalled or refused connections, instead of hanging
# on wget's default 15-minute read timeout and 20 tries.
WGET ?= wget -nv --timeout=30 --tries=3 --retry-connrefused

# EDRDG's documented https://ftp.edrdg.org/ URL has a certificate for
# www.edrdg.org only, so use that host instead.
EDRDG_URL ?= https://www.edrdg.org/pub/Nihongo
TATOEBA_URL ?= https://downloads.tatoeba.org/exports

# Download $(1) into the target through a temporary file, so that a failed
# download never leaves a truncated file behind. If the download fails but an
# older copy of the target exists (for example, one restored from the CI
# cache and refreshed with `make -B`), keep using it with a warning.
download = $(WGET) -O $@.tmp $(1) && mv $@.tmp $@ || { rm -f $@.tmp; test -s $@ && echo "warning: failed to download $(1); using the existing $@" >&2; }

ifeq ($(PRONUNCIATIONS), TRUE)
	FLAGS += -p
endif

ifeq ($(ADDITIONAL_INFO), TRUE)
	FLAGS += -i
endif

SENTENCE_FLAGS = -s $(SENTENCES)
ifneq ($(ONLY_CHECKED_SENTENCES), TRUE)
	SENTENCE_FLAGS += -a
endif

PYTHON3 ?= python3
KINDLEGEN ?= ./kindlegen

all: jmdict.mobi jmnedict.mobi combined.mobi

cache:
	mkdir $@

# Note that kindlegen was officially replaced by Kindle Previewer
KINDLEGEN_SHA256 = 9828db5a2c8970d487ada2caa91a3b6403210d5d183a7e3849b1b206ff042296

# Order-only, so that the directory's timestamp doesn't trigger a re-download.
# The download is checked against KINDLEGEN_SHA256 before it is used.
cache/kindlegen_linux_2.6_i386_v2_9.tar.gz: | cache
	$(WGET) -O $@.tmp https://www.dropbox.com/s/dl/vvg1n3mu04fdkoh
	echo "$(KINDLEGEN_SHA256)  $@.tmp" | sha256sum -c -
	mv $@.tmp $@

# See also https://wiki.mobileread.com/wiki/KindleGen
kindlegen: cache/kindlegen_linux_2.6_i386_v2_9.tar.gz
	tar -xzf $< $@
	touch $@

JMdict_e.gz:
	$(call download,$(EDRDG_URL)/$@)

JMnedict.xml.gz:
	$(call download,$(EDRDG_URL)/$@)

sentences.tar.bz2:
	$(call download,$(TATOEBA_URL)/$@)

jpn_indices.tar.bz2:
	$(call download,$(TATOEBA_URL)/$@)

jmdict.opf: JMdict_e.gz sentences.tar.bz2 jpn_indices.tar.bz2 style.css JMdict-frontmatter.html
	$(PYTHON3) jmdict.py $(SENTENCE_FLAGS) -d j $(FLAGS)

jmnedict.opf: JMnedict.xml.gz style.css JMnedict-Frontmatter.html
	$(PYTHON3) jmdict.py -d n $(FLAGS)

# kindlegen refuses a book whose uncompressed text is over about 325 MiB
# (about 550 MB of entry HTML), with "E23026: The maximum book size we support
# is 650 MB" and exit status 2, so the build fails loudly.  The 650 MB seems to
# count each character as 2 bytes; the .mobi itself is under 180 MB at that
# point.  As of 2026-12, combined.mobi has about 163 MiB of text with all of
# the features of jmdict.mobi, half the limit.  Until then it left out
# pronunciations, additional info and unchecked sentences, and had at most 2
# sentences per entry, for size reasons that no longer apply (see commits
# b72a48c, 52429ea and 8dfb7be, and PR #7).
combined.opf: JMdict_e.gz JMnedict.xml.gz sentences.tar.bz2 jpn_indices.tar.bz2 style.css Combined-Frontmatter.html
	$(PYTHON3) jmdict.py $(SENTENCE_FLAGS) -d c $(FLAGS)

%.mobi: %.opf kindlegen
	$(KINDLEGEN) $< -c$(COMPRESSION) -verbose -dont_append_source -o $@

# A short Japanese book for checking the dictionaries on a device (see
# tests/device/sample.html).  kindlegen writes it next to the .opf, and exits
# with status 1 for warnings only, such as the missing cover.
sample.mobi: tests/device/sample.opf tests/device/sample.html kindlegen
	$(KINDLEGEN) $< -dont_append_source -o $@ || test $$? -eq 1
	mv tests/device/$@ $@

test:
	$(PYTHON3) -m pytest tests

# Needs pytest-cov. Writes an HTML report to htmlcov/, or coverage.xml for
# Codecov when running in GitHub Actions.
ifeq ($(GITHUB_ACTIONS),true)
COVERAGE_REPORT = xml
else
COVERAGE_REPORT = html
endif

coverage:
	$(PYTHON3) -m pytest --cov --cov-report=term-missing --cov-report=$(COVERAGE_REPORT) tests

clean:
	rm -rf *.opf entry-*.html *cover.jpg *.tar.bz2 *.gz *.csv *cover.png *.tmp *.zip cache .coverage coverage.xml htmlcov

clean_all: clean
	rm -rf *.mobi

.PHONY: all test coverage clean
