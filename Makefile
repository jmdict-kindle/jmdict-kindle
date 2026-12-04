# The Kindle Publishing Guidelines recommend -c2 (huffdic compression),
# but it is excruciatingly slow. That's why -c1 is selected by default.
COMPRESSION ?= 1

# Sets the max sentences per entry
# The combined dictionary uses at most 2, to stay under kindlegen's size limit
# (see combined.opf below).
SENTENCES ?= 5

# This flag determines whether only good and verified sentences are used in the
# dictionary. Set it to TRUE if you only want those sentences.
# It is only used by jmdict.mobi
# It is ignored bei combined.mobi. There it is always true
# This is due to size constraints.
ONLY_CHECKED_SENTENCES ?= FALSE

# If true adds pronunciations to entries. The combined dictionary ignores this flag due to size constraints
PRONUNCIATIONS ?= TRUE

# If true adds additional information to entries. The combined dictionary ignores this flag due to size constraints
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
ifeq ($(ONLY_CHECKED_SENTENCES), TRUE)
	$(PYTHON3) jmdict.py -s $(SENTENCES) -d j $(FLAGS)
else
	$(PYTHON3) jmdict.py -a -s $(SENTENCES) -d j $(FLAGS)
endif

jmnedict.opf: JMnedict.xml.gz style.css JMnedict-Frontmatter.html
	$(PYTHON3) jmdict.py -d n $(FLAGS)

# The combined dictionary deliberately leaves out $(FLAGS) (pronunciations and
# additional info) and -a (unchecked sentences), and caps the sentences at 2,
# so that it stays under kindlegen's size limit.  See commits b72a48c, 52429ea
# and 8dfb7be, and PR #7.
#
# kindlegen refuses a book whose uncompressed text is over about 325 MiB
# (about 550 MB of entry HTML), with "E23026: The maximum book size we support
# is 650 MB" and exit status 2, so the build fails loudly.  The 650 MB seems to
# count each character as 2 bytes; the .mobi itself is under 180 MB at that
# point.  As of 2026-12, combined.mobi has about 163 MiB of text even without
# these reductions, half the limit.
combined.opf: JMdict_e.gz JMnedict.xml.gz sentences.tar.bz2 jpn_indices.tar.bz2 style.css Combined-Frontmatter.html
	if [ $(SENTENCES) -gt 2 ]; then \
		$(PYTHON3) jmdict.py -s 2 -d c ; \
	else  \
		$(PYTHON3) jmdict.py -s $(SENTENCES) -d c ; \
	fi

%.mobi: %.opf kindlegen
	$(KINDLEGEN) $< -c$(COMPRESSION) -verbose -dont_append_source -o $@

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
