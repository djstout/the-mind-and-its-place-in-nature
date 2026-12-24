#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *The Mind and Its Place in Nature* (C. D. Broad; the Tarner Lectures
delivered in Trinity College, Cambridge, 1923; Kegan Paul, London, and Harcourt, Brace, New York, 1925).

    python3 scripts/build_epub.py      # writes build/The Mind and Its Place in Nature.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md     the text, page by page (scripts/layout.py, notes.py, find_italics.py)
  proofreading/index.md          the index, line by line
  proofreading/about.html        the note on the text
  artwork/figure-N.jpg           the eleven figures, cut from the scan (scripts/figures.py)

Markup of text-final.md, beyond paragraphs ("+ " carries a paragraph on from the page before) and *italic*:
  # Preface / # Section A: title    the Preface; a Section's half-title (its title is the Contents')
  ## Chapter I: title               a chapter
  ### Introductory Remarks          a Section's introduction
  {epigraph} text, {epigraph-line}  an epigraph (in prose; in verse, a line to a block), {source} its attribution
  {signature} text                  the Preface's signature and date
  {figure N}, {inline N}            a figure set as a display, or within the line
  **text**                          a run-in heading, set in bold
  [^1], [^1]: text                  the one footnote, its mark and its text
  x_{E1}                            a subscript the readings could not give as a character (e″ with E1 below)

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF; reconcile.printed_page gives each its printed
number. The front matter: scans 5-9 are pp. i-v (vi, the dedication's blank, is not in the scan), 11-14 pp. vii-x.

What the edition adds: the index's page numbers link to their pages; the footnote links to its text and back.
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
import figures  # noqa: E402
import layout  # noqa: E402
import reconcile  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "The Mind and Its Place in Nature"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/the-mind-and-its-place-in-nature/1925"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/the-mind-and-its-place-in-nature"
SCAN = "https://archive.org/details/minditsplaceinna00broa"

FRONT = {5: "i", 6: "ii", 7: "iii", 8: "iv", 9: "v", 11: "vii", 12: "viii", 13: "ix", 14: "x"}
ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
FIRST, LAST = 15, 708                   # Chapter I's half-title (p. 1); the index's last page (p. 674)
INDEX_FIRST = 701
FIGURES = ROOT / "artwork"


def page_label(pdf):
    if pdf in FRONT:
        return FRONT[pdf]
    if FIRST <= pdf <= LAST and pdf in reconcile.PRINTED:
        return str(reconcile.printed_page(pdf))
    return None


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# The figures
# ---------------------------------------------------------------------------------------------------------------

COLUMN = 1870          # the text's width on the scan, in pixels: a figure is set at its printed share of it
FIGURE_ALT = {
    "1": "The structural formula of acetone: CH3, C, CH3 in a row joined by bonds, with an O joined to the middle C "
         "by a double bond below it",
    "2": "The structural formula of propionic aldehyde: CH3 · CH2 · C, the C joined to an O above by a double bond "
         "and to an H below",
    "3": "A row of points A0, A, A1, A2 and B, each joined to the next by an arrow",
    "4": "Two rows of points. In the first, A0 leads by an arrow to a point α, from which one arrow rises to A and "
         "another goes on to A1, A2 and B. In the second, marked “and”, A0 leads to α, from which one arrow slants "
         "up to A and another goes on to A1, A2 and B",
    "5": "A classification in braces. Mental Events are Owned or Unowned. Owned events are Introspectible or "
         "Non-introspectible; Introspectible events are introspectible by the controlling mind (Absolutely "
         "Conscious) or by a non-controlling mind (Relatively Unconscious), and these two together are Experiences. "
         "The Non-introspectible and the Unowned together are Absolutely Unconscious",
    "6": "A diagram of an experience and its trace: an arrow comes down from e to the start of a time-line t, marked "
         "with crosses; at its far end an arrow rises to a point, from which a dotted arrow rises to i; a brace "
         "takes the point and i together as m",
    "7": "The same diagram with a stimulus: from e an arrow comes down to the time-line t; at its far end an arrow "
         "rises from s to a point, from which a dotted arrow runs back to e; a brace under them is marked m",
    "8": "A line from e runs with an arrow to a point, which an arrow from s below also reaches; from that point a "
         "dotted arrow rises to i, and a brace takes the point and i together as m",
    "9": "A line from e runs with an arrow to a point, which an arrow from s below also reaches; a dotted arrow arches "
         "back from that point to e, and a brace over the whole is marked m",
    "10": "Two closed curves, A upright and B across it, crossing at x and again near x′, where B dents A; a point p "
          "lies outside both, near x′",
    "11": "The carboxyl group: a C joined to an O above by a double bond and to OH below",
}


def figure_width(img):
    """An image's width as a share of the text's, as printed."""
    kind, boxes, turns, _ = figures.FIGURES[img]
    w = sum(b[2] - b[0] for _, b in boxes)
    return min(100, round(100 * w / COLUMN))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NBSP = "\u00a0"
NOTES = {}             # the footnote's number -> its text


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; not numerals (XIV) or chemical formulae (CH₃, NH₄)."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;.])[A-Z][A-Z’]*[A-Z](?![\w’.₀-₉])", sc, s)


