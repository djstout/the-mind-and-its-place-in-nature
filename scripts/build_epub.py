#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Space, Time, and Deity* (Samuel Alexander, the Gifford Lectures at Glasgow
1916–1918; Macmillan and Co., London, 1920, in two volumes), with the Preface to the New Impression of 1927 and the
corrections that impression made in Volume I.

    python3 scripts/build_epub.py      # writes build/Space, Time, and Deity.epub

Sources, all made from free readings of the scans and settled on the scans themselves (docs/plan.md):
  proofreading/text-final.md      the text of both volumes, page by page (scripts/layout.py, notes.py, find_italics.py);
                                  its markup is described in scripts/layout.py; ⟦…⟧ is a marginal note
  proofreading/preface-1927.md    the Preface to the New Impression (1927), set from the 1927 scan
  proofreading/index.md           the index, an entry to a line
  proofreading/about.html         the note on the text
  artwork/figure-N.jpg            the five diagrams of Book I, chapter i

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDFs, Volume II's with 1000 added. A page is
labelled with its volume, as the index cites it: i.185, ii.143; the preliminary pages i.v, ii.vii. Volume I's printed
page is N - 20 from the Introduction (PDF 21, p. 1) and its roman page N - 4; Volume II's is N - 1020 and N - 1004. The
Preface to the New Impression was printed in 1927, not in the edition these page numbers are of, so its pages carry
no markers; its notes give its own pages.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
PREFACE_1927 = ROOT / "proofreading" / "preface-1927.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
OUT = ROOT / "build" / "Space, Time, and Deity.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/space-time-and-deity/1920"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/space-time-and-deity"
SCANS = ["https://archive.org/details/spacetimedeity0000alex", "https://archive.org/details/spacetimedeity0000giff"]
SCAN_1927 = "https://archive.org/details/in.ernet.dli.2015.207494"

ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi",
         "xvii", "xviii", "xix", "xx", "xxi", "xxii", "xxiii", "xxiv"]
VOL1 = range(5, 368)          # i.i (the half-title) to i.347
VOL2 = range(1005, 1458)      # ii.i to ii.437, the last page of the index
INDEX_PAGES = range(1451, 1458)
FIGURES = ROOT / "artwork"
CONTENTS_PAGES = [*range(13, 21), *range(1011, 1020)]      # the printed Contents of each volume


def page_label(pdf):
    if pdf in VOL1:
        return "i." + (ROMAN[pdf - 4] if pdf < 21 else str(pdf - 20))
    if pdf in VOL2:
        return "ii." + (ROMAN[pdf - 1004] if pdf < 1021 else str(pdf - 1020))
    return None


def page_order(label):
    vol, p = label.split(".")
    return (len(vol), 0 if p in ROMAN else 1, ROMAN.index(p) if p in ROMAN else int(p))


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# The book's divisions, as its Contents give them: Book -> (title, the page it begins on, chapters)
BOOKS = {"I": ("Space-Time", "i.35", 6), "II": ("The Categories", "i.183", 10),
         "III": ("The Order and Problems of Empirical Existence", "ii.3", 10), "IV": ("Deity", "ii.341", 3)}
# Each figure's width as a share of the text's, as printed (the column is about 1,390 pixels of the scan)
FIGURE_WIDTH = {1: 66, 2: 92, 3: 72, 4: 80, 5: 97}
FIGURE_ALT = {
    1: "Diagram: a straight line with the points C, A, C, B, C marked along it.",
    2: "Diagram, two lines side by side: on the first the instants A, B, A stand over the points a, b, a₁, with the "
       "point a₂ before a; on the second A and B stand over a and b, and the line turns down at b to the point a₁, "
       "marked A.",
    3: "Diagram: a (A) set above a straight line marked X, A₁, A, B, A₁, with the points x and b beneath it.",
    4: "Diagram: a straight line marked C, A, C, B, C over the points c₃, a, c₂, b, c₁, with a line rising from b to "
       "c (C).",
    5: "Diagram: c (C) set above a straight line marked X, A, B, A₁, C, A₁, with the points x and b beneath it.",
}
# Index entries whose first page number names no volume: the volume, read in the text
INDEX_VOLUME = {"Eurytus": "i", "Religious sentiment": "ii", "Smith, Adam": "ii", "Sorley": "ii"}


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NOTE_LINE = layout.NOTE_LINE


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; a numeral (XI, LXX) stays as it is."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;])[A-ZÄÖÜ][A-ZÄÖÜ’]*[A-ZÄÖÜ](?![\w’])", sc, s)


