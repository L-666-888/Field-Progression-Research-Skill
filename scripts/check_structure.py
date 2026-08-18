#!/usr/bin/env python3
"""
check_structure.py - verify era files follow the per-paper template and stay
scannable rather than drifting into prose.

Why this exists: over a long writing session the template erodes. Sections get
merged, bold labels disappear, bullets turn into paragraphs, and the file
silently doubles in length while carrying less. A real run drifted from 21
bullets per 1000 words down to 4, and grew from 30k words to 55k for the same
number of papers. Nothing caught it until a human read the output.

Checks per paper block:
  1. The six required sections are present, in order
  2. Mechanism carries its four labelled parts (data, setup, method, metric)
  3. Result is scannable: at least one bullet or table, not a wall of prose
  4. Figures use a short alt text plus a separate italic caption line

Checks per file:
  5. Bullet density is high enough to be scannable
  6. No runaway paragraphs

Usage:
    python check_structure.py docs/
    python check_structure.py docs/01-era.md
    python check_structure.py docs/ --strict     # warnings become failures

Exit codes: 0 clean, 1 problems found.

Stdlib only. No dependencies.
"""

import os
import re
import sys

REQUIRED = [
    ("citation", r"^###\s+Citation\b"),
    ("question", r"^###\s+The question\b"),
    ("result", r"^###\s+Result\b"),
    ("mechanism", r"^###\s+Mechanism\b"),
    ("impact", r"^###\s+Impact\b"),
    ("limitations", r"^###\s+Limitations\b"),
]

# Mechanism must show its parts. Either a #### heading or a bold lead-in
# counts, so existing documents that use bold labels still pass.
MECH_PARTS = {
    "data": r"(^####\s+.*\bdata\b)|(^\*\*The data\.?\*\*)|(^\*\*Data\.?\*\*)",
    "setup": r"(^####\s+.*\b(setup|set-up|setting)\b)|(^\*\*The setup\.?\*\*)"
             r"|(^\*\*Setup\.?\*\*)",
    "method": r"(^####\s+.*\b(method|procedure|how it works)\b)"
              r"|(^\*\*The (procedure|method)[:.]?\*\*)|(^\d+\.\s)",
    "metric": r"(^####\s+.*\bmetric)|(^\*\*The metric\.?\*\*)"
              r"|(^\*\*Metric)",
}

MIN_BULLETS_PER_1K = 12.0

# Features that a real run skipped even though the template asks for them.
LEFT_OUT_RE = re.compile(r"considered and left out|left out, and why|papers? (?:i |we )?(?:did not|didn't) cover", re.I)
SHORT_ENTRIES_RE = re.compile(r"^##+\s+Short entries", re.M | re.I)
MAX_PARAGRAPH_WORDS = 160
MAX_ERA_WORDS = 6000


def blocks(lines):
    """Split a file into (paper_title, start_line, lines) blocks at '## '."""
    out, cur, title, start = [], [], None, 0
    for i, ln in enumerate(lines, 1):
        if re.match(r"^##\s+(?!#)", ln):
            if title is not None:
                out.append((title, start, cur))
            title = ln.strip("# \n")
            start, cur = i, []
        elif title is not None:
            cur.append((i, ln))
    if title is not None:
        out.append((title, start, cur))
    return out


def is_paper(title, body):
    """Papers have a Result section. Front matter and closing notes do not."""
    return any(re.match(r"^###\s+Result\b", ln) for _, ln in body)


