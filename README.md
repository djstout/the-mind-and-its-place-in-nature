<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: The Mind and Its Place in Nature, by C. D. Broad, 1925" width="260">
</p>

<h1 align="center">The Mind and Its Place in Nature</h1>

<p align="center">
  <em>The Tarner Lectures delivered in Trinity College, Cambridge, 1923, by C. D. Broad ·
  Kegan Paul, London, and Harcourt, Brace, New York, 1925</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/minditsplaceinna00broa/minditsplaceinna00broa.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/the-mind-and-its-place-in-nature/releases">All releases</a>
</p>

---

*The Mind and Its Place in Nature* is C. D. Broad's survey of every theory of mind and matter he could find. By his
count there are seventeen, and he names, sorts and weighs all of them. On the way he gives the classic statement of
emergence as against mechanism, in his chapter on mechanism and its alternatives. He also gives careful accounts of
sense-perception, memory and introspection, of "the Unconscious", and of the nature of traces. A long section weighs
the arguments for survival of bodily death, ethical and empirical, including the evidence of psychical research and
the mediumship of Mrs Leonard and Mrs Piper. He ends by ranking the seventeen theories and saying which he thinks
most likely. This Anamnesis Edition rebuilds
the first edition from a scan, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.pdf) | For a computer, or for printing: 628 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/the-mind-and-its-place-in-nature/releases/latest/download/The.Mind.and.Its.Place.in.Nature.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/minditsplaceinna00broa/minditsplaceinna00broa.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/minditsplaceinna00broa), from the University
of Florida.

## Why this edition

The book is in the public domain in the United States, but it is not on Project Gutenberg, Standard Ebooks,
Wikisource or Faded Page. There are only scans and their raw OCR.

That OCR is hard to read. Broad names his events, stimuli and qualities with letters and subscripts (*e*₁ . . . *e*ₙ,
*π*₂, *a*′*b*). He sets out his argument in numbered and lettered points, and his diagrams of events and traces are
part of the argument. The OCR garbles or loses all of these, and it keeps no italics, which Broad uses for emphasis
on almost every page.

## What the edition adds

- **The letters and subscripts**, set as type and checked on the scan, with the variables in italic as printed.
- **The figures.** All ten diagrams, formulae and tables are taken from the scan and cleaned. So is the small formula
  that the book sets within a line. Each has a description for screen readers.
- **The index, linked.** All 885 of its page numbers are links to their pages.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye. Broad's bold run-in headings are bold.
- **The 1925 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index matches them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by free readings: the Internet Archive's OCR of this copy and
of two other scanned copies printed from the same plates (the second impression of 1929 and a later printing), and
Apple Vision's reading of all three. Where they differ, the reading most of them share was taken, and every place where
that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan. They
  cover misreadings that all the readings shared (subscripts, primes, a few tightly set lines) and the book's two
  obvious misprints. Those are listed in [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words
  as printed.
- Paragraphs, headings, numbered points and the epigraphs were laid out from the position of every printed line.
- The index was read from the scan entry by entry, and every page number checked against the text.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/the-mind-and-its-place-in-nature/issues) with the page number, what the
edition says, and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see `scripts/read_scan.py`,
`scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are already in `proofreading/`, so
the steps from `layout.py` on need none of them.

```sh
python3 scripts/reconcile.py     # the readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # the one footnote
python3 scripts/find_italics.py  # the italics, from the slant of each word, and the bold headings
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/The Mind and Its Place in Nature.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover, and the figures cut from the scan (scripts/figures.py)
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, points, epigraphs and the figures, from the position of each line
  notes.py             the footnote
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics
  index_draft.py       the index in column order (index_check.py checks it against the text)
  figures.py           cuts the figures from the scan
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the index, the italics, the book's own mistakes, and the note on
                 the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States only.** The book was published in 1925, and works
published in the United States in 1925 entered the public domain there in 2021. Elsewhere it is not yet: Broad died in
1971, so in the UK, the EU and other countries that count seventy years from the author's death, it stays in copyright
until the end of 2041. If you are outside the US, check your own country's rules before downloading or sharing it.

The scan comes from the [Internet Archive](https://archive.org/details/minditsplaceinna00broa).
