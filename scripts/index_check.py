#!/usr/bin/env python3
"""Check the index (pp. 667–674) against the text: for each page an entry cites, look for a word of its heading (or
of the sub-entry, for a sub-entry) on that page, or on the pages "ff." covers. A miss is worth a look on the scan; it
is not always a mistake, since an entry can name a matter the page treats in other words.

    python3 scripts/index_check.py     # lists the misses
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconcile  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX = ROOT / "proofreading" / "index.md"


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"[^a-z]", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


def pages():
    """Each page's text, by its printed page."""
    t = TEXT.read_text(encoding="utf-8")
    return {reconcile.printed_page(int(n)): fold(b)
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def main():
    text = pages()
    src = re.sub(r"<!--.*?-->", "", INDEX.read_text(encoding="utf-8"), flags=re.S)
    misses, refs, head = [], 0, ""
    for line in src.splitlines():
        if not line.strip():
            continue
        sub = line.startswith("- ")
        words = re.findall(r"[A-Za-zÀ-ž’-]{4,}", re.sub(r"\d.*", "", line.replace("*", "")))
        if not sub:
            head = words[0] if words else line
        keys = {fold(w)[:6] for w in words[:4] + [head]} - {"causat"} if sub else {fold(head)[:6]}
        keys = {k for k in keys if len(k) >= 4}
        for m in re.finditer(r"(?<![\w.])(\d{1,3})(?:-(\d{1,3}))?(,? (?:ff\.|etc\.))?(?![\w])", line):
            a = int(m.group(1))
            if m.group(2):
                last = int(m.group(2)) if len(m.group(2)) == len(m.group(1)) else int(m.group(1)[:-len(m.group(2))] + m.group(2))
            else:
                last = a + 3 if m.group(3) else a
            refs += 1
            if not any(k in text.get(q, "") for q in range(a, last + 1) for k in keys):
                misses.append(f"{line[:60]}: {m.group(0)}")
    print(f"{refs} references; {len(misses)} where the heading's words aren't found:")
    for x in misses:
        print("  " + x)


if __name__ == "__main__":
    main()