def typeset(s, refs=None):
    """Escape, then italics (*...*), capitals, page markers and note references ([^n])."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    s = re.sub(r"\[\^(\d+)\]", (lambda m: refs(int(m.group(1)))) if refs else (lambda m: ""), s)
    return s


def unmarked(s):
    """A heading without its page markers and note references, its italics kept."""
    return re.sub(r"\[\^\d+\]|" + PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s)


def plain(s):
    """A heading for the contents and the tab: no marks, notes or asterisks."""
    return unmarked(s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, number=None, title="", file="", book=None):
        self.kind, self.first, self.number, self.title, self.file, self.book = kind, first, number, title, file, book
        self.marks = ""
        self.blocks = []          # [kind, text] or [kind, [lines]]


USED = []
ALL_NOTES = {}    # n: (text, page label); each section takes those it refers to
P27 = 100000      # the 1927 Preface's notes, numbered after the book's


def load_pages():
    """The text's pages, and an empty page for each the text has none for (a half-title, a blank), so that its marker
    goes with what follows."""
    t = TEXT.read_text(encoding="utf-8")
    pages = {int(n): [x for x in b.split("\n") if x.strip()]
             for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}
    for p in [*VOL1, *VOL2]:
        if p >= 9 and p <= layout.LAST and p not in CONTENTS_PAGES:    # title page, Contents, index carry their own
            pages.setdefault(p, [])
    return pages


def sections_from_text(pages, words):
    secs = []
    sec = None
    pending = []                  # page labels not yet placed
    book = None

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    for pdf in sorted(pages):
        pending.append(page_label(pdf))
        for line in pages[pdf]:
            if line == "# Preface":
                new(Section("front", pdf, title="Preface to the First Edition", file="preface-1920.xhtml"))
                continue
            if line == "# Introduction":
                new(Section("front", pdf, title="Introduction", file="introduction.xhtml"))
                continue
            m = re.match(r"# Book ([IV]+): (.+)", line)
            if m:
                book = m.group(1)
                new(Section("book", pdf, book, m.group(2), f"book{roman_value(book)}.xhtml", book))
                continue
            m = re.match(r"## Chapter ([IVX]+): (.+)", line)
            if m:
                new(Section("chapter", pdf, m.group(1), m.group(2),
                            f"b{roman_value(book)}ch{roman_value(m.group(1)):02d}.xhtml", book))
                continue
            m = re.match(r"## Supplementary Note: (.+)", line)
            if m:
                k = sum(s.kind == "note" for s in secs) + 1
                new(Section("note", pdf, None, m.group(1), f"suppl{k}.xhtml", book))
                continue
            m = re.match(r"## (Postscript .+)", line)
            if m:
                sec.blocks.append(["section", mark() + m.group(1)])
                continue
            m = re.match(r"\{figure (\d+)\}", line)
            if m:
                sec.blocks.append(["figure", mark(), int(m.group(1))])
                continue
            m = re.match(r"### (.+)", line)
            if m:
                sec.blocks.append(["section", mark() + m.group(1)])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                n = int(m.group(1))
                if n in ALL_NOTES:
                    sys.exit(f"note {n} twice")
                ALL_NOTES[n] = (m.group(2), page_label(pdf))
                continue
            if line == "{break}":
                sec.blocks.append(["break", mark()])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            if line.startswith("| "):
                if sec.blocks and sec.blocks[-1][0] == "poem":
                    sec.blocks[-1][1].append(mark() + line[2:])
                else:
                    sec.blocks.append(["poem", [mark() + line[2:]]])
                continue
            small = line.startswith("> ")
            if small:
                line = line[2:]
            if line.startswith("+ "):
                prev = next((b for b in reversed(sec.blocks) if b[0] in ("p", "small")), None)
                if prev is None or sec.blocks[-1] is not prev:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["small" if small else "p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


def preface_1927(words):
    """The Preface to the New Impression, from its own file: no page markers (see above); its notes numbered after
    the book's, each with its 1927 page."""
    sec = Section("front", None, title="Preface to the New Impression", file="preface-1927.xhtml")
    for line in PREFACE_1927.read_text(encoding="utf-8").split("\n"):
        if not line.strip() or line.startswith("# "):
            continue
        if line.startswith("<!--"):
            continue
        line = re.sub(r"\[\^(\d+)\]", lambda m: f"[^{P27 + int(m.group(1))}]", line)
        m = re.match(r"\[\^(\d+)\]: (.+)", line)
        if m:
            ALL_NOTES[int(m.group(1))] = (m.group(2), None)
            continue
        m = re.match(r"\{signature\} (.+)", line)
        if m:
            if sec.blocks[-1][0] == "signature":
                sec.blocks[-1][1].append(m.group(1))
            else:
                sec.blocks.append(["signature", [m.group(1)]])
            continue
        if line == "{break}":
            sec.blocks.append(["break", ""])
            continue
        if line.startswith("+ "):
            sec.blocks[-1][1] = layout.join_lines(sec.blocks[-1][1], line[2:], words)
            continue
        sec.blocks.append(["p", line])
    return sec