def inline_figure(fid):
    with Image.open(FIGURES / f"figure-{fid}.jpg") as im:
        w, h = im.size
    return (f'<img class="inline-figure" src="images/figure-{fid}.jpg" width="{w}" height="{h}" '
            f'alt="{html.escape(FIGURE_ALT[fid])}"/>')


def typeset(s, note_ref=None):
    """Escape, then bold (**...**), italics (*...*), subscripts, capitals, the note's mark, page markers."""
    if s.count("**") % 2 or s.replace("**", "").count("*") % 2:
        sys.exit(f"unbalanced emphasis: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*([^*]+)\*\*", r'<b class="run-in-bold">\1</b>', s)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", s)
    s = small_caps(s)
    s = re.sub(r"\{inline (\d+)\}", lambda m: inline_figure(m.group(1)), s)
    if note_ref:
        s = re.sub(r"\[\^(\d+)\]", lambda m: note_ref(m.group(1)), s)
    if re.search(r"\[\^\d+\]|\{[a-z]", s):
        sys.exit(f"markup not understood: {s[:120]!r}")
    s = s.replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    return s


def plain(s):
    """A heading for the contents and the tab: no marks or asterisks."""
    return re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None):
        self.kind, self.first, self.title, self.file, self.kicker = kind, first, title, file, kicker
        self.marks = ""
        self.blocks = []          # [kind, ...]
        self.chapters = []        # a Section's chapters


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def sections_from_text(pages, words):
    """The Preface (pp. vii-viii), then the chapters and the Sections' introductions. Pages ix-x (the Contents) are
    made apart; a blank page's marker goes with the next page that has text."""
    secs = []
    sec = None
    part = None
    pending = []                  # page labels not yet placed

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

    def last_text_block():
        for b in reversed(sec.blocks):
            if b[0] == "p":
                return b
            if b[0] != "figure":
                return None
        return None

    kept = [11, 12] + sorted(p for p in reconcile.PRINTED if FIRST <= p < INDEX_FIRST)
    for pdf in kept:
        pending.append(page_label(pdf))
        for line in pages.get(pdf, []):
            if line == "# Preface":
                new(Section("front", pdf, "Preface", "preface.xhtml"))
                continue
            m = re.match(r"# Section ([A-E]): (.+)", line)
            if m:
                new(Section("section", pdf, m.group(2), f"section-{m.group(1).lower()}.xhtml", f"Section {m.group(1)}"))
                part = sec
                continue
            m = re.match(r"## Chapter ([IVX]+): (.+)", line)
            if m:
                new(Section("chapter", pdf, m.group(2), f"chapter{roman_value(m.group(1)):02d}.xhtml",
                            f"Chapter {m.group(1)}"))
                if part:
                    part.chapters.append(sec)
                continue
            m = re.match(r"### (.+)", line)
            if m:
                sec.blocks.append(["h2", mark() + m.group(1)])
                continue
            m = re.match(r"\{epigraph\} (.+)", line)
            if m:
                sec.blocks.append(["epigraph", [mark() + m.group(1)], None])
                continue
            m = re.match(r"\{epigraph-line\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "epigraph-verse":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["epigraph-verse", [mark() + m.group(1)], None])
                continue
            m = re.match(r"\{source\} (.+)", line)
            if m:
                if not sec.blocks or not sec.blocks[-1][0].startswith("epigraph"):
                    sys.exit(f"page {pdf}: a source with no epigraph before it")
                sec.blocks[-1][2] = mark() + m.group(1)
                continue
            m = re.match(r"\{figure (\d+)\}", line)
            if m:
                sec.blocks.append(["figure", mark(), m.group(1)])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                NOTES[m.group(1)] = m.group(2)
                continue
            if line.startswith("+ "):
                prev = last_text_block()
                if prev is None:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[>|]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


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


def header(h, kicker=None, marks=""):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


def figure_html(marks, fid):
    with Image.open(FIGURES / f"figure-{fid}.jpg") as im:
        w, h = im.size
    return (f'<div class="figure line-drawing">{typeset(marks)}<p class="figure-img"><img src="images/figure-{fid}.jpg" '
            f'width="{w}" height="{h}" style="width: {figure_width(fid)}%" '
            f'alt="{html.escape(FIGURE_ALT[fid])}"/></p></div>')


class Notes:
    """The chapter's footnotes, set at its end, each linked to its mark and back."""

    def __init__(self):
        self.used = []

    def ref(self, n):
        if n not in NOTES:
            sys.exit(f"reference {n} but no such note")
        self.used.append(n)
        return (f'<a class="fn-ref" id="fnref-{n}" href="#fn-{n}" epub:type="noteref" role="doc-noteref">'
                f'<sup>*</sup></a>')

    def html(self):
        if not self.used:
            return ""
        rows = [f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{n}"><p>'
                f'<a class="fn-back" href="#fnref-{n}" title="Back to the text">*</a> {typeset(NOTES[n])}</p></aside>'
                for n in self.used]
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                '<h2 class="footnotes-heading">Note</h2>' + "\n".join(rows) + "</section>")


