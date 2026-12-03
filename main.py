#!/usr/bin/env python3
"""Worst excuse for replying "k" — a make.fun program/v1 entry.

The program drops one excuse into the output directory: a single
line, between 1 and 280 characters long, that explains why three
paragraphs of heartfelt text earned exactly one letter in reply.

The excuse itself lives in the EXCUSE constant below. The program
takes no input from the network, the clock, or the filesystem, so
running it twice yields the same bytes twice.
"""

import os
import sys

# The excuse: a thousand words were owed, inflation struck halfway
# through the reply, and the letter k — a thousand in miniature —
# was all that was left to pay with. One line, 95 characters.
EXCUSE = "I owed you a thousand words back, but inflation hit mid-reply and the k was all I could afford."

LIMIT = 280

# Code points that can hide inside judged text while a plain length
# check looks the other way: zero-width marks, a soft hyphen, a byte
# order mark, and a word joiner.
HIDDEN = frozenset(map(chr, (0x200B, 0x200C, 0x200D, 0x00AD, 0xFEFF, 0x2060)))


def too_long(text):
    """True when the line runs past the gate's character cap."""
    return len(text) > LIMIT


def too_short(text):
    """True when there is nothing to judge at all."""
    return len(text) < 1


def split_lines(text):
    """True when the excuse spills onto a second line."""
    return "\n" in text or "\r" in text


def padded(text):
    """True when the line opens or closes with blank space."""
    return text != text.strip()


def has_hidden_or_control(text):
    """True when a control code or an invisible mark is smuggled in."""
    for char in text:
        if ord(char) < 0x20 or ord(char) == 0x7F:
            return True
        if char in HIDDEN:
            return True
    return False


def blank(text):
    """True when the line is whitespace and nothing else."""
    return not text.strip()


def letterless(text):
    """True when no letter appears anywhere in the line."""
    return not any(char.isalpha() for char in text)


def has_double_space(text):
    """True when two spaces sit side by side like a typo."""
    return "  " in text


def too_many_bytes(text):
    """True when the UTF-8 encoding outgrows the character cap."""
    return len(text.encode("utf-8")) > LIMIT


# Each rule pairs a human-readable complaint with the test that
# raises it. The order below is the order the gate reports in.
RULES = [
    ("empty: the entry must hold at least one character", too_short),
    ("overlong: the entry must stay within 280 characters", too_long),
    ("multiline: the entry must be a single line", split_lines),
    ("padded: the entry must not start or end with whitespace", padded),
    ("unclean: the entry holds a control or invisible character", has_hidden_or_control),
    ("blank: the entry must not be whitespace only", blank),
    ("letterless: the entry must hold at least one letter", letterless),
    ("doubled: the entry holds a double space", has_double_space),
    ("heavy: the entry is more than 280 bytes as UTF-8", too_many_bytes),
]


def validate(text):
    """Walk the rule table; raise on the first rule that trips."""
    for complaint, test in RULES:
        if test(text):
            raise ValueError(complaint)
    return text


def output_path():
    """Where the grader wants the entry: $MAKEFUN_OUTPUT_DIR/entry.txt."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    return os.path.join(directory, "entry.txt")


def main():
    validate(EXCUSE)
    path = output_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(EXCUSE)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != EXCUSE.encode("utf-8"):
        raise ValueError("the file on disk is not the excuse that was validated")
    validate(back.decode("utf-8"))
    print("wrote %d characters to %s" % (len(EXCUSE), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
