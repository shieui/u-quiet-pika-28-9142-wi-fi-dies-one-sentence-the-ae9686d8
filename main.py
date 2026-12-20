#!/usr/bin/env python3
"""Entry for "Wi-Fi Dies, One Sentence: The Funny Backup Plan".

Writes one funny sentence (max 240 characters, no links, no account
names, no personal details) to /output/entry.txt. Standard library
only; deterministic.
"""

import os
import sys
import tempfile

MAX_CHARS = 240

# Draft backup plans, scored below: each must stay a single sentence
# with no links or account names, escalate through the rituals
# everyone actually performs, and end on the silliest image.
CANDIDATES = [
    "When the Wi-Fi dies, I unplug the router, count to ten like it "
    "owes me money, and plug it back in with the confidence of a surgeon.",
    "When the Wi-Fi dies, I restart the router, then myself, then hold "
    "my phone up to the window like the signal is a lost dog that "
    "might come home if I look sad enough.",
    "When the Wi-Fi dies, I go outside and discover my neighbors are "
    "real people with faces, which feels like a software update I "
    "never agreed to.",
    "When the Wi-Fi dies, I read the router manual for the first "
    "time and learn we have both been improvising for years.",
]

BEATS = {"router": 1, "restart": 2, "myself": 2, "window": 1,
         "lost dog": 3, "sad": 1, "neighbors": 1, "manual": 1}


def score(line):
    """Rank a draft: ritual beats, one sentence only, minus rambling."""
    text = line.lower()
    points = sum(weight for beat, weight in BEATS.items() if beat in text)
    # Exactly one sentence: a single terminal full stop, no links.
    if line.count(".") != 1 or "http" in text or "@" in line:
        points -= 100
    if len(line) > MAX_CHARS or "\n" in line:
        points -= 100
    return points - len(line) / 1000


LINE = max(CANDIDATES, key=score)


def main():
    # Gate check before writing: one line, 1..240 chars, one sentence,
    # no links or account names as the brief requires.
    if (
        not (1 <= len(LINE) <= MAX_CHARS)
        or "\n" in LINE
        or not LINE.strip()
        or LINE.count(".") != 1
        or "http" in LINE.lower()
        or "@" in LINE
    ):
        print(f"error: line fails gate ({len(LINE)} chars)", file=sys.stderr)
        return 1
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        dest = os.path.join(override, "entry.txt")
    elif os.path.isdir("/output"):
        dest = "/output/entry.txt"
    else:
        dest = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", "entry.txt"
        )
    dest_dir = os.path.dirname(dest)
    # Never chmod the output directory itself: in the grader /output is
    # a root-owned mount point and chmod there fails with EPERM.
    os.makedirs(dest_dir, exist_ok=True)
    # Atomic write via a staged file, chmodded 0644 before the rename
    # (mkstemp defaults to 0600, unreadable by the grader's user), so
    # two runs produce byte-identical output.
    fd, staged = tempfile.mkstemp(dir=dest_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(LINE + "\n")
        os.chmod(staged, 0o644)
        os.replace(staged, dest)
    except BaseException:
        try:
            os.unlink(staged)
        except OSError:
            pass
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