NOTE_PAGE_1927 = {}


def note_pages_1927():
    """Each 1927 note mark's page, read from the file in order (a paragraph may run over several pages)."""
    page = None
    for line in PREFACE_1927.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"<!-- Page 1927\.([ivx]+) -->", line)
        if m:
            page = m.group(1)
            continue
        if not line.startswith("[^"):
            for n in re.findall(r"\[\^(\d+)\]", line):
                NOTE_PAGE_1927[P27 + int(n)] = page


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks="", subtitles=()):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    for s in subtitles:
        out += f'<p class="chapter-subtitle">{s}</p>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


class Notes:
    """A section's notes. The book numbers them afresh on each page; this edition numbers them through each chapter,
    and gives the page of each."""

    def __init__(self):
        self.notes, self.used = ALL_NOTES, []

    def ref(self, n):
        if n not in self.notes:
            sys.exit(f"reference {n} but no such note")
        if n in self.used:
            sys.exit(f"note {n} referred to twice")
        self.used.append(n)
        k = len(self.used)
        return (f'<a class="fn-ref" id="fnref-{k}" href="#fn-{k}" epub:type="noteref" role="doc-noteref">'
                f'<sup>{k}</sup></a>')

    def body(self, t):
        """A note's text; its verse, after a line separator and a bar, a line to a line. A note may refer to a note
        of its own (ii.172), which follows it."""
        parts = t.split(NOTE_LINE)
        out = []
        for k, p in enumerate(parts):
            if p.startswith("| "):
                out.append(f'<span class="note-line">{typeset(p[2:], self.ref)}</span>')
            elif k:
                out.append(f'<span class="note-prose">{typeset(p, self.ref)}</span>')
            else:
                out.append(typeset(p, self.ref))
        return "".join(out)

    def html(self):
        if self.used != sorted(self.used):
            sys.exit(f"notes out of order: {self.used}")
        if not self.used:
            return ""
        out = self._html()
        if self.used != sorted(self.used):
            sys.exit(f"notes out of order: {self.used}")
        return out

    def _html(self):
        rows = []
        k = 0
        while k < len(self.used):           # a note's own note joins the list as it is set
            n = self.used[k]
            k += 1
            t, label = self.notes[n]
            where = f"p. {label}" if label else f"1927, p. {NOTE_PAGE_1927[n]}"
            back = f'<a class="fn-back" href="#fnref-{k}" title="Back to the text">{k}</a> '
            rows.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{k}"><p>'
                        f'{back}{self.body(t)} <span class="fn-page">({where})</span></p></aside>')
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                '<h2 class="footnotes-heading">Notes</h2>' + "\n".join(rows) + "</section>")


