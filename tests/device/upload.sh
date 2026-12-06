#!/bin/sh
# Copy a dictionary and the sample book to a Kindle connected over USB.
#
#     tests/device/upload.sh [-b] [-k] [jmdict|jmnedict|combined]
#
# The dictionary (jmdict by default) goes to documents/dictionaries and
# sample.mobi to documents, replacing older copies.  It first removes the
# .sdr folders the Kindle keeps for the old copies, so that it indexes the
# new files from scratch; -k keeps them.  With -b, it runs make first to
# build the files.  Run it from the repository root.
#
# Newer Kindles connect over MTP, not as a USB drive, so this copies with gio
# (GVFS, as used by GNOME and XFCE), which handles MTP.  The Kindle must be
# connected and unlocked; the script mounts it if it isn't yet.  Set
# KINDLE_URI to the storage's URI (for example
# "mtp://Amazon_Kindle_Paperwhite_XXXX/Internal Storage") if there are
# several devices or it isn't found.

set -eu

usage() {
    echo "usage: $0 [-b] [-k] [jmdict|jmnedict|combined]" >&2
    exit 2
}

build=false
keep_sdr=false
while getopts bk opt; do
    case $opt in
        b) build=true ;;
        k) keep_sdr=true ;;
        *) usage ;;
    esac
done
shift $((OPTIND - 1))
[ $# -le 1 ] || usage

dict=${1:-jmdict}
case $dict in
    jmdict | jmnedict | combined) ;;
    *) usage ;;
esac

if $build; then
    make "$dict.mobi" sample.mobi
fi

for f in "$dict.mobi" sample.mobi; do
    if [ ! -f "$f" ]; then
        echo "$0: $f not found; build it with make $f, or pass -b" >&2
        exit 1
    fi
done

if [ -z "${KINDLE_URI-}" ]; then
    # Every MTP volume has an activation root, mounted or not.
    devices=$(gio mount -li | sed -n 's/^ *activation_root=\(mtp:\/\/[^/]*Kindle[^/]*\)\/$/\1/p' | sort -u)
    case $(printf '%s\n' "$devices" | grep -c .) in
        0)
            echo "$0: no Kindle found over MTP; connect and unlock it, or set KINDLE_URI" >&2
            exit 1
            ;;
        1) ;;
        *)
            printf '%s: several Kindles found; set KINDLE_URI to one of:\n%s\n' "$0" "$devices" >&2
            exit 1
            ;;
    esac
    device=$devices
else
    device=$(printf '%s\n' "$KINDLE_URI" | sed 's|^\(mtp://[^/]*\).*|\1|')
fi

# gio mount fails if the device is already mounted, so check first.
if ! gio info "$device/" >/dev/null 2>&1; then
    echo "Mounting $device"
    gio mount "$device/"
fi

if [ -z "${KINDLE_URI-}" ]; then
    # The storage is the device's only top-level folder ("Internal Storage").
    storage=$(gio list "$device/" | head -n 1)
    KINDLE_URI="$device/$storage"
fi

docs="$KINDLE_URI/documents"
if ! gio info "$docs" >/dev/null 2>&1; then
    echo "$0: $docs not found; is KINDLE_URI right?" >&2
    exit 1
fi
# gio mkdir -p still fails over MTP when the folder exists.
gio info "$docs/dictionaries" >/dev/null 2>&1 || gio mkdir "$docs/dictionaries"

# Remove a file or folder, recursively: gio remove can't remove a folder
# that isn't empty.
remove_tree() {
    if [ "$(gio info -a standard::type "$1" | sed -n 's/^ *standard::type: //p')" = 2 ]; then
        gio list "$1/" | while IFS= read -r name; do
            remove_tree "$1/$name"
        done
    fi
    gio remove "$1"
}

if ! $keep_sdr; then
    for sdr in "$docs/dictionaries/$dict.sdr" "$docs/sample.sdr"; do
        if gio info "$sdr" >/dev/null 2>&1; then
            echo "Removing $sdr"
            remove_tree "$sdr"
        fi
    done
fi

echo "Copying $dict.mobi to $docs/dictionaries/"
gio copy -p "$dict.mobi" "$docs/dictionaries/"
echo "Copying sample.mobi to $docs/"
gio copy -p sample.mobi "$docs/"
echo "Done.  Eject the Kindle, then set the default Japanese dictionary in"
echo "Settings > Language and Dictionaries > Dictionaries if needed."
