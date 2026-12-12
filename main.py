#!/usr/bin/env python3
"""Output the loading screen tip entry to /output/entry.txt.

The entry is a single fixed line. Before writing, the program validates
the text (non-empty, single line) and refuses to produce a partial or
corrupted file: on any failure it exits non-zero.
"""

import argparse
import os
import sys

ENTRY = "Tip: If life feels stuck at 99%, check whether you are the progress bar or the person refreshing it."

DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def validate_entry(text):
    """Check the entry is a single non-empty line."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("entry must be a non-empty string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("entry is not encodable as UTF-8") from exc
    if len(encoded.decode("utf-8").encode("utf-8")) != len(encoded):
        raise ValueError("entry UTF-8 byte length is not stable")
    return text


def write_entry(path, text):
    """Write the validated entry to the target path with mode 0644.

    After writing, the file is read back and compared byte-for-byte
    against the expected UTF-8 encoding, so a truncated or corrupted
    write is reported as an error instead of passing silently.
    """
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.chmod(path, 0o644)
    with open(path, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise OSError("read-back verification failed for %s" % path)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the entry to a text file.")
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="output path (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    try:
        entry = validate_entry(ENTRY)
        write_entry(args.output, entry)
    except (ValueError, OSError) as exc:
        print("error: failed to produce entry: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(entry), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