def take_glosses(s):
    """A paragraph's marginal notes (⟦…⟧), taken out of its text: each set before the paragraph as a gloss."""
    glosses = [f'<p class="gloss">{typeset(g)}</p>' for g in re.findall(r"⟦([^⟧]*)⟧", s)]
    s = re.sub(r"⟦[^⟧]*⟧", "", s)       # each stands after a space, or opens the paragraph: the text closes up
    return s, glosses


def body_html(sec, notes):
    out = []
    opening = True
    for b in sec.blocks:
        kind = b[0]
        if kind == "section":
            out.append(f'<h2 class="section-heading">{typeset(b[1], notes.ref)}</h2>')
        elif kind in ("p", "small"):
            text, glosses = take_glosses(b[1])
            out.extend(glosses)
            cls = "small-print" if kind == "small" else ("first" if opening else "")
            out.append(f'<p class="{cls}">{typeset(text, notes.ref)}</p>' if cls else
                       f"<p>{typeset(text, notes.ref)}</p>")
        elif kind == "figure":
            n = b[2]
            out.append(f'<div class="figure line-drawing">{typeset(b[1])}<p class="figure-img"><img '
                       f'src="images/figure-{n}.jpg" style="width: {FIGURE_WIDTH[n]}%" '
                       f'alt="{html.escape(FIGURE_ALT[n])}"/></p></div>')
        elif kind == "poem":
            out.append('<div class="poem">' + "".join(f'<p class="line">{typeset(l, notes.ref)}</p>' for l in b[1])
                       + "</div>")
        elif kind == "break":
            out.append(f'<p class="scene-break">{typeset(b[1])}*   *   *</p>')
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        opening = kind in ("section", "break", "figure")
    return out


def doc_title(sec):
    if sec.kind == "chapter":
        return f"Book {sec.book}, Chapter {sec.number}: {plain(sec.title)}"
    if sec.kind == "book":
        return f"Book {sec.number}: {plain(sec.title)}"
    if sec.kind == "note":
        return f"Supplementary Note: {plain(sec.title)}"
    return sec.title


def section_doc(sec, secs):
    notes = Notes()
    kicker = {"chapter": f"Book {sec.book} · Chapter {sec.number}", "book": f"Book {sec.number}",
              "note": "Supplementary Note"}.get(sec.kind)
    head = header(typeset(sec.title, notes.ref), kicker, typeset(sec.marks))
    body = body_html(sec, notes)
    if sec.kind == "book":            # a Book's page: its chapters, as its half-title stood before them
        chs = [s for s in secs if s.book == sec.number and s.kind in ("chapter", "note")]
        body.append('<ul class="toc-list">' + "".join(
            f'<li><a href="{s.file}">{"Chapter " + s.number + ". " if s.kind == "chapter" else "Supplementary Note: "}'
            f'{typeset(unmarked(s.title))}</a></li>' for s in chs) + "</ul>")
    foot = notes.html()
    USED.extend(notes.used)
    return page_doc(doc_title(sec), head + "\n".join(body) + foot)


