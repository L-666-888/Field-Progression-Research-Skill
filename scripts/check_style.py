#!/usr/bin/env python3
"""
check_style.py - mechanically enforce the writing rules in
references/writing-style.md.

The rules exist so the output reads as though a person wrote it and stays
readable for a newcomer. Guidance alone does not survive a long writing
session, so the mechanical part of it is checked here.

This catches the patterns a machine can see. It cannot judge whether your
sentences vary in length or whether a limitation is well argued, so a clean
run means "no obvious tells", not "well written".

Usage:
    python check_style.py docs/
    python check_style.py docs/ --strict     # warnings become failures
    python check_style.py file.md

Exit codes: 0 clean, 1 problems found.

Stdlib only. No dependencies.
"""

import os
import re
import sys

# Words that appear far more often in machine-written text than in human
# writing. One is meaningless. Several in one document is a signature.
AI_VOCAB = [
    "crucial", "pivotal", "delve", "showcase", "showcasing", "testament",
    "underscore", "underscores", "underscoring", "tapestry", "vibrant",
    "intricate", "intricacies", "foster", "fostering", "garner", "garnered",
    "realm", "leverage", "leveraging", "harness", "harnessing",
    "groundbreaking", "revolutionary", "seamless", "seamlessly",
    "meticulous", "meticulously", "robustly", "notably significant",
]

PHRASES = [
    (r"\bserves as\b", "copula avoidance: use is/are"),
    (r"\bstands as\b", "copula avoidance: use is/are"),
    (r"\bboasts\b", "copula avoidance: use has"),
    (r"\bit is important to note that\b", "filler: state the fact"),
    (r"\blet'?s (dive|explore|take a look|break this down)\b",
     "signposting: do the thing instead of announcing it"),
    (r"\bwithout further ado\b", "signposting"),
    (r"\bin conclusion\b", "generic closer: end on a concrete fact"),
    (r"\bthe future looks bright\b", "generic upbeat ending"),
    (r"\bnot only\b.{0,60}\bbut also\b", "negative parallelism"),
    (r"\bit'?s not just\b.{0,40}\bit'?s\b", "negative parallelism"),
    (r"\bplays a (key|vital|crucial|significant) role\b",
     "inflated significance: say what it actually did"),
    (r"\bmarks a (pivotal|significant|key) (moment|shift|turning point)\b",
     "inflated significance"),
    (r"\breflects a broader\b", "inflated significance"),
    (r"\bcould potentially possibly\b", "hedging stack"),
]

EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F0FF]"
)

# A heading where most words are capitalized, which is title case.
HEADING = re.compile(r"^#{1,6}\s+(.*)$")

# "- **Label:** text" reads as generated. A real sentence or a table is better.
INLINE_HEADER = re.compile(r"^\s*[-*]\s+\*\*[^*]{2,40}:\*\*\s")

SMALL_WORDS = {
    "a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into",
    "of", "on", "or", "the", "to", "up", "vs", "with", "over", "per",
}


def is_title_case(text):
    """True if the heading looks like Title Case rather than sentence case.

    Paper titles are legitimately capitalized and are commonly used as
    headings in this kind of document, so a heading carrying a citation year
    is left alone. Without this the checker cries wolf on every paper.
    """
    if re.search(r"\([^)]*(?:19|20)\d{2}[^)]*\)\s*$", text):
        return False
    text = re.sub(r"[`*_\[\]()#|]", "", text).strip()
    text = re.sub(r"\bv?\d[\w.\-]*", "", text)
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", text)]
    if len(words) < 4:
        return False
    body = words[1:]
    if not body:
        return False
    # Ignore all-caps acronyms and known proper nouns by only counting words
    # that are capitalized but not fully uppercase.
    caps = [w for w in body
            if w[0].isupper() and not w.isupper() and w.lower() not in SMALL_WORDS]
    lower = [w for w in body if w[0].islower()]
    return len(caps) >= 3 and len(caps) > len(lower)


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                files += [os.path.join(root, n) for n in sorted(names)
                          if n.endswith(".md")]
        elif p.endswith(".md"):
            files.append(p)
    return files


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    if not args:
        print(__doc__)
        return 2

    files = collect(args)
    if not files:
        print("No markdown files found.")
        return 2

    fails, warns = [], []
    in_code = False

    for path in files:
        name = os.path.basename(path)
        with open(path, encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()

        # A document that documents the banned patterns has to name them.
        # Let such a file opt out rather than fighting it forever.
        if any("style-check: skip-file" in ln for ln in lines[:15]):
            continue

        in_code = False
        run = []
        for i, raw in enumerate(lines, 1):
            if raw.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue

            # Inline code spans quote characters rather than using them,
            # so strip them before checking.
            line = re.sub(r"`[^`]*`", "``", raw.rstrip("\n"))
            loc = f"{name}:{i}"

            # Hard failures. These are unambiguous.
            if "—" in line or "–" in line:
                fails.append(f"{loc}  em or en dash. Use a period, comma, "
                             f"colon, or parentheses.")
            if "“" in line or "”" in line or "‘" in line \
                    or "’" in line:
                fails.append(f"{loc}  curly quote. Use straight quotes.")
            if EMOJI.search(line):
                fails.append(f"{loc}  emoji.")

            # Style warnings. Judgment applies, so these do not fail by
            # default. Use --strict to promote them.
            low = line.lower()
            for w in AI_VOCAB:
                if re.search(rf"\b{re.escape(w)}\b", low):
                    warns.append(f"{loc}  AI-vocabulary word: '{w}'")
            for pat, why in PHRASES:
                if re.search(pat, low):
                    warns.append(f"{loc}  {why}")

            m = HEADING.match(line)
            if m and is_title_case(m.group(1)):
                warns.append(f"{loc}  heading looks like Title Case. "
                             f"Use sentence case.")

            # A single bolded claim opening a bullet is fine and is what the
            # style guide asks for. The tell is a *run* of label-colon
            # bullets, so only flag three or more in a row.
            if INLINE_HEADER.match(line):
                run.append(i)
            else:
                if len(run) >= 3:
                    warns.append(f"{name}:{run[0]}  run of {len(run)} "
                                 f"bolded inline headers. Write sentences "
                                 f"or use a table.")
                run = []

        # A run that reaches the end of the file still counts.
        if len(run) >= 3:
            warns.append(f"{name}:{run[0]}  run of {len(run)} bolded inline "
                         f"headers. Write sentences or use a table.")

    print(f"Checked {len(files)} file(s)\n")

    if fails:
        print(f"FAIL ({len(fails)})")
        for f in fails:
            print("  " + f)
        print()
    if warns:
        print(f"REVIEW ({len(warns)})")
        for w in warns[:60]:
            print("  " + w)
        if len(warns) > 60:
            print(f"  ... and {len(warns) - 60} more")
        print()

    if not fails and not warns:
        print("Clean. No mechanical tells found.")
        print("This does not check sentence rhythm or argument quality. "
              "Read it once yourself.")
        return 0

    if fails or (strict and warns):
        print("Fix the failures. Review each warning and keep it only if you "
              "meant it.")
        return 1

    print("No hard failures. Review the warnings above.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
