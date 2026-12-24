#!/usr/bin/env python3
"""Cut the figures from the scan: artwork/figure-ID.jpg, as baseline RGB JPEG (Kindle readers want baseline). The
book's figures are its two structural formulas (Chapter II), its diagrams of causal chains (Chapter III), its table of
conscious and unconscious mental events (Chapter VIII), its four diagrams of memory (Chapter X) and its sphere of
personalities (Chapter XIII), unnumbered and without captions; the edition numbers them for its own use only. A
drawing has its paper whitened and its lines darkened; a reader's pencil marks beside one are whitened too.

    python3 scripts/figures.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crops  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LONGEST = 1800          # pixels on the longer side, at most

# figure -> (kind, [(PDF page, box in the scan's pixels), ...], quarter turns clockwise, boxes to whiten), each box
# checked on the page; a box is trimmed to its ink
FIGURES = {
    "1": ("line", [(70, (880, 455, 1420, 650))], 0, []),
    "2": ("line", [(70, (870, 740, 1440, 935))], 0, []),
    "3": ("line", [(132, (600, 1580, 1630, 1710))], 0, []),
    "4": ("line", [(132, (400, 1890, 1650, 2375))], 0, []),
    "5": ("line", [(405, (70, 750, 1765, 1085))], 0, [(405, (1515, 900, 1765, 945)), (405, (745, 1035, 1220, 1085))]),
    "6": ("line", [(470, (470, 2285, 1720, 2735))], 0, []),
    "7": ("line", [(471, (480, 900, 1320, 1300))], 0, []),
    "8": ("line", [(471, (420, 2170, 1340, 2630))], 0, []),
    "9": ("line", [(472, (470, 760, 1910, 1295))], 0, []),
    "10": ("line", [(632, (405, 805, 1005, 1440))], 0, []),
    "11": ("line", [(90, (845, 2720, 1065, 2900))], 0, []),      # the carboxyl group, set within the line
}


def trim(im, kind):
    """The box cut to its ink, with a margin."""
    ink = im.point(lambda v: 255 if v < (95 if kind == "pencilled" else 150 if kind == "line" else 200) else 0)
    bb = ink.getbbox()
    if not bb:
        return im
    m = 12
    return im.crop((max(0, bb[0] - m), max(0, bb[1] - m), min(im.width, bb[2] + m), min(im.height, bb[3] + m)))


def cut(kind, pdf, box, erase):
    page = crops.page_image(pdf).convert("L")
    for q, (x0, y0, x1, y1) in erase:
        if q == pdf:
            page.paste(255, (x0, y0, x1, y1))
    return trim(page.crop(box), kind)


def main():
    out_dir = ROOT / "artwork"
    out_dir.mkdir(exist_ok=True)
    for fid, (kind, boxes, turns, erase) in FIGURES.items():
        parts = [cut(kind, pdf, box, erase) for pdf, box in boxes]
        if len(parts) == 1:
            im = parts[0]
        else:       # side by side, their feet on one line, as printed
            gap = 80
            w = sum(p.width for p in parts) + gap * (len(parts) - 1)
            h = max(p.height for p in parts)
            im = Image.new("L", (w, h), 255)
            x = 0
            for p in parts:
                im.paste(p, (x, h - p.height))
                x += p.width + gap
        if turns:
            im = im.rotate(-90 * turns, expand=True)
        if kind == "line":
            im = ImageOps.autocontrast(im, cutoff=(2, 8))
            im = im.point(lambda v: 255 if v > 160 else int(v * 0.7))     # the paper and its stains white
        elif kind == "pencilled":   # the print is near black, a reader's pencil underlining grey: only the print kept
            im = im.point(lambda v: 255 if v > 95 else int(v * 0.6))
        else:       # the halftone's screen softened, so that it neither beats when shrunk nor swells the file
            im = ImageOps.autocontrast(im.filter(ImageFilter.GaussianBlur(1.2)), cutoff=(0.5, 0.5))
        if max(im.size) > LONGEST:
            f = LONGEST / max(im.size)
            im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
        out = out_dir / f"figure-{fid}.jpg"
        im.convert("RGB").save(out, "JPEG", quality=88, progressive=False, optimize=True, subsampling=0)
        print(out.relative_to(ROOT), im.size, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
