#!/usr/bin/env python3
"""
verify_assets.py - check that every image and link in a finished document set
actually works, by content and not by status code.

The trap this exists to catch: ar5iv answers a request for a figure it failed
to convert with HTTP 200, content-type image/png, and a picture that reads
"NO IMAGE AVAILABLE". A status-code check passes. The reader sees a broken
document. Only downloading the bytes reveals it.

Checks performed:
  1. Remote images     - downloaded, hashed, screened for placeholders,
                         verified to be real image bytes
  2. Local images      - file exists on disk
  3. Internal links    - target .md file exists
  4. External links    - reachable (with --links, slower)
  5. Duplicate images  - the same image embedded under different captions,
                         which usually means a wrong URL was copied

Usage:
    python verify_assets.py path/to/docs/
    python verify_assets.py path/to/docs/ --links
    python verify_assets.py file1.md file2.md

Exit codes: 0 if everything passes, 1 if any check fails.

Stdlib only. No dependencies.
"""

import hashlib
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

UA = "Mozilla/5.0 (compatible; field-progression/1.0; +asset-verification)"
TIMEOUT = 45
MIN_IMAGE_BYTES = 3000

# Known "conversion failed" placeholders. Add any others you meet.
PLACEHOLDER_HASHES = {
    "ded85833de1226c2b391743296455b30": "ar5iv 'no image available'",
}
PLACEHOLDER_SIZES = {20498: "ar5iv 'no image available'"}

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")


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


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.read(), r.status, r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return None, e.code, ""
    except (urllib.error.URLError, OSError):
        return None, 0, ""


def is_image(data):
    return (data[:8].startswith(b"\x89PNG")
            or data[:3] == b"\xff\xd8\xff"
            or data[:6] in (b"GIF87a", b"GIF89a")
            or data[:4] == b"RIFF"
            or data.lstrip()[:5].lower() == b"<?xml"
            or data.lstrip()[:4].lower() == b"<svg")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check_links = "--links" in sys.argv
    if not args:
        print(__doc__)
        return 2

    files = collect(args)
    if not files:
        print("No markdown files found.")
        return 2

    print(f"Scanning {len(files)} file(s)\n")

    failures = []
    remote_seen = {}
    hash_to_urls = defaultdict(set)
    n_remote = n_local = n_internal = n_external = 0

    for path in files:
        base = os.path.dirname(path) or "."
        with open(path, encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()

        for i, line in enumerate(lines, 1):
            for alt, target in IMAGE_RE.findall(line):
                loc = f"{os.path.basename(path)}:{i}"

                if target.startswith(("http://", "https://")):
                    n_remote += 1
                    if target in remote_seen:
                        verdict, note = remote_seen[target]
                    else:
                        data, status, ctype = fetch(target)
                        if data is None:
                            verdict, note = "FAIL", f"unreachable (HTTP {status})"
                        else:
                            h = hashlib.md5(data).hexdigest()
                            hash_to_urls[h].add(target)
                            if h in PLACEHOLDER_HASHES:
                                verdict = "FAIL"
                                note = f"PLACEHOLDER: {PLACEHOLDER_HASHES[h]}"
                            elif len(data) in PLACEHOLDER_SIZES:
                                verdict = "FAIL"
                                note = (f"PLACEHOLDER by size: "
                                        f"{PLACEHOLDER_SIZES[len(data)]}")
                            elif not is_image(data):
                                verdict = "FAIL"
                                note = f"not image bytes (content-type {ctype})"
                            elif len(data) < MIN_IMAGE_BYTES:
                                verdict = "WARN"
                                note = f"only {len(data)} bytes, check it"
                            else:
                                verdict, note = "OK", f"{len(data):,} bytes"
                        remote_seen[target] = (verdict, note)

                    if verdict != "OK":
                        failures.append(f"{loc}  [{verdict}] {note}\n"
                                        f"          {target}")
                        print(f"  {verdict}  {loc}  {note}")

                else:
                    n_local += 1
                    resolved = os.path.join(base, urllib.parse.unquote(target))
                    if not os.path.isfile(resolved):
                        failures.append(f"{loc}  [FAIL] local image missing: "
                                        f"{target}")
                        print(f"  FAIL  {loc}  local image missing: {target}")

            for text, target in LINK_RE.findall(line):
                loc = f"{os.path.basename(path)}:{i}"
                if target.startswith(("http://", "https://")):
                    if check_links:
                        n_external += 1
                        data, status, _ = fetch(target)
                        if data is None and status in (0, 404, 410):
                            failures.append(f"{loc}  [FAIL] dead link "
                                            f"(HTTP {status}): {target}")
                            print(f"  FAIL  {loc}  dead link "
                                  f"(HTTP {status}): {target}")
                elif target.endswith(".md") or ".md#" in target:
                    n_internal += 1
                    fname = target.split("#")[0]
                    if fname and not os.path.isfile(os.path.join(base, fname)):
                        failures.append(f"{loc}  [FAIL] internal link target "
                                        f"missing: {target}")
                        print(f"  FAIL  {loc}  internal link target missing: "
                              f"{target}")

    # The same image bytes under two different URLs is nearly always a
    # copy-paste error, and it is invisible to every other check.
    dupes = {h: u for h, u in hash_to_urls.items() if len(u) > 1}

    print("\n" + "=" * 62)
    print(f"remote images : {n_remote}")
    print(f"local images  : {n_local}")
    print(f"internal links: {n_internal}")
    if check_links:
        print(f"external links: {n_external}")
    if dupes:
        print(f"\nNOTE: {len(dupes)} image(s) appear under more than one URL. "
              "Usually a wrong URL was copied:")
        for h, urls in dupes.items():
            for u in sorted(urls):
                print(f"   {h[:8]}  {u}")
    print()

    if failures:
        print(f"FAILED: {len(failures)} problem(s)\n")
        for f in failures:
            print("  " + f)
        print("\nFix each one, or remove the image and its caption. "
              "Never leave a broken embed in a finished document.")
        return 1

    print("All assets and links verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