def check_file(path, fails, warns):
    name = os.path.basename(path)
    with open(path, encoding="utf-8", errors="ignore") as fh:
        lines = fh.readlines()

    # Skip the hub and the corrections file; the template is for era files.
    if name.lower() in ("readme.md", "corrections.md"):
        return

    text = "".join(lines)
    words = len(text.split())
    bullets = len(re.findall(r"^\s*[-*]\s+\S", text, re.M))

    if words > 300:
        density = bullets * 1000.0 / words
        if density < MIN_BULLETS_PER_1K:
            warns.append(
                f"{name}  only {density:.1f} bullets per 1000 words "
                f"(target {MIN_BULLETS_PER_1K:.0f}+). The file has drifted "
                f"into prose. Convert lists of findings, comparisons, and "
                f"caveats into bullets or tables.")
    if words > MAX_ERA_WORDS:
        warns.append(
            f"{name}  {words:,} words, over the {MAX_ERA_WORDS:,} guideline. "
            f"Usually means prose that should be bullets, or too many papers "
            f"given full treatment. Consider demoting some to short entries.")

    # Runaway paragraphs.
    in_code = False
    para, para_start = [], 0
    for i, raw in enumerate(lines + ["\n"], 1):
        if raw.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        stripped = raw.strip()
        if stripped and not re.match(r"^([-*|#>]|\d+\.|!\[|\*Figure)", stripped):
            if not para:
                para_start = i
            para.append(stripped)
        else:
            if para:
                n = len(" ".join(para).split())
                if n > MAX_PARAGRAPH_WORDS:
                    warns.append(
                        f"{name}:{para_start}  paragraph of {n} words. "
                        f"Break it up or convert to bullets.")
                para = []

    # A file that looks like an era file but yields no recognisable papers is
    # almost always a heading-level mistake, and silently passing it is worse
    # than any other failure this script can report.
    papers = [b for b in blocks(lines) if is_paper(b[0], b[2])]

    # Only era files are held to the template. A document set often contains
    # personal notes, drafts, and side files, and failing those would train
    # the reader to ignore this script. Era files are numbered, or titled
    # "Era ...", per references/document-structure.md.
    looks_like_era = (re.match(r"^\d+[-_]", name)
                      or re.search(r"^#\s+Era\b", text, re.M | re.I))

    if looks_like_era and not papers and words > 400:
        wrong_level = re.search(r"^##\s+(Result|Mechanism|Citation)\b",
                                text, re.M)
        hint = ("Section headings are at the wrong level: found '## Result' "
                "where the template uses '### Result'."
                if wrong_level else
                "No section named '### Result' was found in any '## Paper' "
                "block.")
        fails.append(
            f"{name}  no papers detected in a {words:,}-word file. {hint} "
            f"Papers are '## Name', sections are '### Result' and so on.")

    # Two features a real run silently skipped. Both are cheap to write and
    # both exist to catch a wrong anchor selection, so they are enforced.
    if looks_like_era and papers:
        if not LEFT_OUT_RE.search(text):
            fails.append(
                f"{name}  the gaps section does not record which papers were "
                f"considered and left out. Add a bullet naming them and why. "
                f"A named omission is a limitation; an unnoticed one is an "
                f"error.")
        if len(papers) >= 3 and not SHORT_ENTRIES_RE.search(text):
            warns.append(
                f"{name}  {len(papers)} full papers and no '## Short entries' "
                f"section. Either the era genuinely has no supporting papers, "
                f"or coverage was dropped instead of demoted. Add short "
                f"entries of three to six lines for the rest.")

    for title, start, body in papers:
        label = f"{name}:{start} [{title[:45]}]"
        joined = [ln for _, ln in body]

        # Required sections, present and in order.
        found = {}
        for key, pat in REQUIRED:
            for ln_no, ln in body:
                if re.match(pat, ln):
                    found[key] = ln_no
                    break
        missing = [k for k, _ in REQUIRED if k not in found]
        if missing:
            fails.append(f"{label}  missing section(s): {', '.join(missing)}")
        else:
            order = [found[k] for k, _ in REQUIRED]
            if order != sorted(order):
                fails.append(f"{label}  sections are out of order. Expected: "
                             f"Citation, The question, Result, Mechanism, "
                             f"Impact, Limitations.")

        # Mechanism parts.
        if "mechanism" in found:
            end = found.get("impact", 10 ** 9)
            mech = [ln for ln_no, ln in body
                    if found["mechanism"] < ln_no < end]
            mech_text = "".join(mech)
            absent = [p for p, pat in MECH_PARTS.items()
                      if not re.search(pat, mech_text, re.M | re.I)]
            if absent:
                fails.append(
                    f"{label}  Mechanism is missing labelled part(s): "
                    f"{', '.join(absent)}. Each needs its own heading or "
                    f"bold label, not one merged paragraph.")

        # Result, Impact and Limitations must all be scannable. These are
        # the three sections that carry findings, and prose hides findings.
        for key, nxt, advice in (
            ("result", "mechanism",
             "Lead with the finding as bullets, and put number comparisons "
             "in a table."),
            ("impact", "limitations",
             "List what changed and what descends from it as bullets."),
            ("limitations", None,
             "List each weakness as its own bullet, with the claim bolded."),
        ):
            if key not in found:
                continue
            end = found.get(nxt, 10 ** 9) if nxt else 10 ** 9
            sec = "".join(ln for ln_no, ln in body
                          if found[key] < ln_no < end)
            has_bullet = re.search(r"^\s*[-*]\s+\S", sec, re.M)
            has_table = re.search(r"^\|", sec, re.M)
            if not (has_bullet or has_table):
                fails.append(f"{label}  {key.capitalize()} has no bullets "
                             f"and no table. {advice}")

        # Important phrases should be bolded so a scanning reader can find
        # the claim without reading every line.
        for key in ("result", "impact", "limitations"):
            if key not in found:
                continue
            nxt = {"result": "mechanism", "impact": "limitations"}.get(key)
            end = found.get(nxt, 10 ** 9) if nxt else 10 ** 9
            sec = [ln for ln_no, ln in body if found[key] < ln_no < end]
            bullets = [l for l in sec if re.match(r"^\s*[-*]\s+\S", l)]
            if len(bullets) >= 3:
                bolded = [l for l in bullets if "**" in l]
                if not bolded:
                    warns.append(
                        f"{label}  {key.capitalize()} has {len(bullets)} "
                        f"bullets and none highlight a phrase in bold. Bold "
                        f"the claim so it can be scanned.")

        # Figure captions.
        for ln_no, ln in body:
            m = re.match(r"^!\[([^\]]*)\]", ln)
            if m and len(m.group(1).split()) > 18:
                warns.append(
                    f"{name}:{ln_no}  figure alt text is {len(m.group(1).split())} "
                    f"words. Keep alt short and put the explanation in an "
                    f"italic caption line below the image.")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    if not args:
        print(__doc__)
        return 2

    files = []
    for p in args:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                files += [os.path.join(root, n) for n in sorted(names)
                          if n.endswith(".md")]
        elif p.endswith(".md"):
            files.append(p)
    if not files:
        print("No markdown files found.")
        return 2

    fails, warns = [], []
    for f in files:
        check_file(f, fails, warns)

    print(f"Checked {len(files)} file(s)\n")
    if fails:
        print(f"FAIL ({len(fails)})")
        for f in fails:
            print("  " + f)
        print()
    if warns:
        print(f"REVIEW ({len(warns)})")
        for w in warns[:40]:
            print("  " + w)
        if len(warns) > 40:
            print(f"  ... and {len(warns) - 40} more")
        print()

    if not fails and not warns:
        print("Structure is consistent and the files are scannable.")
        return 0
    if fails or (strict and warns):
        return 1
    print("No hard failures. Review the warnings above.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