def body_html(sec, notes):
    out = []
    after = "heading"
    for b in sec.blocks:
        kind = b[0]
        if kind == "h2":
            out.append(f'<h2 class="section-heading">{typeset(b[1])}</h2>')
        elif kind == "p":
            bare = re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", b[1])
            if after == "heading":
                cls = ' class="first"'
            elif after == "display" and re.match(r"[a-z]", bare):
                cls = ' class="cont"'
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(b[1], notes.ref)}</p>")
        elif kind in ("epigraph", "epigraph-verse"):
            cls = "epigraph-line" if kind == "epigraph-verse" else "epigraph-text"
            lines = "".join(f'<p class="{cls}">{typeset(l)}</p>' for l in b[1])
            src = f'<p class="epigraph-attr">{typeset(b[2])}</p>' if b[2] else ""
            out.append(f'<div class="epigraph{" verse" if kind == "epigraph-verse" else ""}">{lines}{src}</div>')
        elif kind == "figure":
            out.append(figure_html(b[1], b[2]))
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        if kind in ("h2", "epigraph", "epigraph-verse"):
            after = "heading"
        elif kind == "figure":
            after = "display"
        else:
            after = "text"
    return out


def doc_title(sec):
    return f"{sec.kicker}: {plain(sec.title)}" if sec.kicker else plain(sec.title)


def section_doc(sec):
    notes = Notes()
    if sec.kind == "section":
        head = (f'<div class="part-header solo"><p class="part-number">{typeset(sec.marks)}{sec.kicker}</p>'
                f'<h1 class="part-title">{typeset(sec.title)}</h1></div>')
    else:
        head = header(typeset(sec.title), sec.kicker, typeset(sec.marks))
    body = "\n".join(body_html(sec, notes))
    return page_doc(doc_title(sec), head + body + notes.html())


