"""The Worst Excuse for Replying k to a Three-Paragraph Message.

make.fun bounty entry (program/v1). The program writes exactly one
line to /output/entry.txt: the funniest one-line excuse for replying
"k" to a three-paragraph message. The text is fixed in this file; the
program never reads the network, the clock, or anything outside its
own repository, so every run produces byte-identical output.

The line: I owed a thousand words back, and paid the debt with the
single letter k — because k is a thousand, and inflation hit
mid-reply. Specific, vivid, and it lands on the punchline.
"""

import os
import sys

# The entry: one line, 95 characters, no trailing newline.
LINE = "I owed you a thousand words back, but inflation hit mid-reply and the k was all I could afford."

MIN_CHARS = 1
MAX_CHARS = 280

# Characters that would hide inside the judged text while passing a
# naive length check: zero-width space/joiner/non-joiner, soft hyphen,
# byte-order mark, word joiner.
INVISIBLE = {
    "\u200b",  # zero-width space
    "\u200c",  # zero-width non-joiner
    "\u200d",  # zero-width joiner
    "\u00ad",  # soft hyphen
    "\ufeff",  # byte-order mark
    "\u2060",  # word joiner
}


def check_length(text):
    """Gate: 1 to 280 characters."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )


def check_single_line(text):
    """The brief wants one line and nothing else."""
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")


def check_no_edge_space(text):
    """No leading or trailing whitespace: the judged text is the line."""
    if text != text.strip():
        raise ValueError("entry must not start or end with whitespace")


def check_no_control_chars(text):
    """No control characters, and nothing invisible hiding in the text."""
    for ch in text:
        if ord(ch) < 0x20 or ch == "\u007f":
            raise ValueError("entry holds a control character U+%04X" % ord(ch))
        if ch in INVISIBLE:
            raise ValueError("entry holds an invisible character U+%04X" % ord(ch))


def check_not_blank(text):
    """Gate: the text must hold at least one letter, not only whitespace."""
    if not any(ch.isalpha() for ch in text):
        raise ValueError("entry holds no letter")


def check_no_double_space(text):
    """Two spaces in a row would read as a typo in the judged line."""
    if "  " in text:
        raise ValueError("entry holds a double space")


def check_byte_length(text):
    """The gate counts characters, but the judged text travels as bytes:
    cap the UTF-8 encoding too, so a multi-byte surprise cannot push the
    entry over a transport limit the character count hides."""
    encoded = text.encode("utf-8")
    if len(encoded) > MAX_CHARS:
        raise ValueError(
            "entry is %d UTF-8 bytes, over the %d-byte cap"
            % (len(encoded), MAX_CHARS)
        )


def validate(text):
    """Run every gate check on the line, in order."""
    check_length(text)
    check_single_line(text)
    check_no_edge_space(text)
    check_no_control_chars(text)
    check_not_blank(text)
    check_no_double_space(text)
    check_byte_length(text)
    return text


def entry_path():
    """The grader hands us the output directory; default to ./output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    return os.path.join(out_dir, "entry.txt")


def write_entry(text):
    """Write the line as UTF-8 bytes, with no trailing newline."""
    path = entry_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    return path, data


def read_back(path):
    """Read the file we just wrote and decode it, so a disk error or a
    bad encoding surfaces here instead of in front of the judge."""
    with open(path, "rb") as handle:
        raw = handle.read()
    return raw.decode("utf-8"), raw


def main():
    validate(LINE)
    path, written = write_entry(LINE)
    decoded, raw = read_back(path)
    if raw != written:
        raise ValueError("bytes read back differ from bytes written")
    validate(decoded)
    print("wrote %s (%d characters, %d bytes)" % (path, len(decoded), len(raw)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