def index_doc(page_file):
    """The index as printed, each page number linked to its page in the volume the entry names."""
    linked = 0
    rows, letters, letter = [], [], None
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    entries = []          # [page markers before it, text]
    marks = PB_OPEN + page_label(INDEX_PAGES[0] - 1) + PB_CLOSE      # the blank page before it
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += PB_OPEN + page_label(int(m.group(1))) + PB_CLOSE
            continue
        if not line.strip():
            continue
        if line.startswith("+ "):
            entries[-1][1] += " " + marks + line[2:]
        else:
            entries.append([marks, line])
        marks = ""

    for marks, line in entries:
        c = re.sub(r"^[‘*“]+", "", line)[0].upper()
        if c != letter:
            letter = c
            letters.append(c)
            rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        vol = next((v for k, v in INDEX_VOLUME.items() if line.startswith(k)), None)
        body = re.sub(r"(?<=\d)-(?=\d)", "–", typeset(line))           # ranges: 183–90, a range linking its first page

        def link(m):
            nonlocal vol, linked
            if m.group("vol"):
                vol = m.group("vol")
                return m.group(0)
            if m.group("roman"):
                label = f"{vol}.{m.group('roman')}"
                shown = m.group(0)
            else:
                label = f"{vol}.{m.group('n')}"
                shown = m.group("n")
            if vol is None or label not in page_file:
                sys.exit(f"index: {label} is not in the book ({line[:50]!r})")
            linked += 1
            pre = m.group(0)[:-len(shown)]
            return f'{pre}<a class="idx-link" href="{page_file[label]}#p{label}">{shown}</a>'

        # a volume (i. or ii.) before a number sets it; "i. p. vii" is a roman page; Bk. and ch. numbers are not pages
        body = re.sub(r"(?P<vol>(?<![\w.])i{1,2}(?=\. (?:\d|p\. )))|(?<=p\. )(?P<roman>[ivx]+)(?=\.)"
                      r"|(?<![\w.;&#–])(?<!ch\. )(?P<n>\d{1,3})(?!\w)(?![.)]\s*[A-Z(])(?!\))",
                      link, body)
        rows.append(f'<p class="idx-entry">{typeset(marks)}{body}</p>')
    out = [header("Index"),
           '<p class="readers-note first">The book’s index, which gives each page with its volume (i. or ii.). Tap a '
           'page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc("Space, Time, and Deity", f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i.i")}{pb("i.ii")}{pb("i.iii")}1920 · Anamnesis Edition</p>
  <h1 class="book-title">Space, Time, and Deity</h1>
  <p class="book-subtitle">The Gifford Lectures at Glasgow, 1916–1918</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">S. Alexander</p>
  <p class="colophon-small"><i>M.A., LL.D., F.B.A. · Hon. Fellow of Lincoln College, Oxford · Professor of Philosophy
  in the University of Manchester</i></p>
  <p class="colophon-small">In Two Volumes</p>
  <p class="colophon-small">Macmillan and Co., Limited · St. Martin’s Street, London · 1920</p>
  <p class="colophon-small">With the Preface to the New Impression of 1927</p>
  <p class="colophon-small">{pb("i.iv")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def glosses_of(sec):
    """A chapter's marginal notes and section headings, in order, each with the page it stands on."""
    out = []
    page = page_label(sec.first)
    for b in sec.blocks:
        if b[0] == "figure":
            continue
        t = b[1] if isinstance(b[1], str) else " ".join(b[1])
        for m in re.finditer(r"\x03([^\x04]+)\x04|⟦([^⟧]*)⟧", t):
            if m.group(1):
                page = m.group(1)
            elif b[0] in ("p", "small"):
                out.append(("gloss", m.group(2), page))
        if b[0] == "section":
            out.append(("section", plain(b[1]), page))
    return out


def contents_page(secs, has_index, page_file):
    """The Contents: the prefaces and Introduction, each Book with its chapters, and under each chapter its sections
    and the marginal notes that run beside its text, as the printed Contents list its topics, each linked to its
    page."""
    def at(label):
        return f'{page_file[label]}#p{label}'

    def topics(s):
        parts = []
        for kind, t, pg in glosses_of(s):
            t = typeset(t.rstrip("."))
            if kind == "section":
                parts.append(f'<b>{t}</b>')
            else:
                parts.append(f'<a href="{at(pg)}">{t}</a><span class="toc-orig">, {pg.split(".")[1]}</span>')
        return "; ".join(parts)

    rows = ['<ul class="toc-list">']
    for s in secs:
        if s.kind == "front":
            pg = f' <span class="toc-pg">p. {page_label(s.first)}</span>' if s.first else ""
            rows.append(f'<li><a href="{s.file}">{html.escape(s.title)}</a>{pg}</li>')
            if s.title == "Introduction" and glosses_of(s):
                rows[-1] = rows[-1][:-5] + f'<br/><span class="toc-sub">{topics(s)}.</span></li>'
    rows.append("</ul>")
    for s in secs:
        if s.kind == "book":
            if s.number == "III":
                rows.append(f'<p class="toc-volume">{"".join(pb(page_label(p)) for p in range(1011, 1020))}'
                            f'Volume II</p>')
            rows.append(f'<h2 class="toc-group"><a href="{s.file}">Book {s.number}: {typeset(unmarked(s.title))}</a>'
                        f'</h2><ul class="toc-list">')
            for c in secs:
                if c.book == s.number and c.kind in ("chapter", "note"):
                    name = (f"{c.number}. " if c.kind == "chapter" else "Supplementary Note: ") + typeset(unmarked(c.title))
                    sub = topics(c)
                    rows.append(f'<li><a href="{c.file}">{name}</a> <span class="toc-pg">p. {page_label(c.first)}</span>'
                                + (f'<br/><span class="toc-sub">{sub}.</span>' if sub else "") + "</li>")
            rows.append("</ul>")
    rows.append('<ul class="toc-list">')
    if has_index:
        rows.append('<li><a href="index.xhtml">Index</a> <span class="toc-pg">p. ii.431</span></li>')
    rows.append('</ul><h2 class="toc-group">Anamnesis Edition</h2><ul class="toc-list">'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    body = "\n".join(rows)
    marks = "".join(pb(page_label(p)) for p in range(13, 21))      # the printed Contents, pp. ix–xvi
    body = body.replace('<li>', f'<li>{marks}', 1)
    return page_doc("Contents", header("Contents") + body)


def nav_doc(secs, page_targets, has_index):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="contents.xhtml">Contents</a></li>']
    toc += [f'<li><a href="{s.file}">{html.escape(s.title)}</a></li>' for s in secs if s.kind == "front"]
    for s in secs:
        if s.kind == "book":
            toc.append(f'<li><a href="{s.file}">Book {s.number}: {html.escape(plain(s.title))}</a><ol>' + "".join(
                f'<li><a href="{c.file}">'
                f'{(c.number + ". ") if c.kind == "chapter" else "Supplementary Note: "}{html.escape(plain(c.title))}'
                f'</a></li>' for c in secs if c.book == s.number and c.kind in ("chapter", "note")) + "</ol></li>")
    if has_index:
        toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="introduction.xhtml">Introduction</a></li>
{'<li><a epub:type="index" href="index.xhtml">Index</a></li>' if has_index else ""}
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scans it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>Space, Time, and Deity</dc:title>
<dc:creator id="author">Samuel Alexander</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1920</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>Samuel Alexander's Gifford Lectures at Glasgow, 1916–1918: a metaphysics in which Space-Time is the stuff of all things, from which matter, life and mind emerge in turn and toward which deity, the next quality, is always on the way. Both volumes of the first edition (Macmillan, London, 1920) in one book, with the Preface to the New Impression of 1927 and that impression's corrections. Rebuilt from scans, keeping the page numbers of both volumes, the marginal notes, the diagrams and the index, with the footnotes linked.</dc:description>
<dc:source>{SCANS[0]}</dc:source>
<dc:source>{SCANS[1]}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked notes, the printed page numbers of both volumes, and a text description of each of the five diagrams.</meta>
<meta property="pageBreakSource">Space, Time, and Deity, Macmillan and Co., London, 1920, 2 vols.</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def check_structure(secs):
    bad = []
    for b, (title, first, nch) in BOOKS.items():
        s = next((s for s in secs if s.kind == "book" and s.number == b), None)
        if s is None:
            bad.append(f"Book {b} missing")
            continue
        if plain(s.title) != title:
            bad.append(f"Book {b}: {s.title!r}")
        chs = [c for c in secs if c.kind == "chapter" and c.book == b]
        if [c.number for c in chs] != [ROMAN[k].upper() for k in range(1, nch + 1)]:
            bad.append(f"Book {b}: chapters {[c.number for c in chs]}")
        if chs and page_label(chs[0].first) != first:
            bad.append(f"Book {b}: chapter I begins {page_label(chs[0].first)}, the Contents say {first}")
    if sum(s.kind == "note" for s in secs) != 3:
        bad.append("not three Supplementary Notes")
    if bad:
        sys.exit("the text is not the book's structure:\n  " + "\n  ".join(bad))


def with_dimensions(doc):
    """Give every image its width and height, which KOReader needs to lay out a page before the image loads."""
    def add(m):
        tag = m.group(0)
        src = re.search(r'src="images/([^"]+)"', tag)
        if " width=" in tag or not src:
            return tag
        name = src.group(1)
        with Image.open(COVER if name == "cover.jpg" else FIGURES / name) as im:
            w, h = im.size
        return tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
    return re.sub(r"<img [^>]*>", add, doc)


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)
    check_structure(secs)
    note_pages_1927()
    secs.insert(0, preface_1927(words))
    has_index = INDEX_MD.exists()

    docs = {}
    if COVER.exists():
        with Image.open(COVER) as im:
            cw, ch = im.size
        docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                       f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["contents.xhtml"] = ""                      # in its place; written once the pages are known
    for s in secs:
        docs[s.file] = section_doc(s, secs)
        if "⟦" in docs[s.file] or "⟧" in docs[s.file]:
            sys.exit(f"{s.file}: a marginal note left in the text")
    nnotes = len(USED)
    if sorted(USED) != sorted(ALL_NOTES):
        sys.exit(f"notes without a reference: {sorted(set(ALL_NOTES) - set(USED))}")
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    for p in CONTENTS_PAGES:
        page_file[page_label(p)] = "contents.xhtml"
    if has_index:
        idx_marks = {page_label(p): "index.xhtml" for p in [INDEX_PAGES[0] - 1, *INDEX_PAGES]}
        docs["index.xhtml"], nlinks = index_doc({**page_file, **idx_marks})
    else:
        nlinks = 0
    docs["contents.xhtml"] = contents_page(secs, has_index, page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    page_targets.sort(key=lambda t: page_order(t[0]))
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1})}")
    expected = [page_label(p) for p in [*VOL1, *VOL2] if has_index or p < INDEX_PAGES[0] - 1]
    lost = [l for l in expected if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    extra = [l for l in labels if l not in set(expected)]
    if extra:
        sys.exit(f"page markers for no page: {extra}")

    files = list(docs)
    images = (["cover.jpg"] if COVER.exists() else []) + [f"figure-{n}.jpg" for n in sorted(FIGURE_ALT)]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    docs = {f: with_dimensions(d) for f, d in docs.items()}
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets, has_index), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img
            if not src.exists():
                sys.exit(f"no {src.relative_to(ROOT)}")
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{nnotes} notes, {len(page_targets)} page markers, {nlinks} index links")


if __name__ == "__main__":
    main()
