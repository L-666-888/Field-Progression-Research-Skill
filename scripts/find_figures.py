#!/usr/bin/env python3
"""
find_figures.py - discover the REAL figure image URLs for an arXiv paper.

Why this exists: you cannot guess figure URLs. The obvious guess
(.../assets/x1.png) is wrong for most papers, and ar5iv answers wrong
guesses with HTTP 200 plus a "no image available" placeholder image, so a
status-code check will tell you the link is fine when it is not.

This script reads the paper's rendered HTML, extracts the image sources that
are actually referenced, and pairs each with its nearest caption so you can
tell which figure is which before you embed anything.

Usage:
    python find_figures.py 2201.11903
    python find_figures.py 2201.11903 2205.11916 1909.01066
    python find_figures.py https://arxiv.org/abs/2201.11903

Exit codes: 0 if at least one figure was found for every paper, 1 otherwise.

Stdlib only. No dependencies.
"""

import hashlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (compatible; field-progression/1.0; +figure-discovery)"
TIMEOUT = 45

# ar5iv serves this exact file when its LaTeX conversion produced no asset.
# Same bytes every time, so the hash is a reliable detector.
PLACEHOLDER_MD5 = "ded85833de1226c2b391743296455b30"
PLACEHOLDER_SIZE = 20498


def fetch(url):
    """Return (bytes, final_url) or (None, None)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read(), resp.geturl()
    except (urllib.error.URLError, urllib.error.HTTPError, OSError):
        return None, None


def normalize(arxiv_id):
    """Accept a bare id, an abs/pdf/html URL, or an id with a version suffix."""
    arxiv_id = arxiv_id.strip()
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", arxiv_id)
    if m:
        return m.group(1)
    # Old-style ids such as cs/0701001
    m = re.search(r"([a-z\-]+(?:\.[A-Z]{2})?/\d{7})", arxiv_id)
    return m.group(1) if m else arxiv_id


def extract(html, base):
    """Extract (image_url, caption) pairs from rendered paper HTML."""
    text = html.decode("utf-8", errors="ignore")

    imgs = []
    for m in re.finditer(r'src="([^"]+\.(?:png|jpg|jpeg))"', text, re.I):
        src = m.group(1)
        # arXiv's own site furniture, not paper figures.
        if "/static/" in src or "ar5iv.png" in src:
            continue
        imgs.append((m.start(), src))

    caps = []
    for m in re.finditer(r"<figcaption.*?</figcaption>", text, re.S | re.I):
        cap = re.sub(r"<[^>]+>", " ", m.group(0))
        cap = re.sub(r"\s+", " ", cap).strip()
        if cap:
            caps.append((m.start(), cap))

    out = []
    for pos, src in imgs:
        # urljoin gets the relative-path cases right. Naive concatenation does
        # not: arXiv serves src="2201.11903v6/fig.png" from a page at
        # /html/2201.11903, which resolves to /html/2201.11903v6/fig.png.
        url = urllib.parse.urljoin(base, src)
        nearest = ""
        if caps:
            nearest = min(caps, key=lambda c: abs(c[0] - pos))[1]
        out.append((url, nearest))

    # De-duplicate, preserving order.
    seen, uniq = set(), []
    for url, cap in out:
        if url not in seen:
            seen.add(url)
            uniq.append((url, cap))
    return uniq


def check(url):
    """Return a short verdict on whether the URL is a usable figure."""
    data, _ = fetch(url)
    if data is None:
        return "UNREACHABLE", 0
    md5 = hashlib.md5(data).hexdigest()
    if md5 == PLACEHOLDER_MD5 or len(data) == PLACEHOLDER_SIZE:
        return "PLACEHOLDER", len(data)
    if not (data[:8].startswith(b"\x89PNG") or data[:3] == b"\xff\xd8\xff"):
        return "NOT-AN-IMAGE", len(data)
    if len(data) < 3000:
        return "SUSPICIOUSLY-SMALL", len(data)
    return "OK", len(data)


def run(arxiv_id):
    paper = normalize(arxiv_id)
    print(f"\n=== {paper} ===")

    sources = [
        ("arxiv-html", f"https://arxiv.org/html/{paper}"),
        ("ar5iv", f"https://ar5iv.labs.arxiv.org/html/{paper}"),
    ]

    for label, url in sources:
        html, final = fetch(url)
        if not html or len(html) < 2000:
            print(f"  [{label}] no usable HTML")
            continue

        figures = extract(html, final or url)
        if not figures:
            print(f"  [{label}] HTML exists but contains no figure images")
            print("           (figures are probably vector graphics compiled "
                  "from LaTeX; describe them in text instead)")
            continue

        print(f"  [{label}] {len(figures)} candidate image(s)")
        good = 0
        for u, cap in figures:
            verdict, size = check(u)
            mark = "OK " if verdict == "OK" else "!! "
            print(f"    {mark}{verdict:<18} {size:>9,} B  {u}")
            if cap:
                print(f"        caption: {cap[:150]}")
            if verdict == "OK":
                good += 1
        if good:
            return True

    print("  RESULT: no usable figure images found for this paper.")
    print("  Do not invent a URL. Describe the figure in prose instead.")
    return False


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    results = [run(a) for a in sys.argv[1:]]
    print("\n" + "=" * 60)
    print(f"papers with usable figures: {sum(results)}/{len(results)}")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