def index_doc(page_file):
    """The index as printed, each page number linked to its page."""
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    rows, letters, letter = [], [], None
    marks = ""
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += pb(page_label(int(m.group(1))))
            continue
        if not line.strip():
            continue
        sub = line.startswith("- ")
        if sub:
            line = line[2:]
        else:
            c = re.sub(r"^[‘“*]+", "", line)[0].upper()
            if c != letter:
                letter = c
                letters.append(c)
                rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        body = typeset(line)
        body = re.sub(r"(?<![\w.;&#–])(\d{1,3})(?![\w-])", link, body)
        rows.append(f'<p class="idx-entry{" idx-sub" if sub else ""}">{marks}{body}</p>')
        marks = ""
    out = [header("Index"),
           '<p class="readers-note first">The book’s index. Tap a page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i")}{pb("ii")}{pb("iii")}1925 · Anamnesis Edition</p>
  <h1 class="book-title">The Mind and its Place in Nature</h1>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">C. D. Broad, <span class="sc">M.A.</span>, Litt.D.</p>
  <p class="book-author-sub"><i>Fellow and Lecturer in the Moral Sciences, Trinity College, Cambridge</i><br/>
  Author of <i>Perception, Physics, and Reality</i>, and <i>Scientific Thought</i></p>
  <p class="colophon-small">{pb("iv")}<i>Tarner Lectures delivered in Trinity College, Cambridge, 1923</i></p>
  <p class="colophon-small">London · Kegan Paul, Trench, Trubner &amp; Co., Ltd.<br/>
  New York · Harcourt, Brace &amp; Company, Inc. · 1925</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def dedication_page():
    return page_doc("Dedication", f"""<div class="dedication-page">
  <p class="centre">{pb("v")}{pb("vi")}To</p>
  <p class="centre"><span class="sc">J. A. Chadwick</span></p>
</div>""")


# The Contents as printed (pp. ix-x): each chapter's first page
CONTENTS = [("I", 1), ("II", 43), ("III", 95), ("IV", 140), ("V", 221), ("VI", 275), ("VII", 317), ("VIII", 354),
            ("IX", 401), ("X", 430), ("XI", 487), ("XII", 514), ("XIII", 556), ("XIV", 607)]
INDEX_PAGE = 667


def contents_page(secs):
    """The Contents as printed, each chapter and Section linked."""
    chapters = [s for s in secs if s.kind == "chapter"]
    if [s.kicker for s in chapters] != [f"Chapter {n}" for n, _ in CONTENTS] or \
            [page_label(s.first) for s in chapters] != [str(p) for _, p in CONTENTS]:
        sys.exit(f"the chapters are not the Contents: {[(s.kicker, page_label(s.first)) for s in chapters]}")
    rows = ['<ul class="toc-list">',
            '<li><a href="preface.xhtml">Preface</a> <span class="toc-pg">vii</span></li>']
    for s in secs:
        if s.kind == "section":
            mark = pb("x") if s.kicker == "Section D" else ""
            rows.append(f'</ul><h2 class="toc-group">{mark}<a href="{s.file}">{s.kicker}</a></h2>'
                        f'<p class="toc-summary"><i>{typeset(s.title)}</i></p><ul class="toc-list">')
        elif s.kind == "chapter":
            rows.append(f'<li><a href="{s.file}">{s.kicker}. {typeset(s.title)}</a> '
                        f'<span class="toc-pg">{page_label(s.first)}</span></li>')
    rows.append(f'<li><a href="index.xhtml">Index</a> <span class="toc-pg">{INDEX_PAGE}</span></li>')
    rows.append('<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents", marks=pb("ix")) + "\n".join(rows))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="preface.xhtml">Preface</a></li>',
           '<li><a href="contents.xhtml">Contents</a></li>']
    done = set()
    for s in secs:
        if s.kind == "front" or s.file in done:
            continue
        if s.kind == "section":
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a><ol>'
                       f'<li><a href="{s.file}">Introductory Remarks</a></li>' + "".join(
                           f'<li><a href="{c.file}">{html.escape(doc_title(c))}</a></li>' for c in s.chapters)
                       + "</ol></li>")
            done.update(c.file for c in s.chapters)
        else:
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a></li>')
    toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    first = next(s for s in secs if s.kind == "chapter")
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
<li><a epub:type="bodymatter" href="{first.file}">Chapter I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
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
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">C. D. Broad</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1925</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>C. D. Broad's Tarner Lectures of 1923: a survey of every possible theory of mind and matter (seventeen of them, by his count), with the classic statement of emergence against mechanism, a searching account of perception, memory and introspection and of the unconscious, and a careful weighing of the evidence from psychical research for survival of bodily death. The first edition (Kegan Paul, London, and Harcourt, Brace, New York, 1925), rebuilt from a scan, keeping its page numbers, figures and index.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, the printed page numbers, a linked index and footnote, and a text description of each figure.</meta>
<meta property="pageBreakSource">The Mind and its Place in Nature, Kegan Paul, London, 1925</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)

    docs = {}
    with Image.open(COVER) as im:
        cw, ch = im.size
    docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                   f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["dedication.xhtml"] = dedication_page()
    for s in secs:                      # the Preface comes before the Contents, as printed
        if s.kind == "front":
            docs[s.file] = section_doc(s)
    docs["contents.xhtml"] = contents_page(secs)
    for s in secs:
        if s.kind != "front":
            docs[s.file] = section_doc(s)
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN, *map(str, range(1, 700))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    want = ROMAN + [str(n) for n in range(1, reconcile.printed_page(LAST) + 1)]
    lost = [l for l in want if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    nnotes = "".join(docs.values()).count('class="fn-ref"')

    files = list(docs)
    images = ["cover.jpg"] + [f"figure-{i}.jpg" for i in FIGURE_ALT]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{len(page_targets)} page markers, {nlinks} index links, {nnotes} footnote")


if __name__ == "__main__":
    main()
