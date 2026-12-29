"""The post's cover (1680x1080) and share picture (1200x630): new words beside the first cover's illustration.

Needs matplotlib and Pillow, and the shared chart theme in ~/.claude/d4tp-process.

    python scripts/pictures.py <the first cover's illustration> <output folder>
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

SLUG = "cheaper-for-generation-then-the-surge"
W, H, ART = 1680, 1080, 780
KICKER, HEADLINE, SUBLINE = "INTERACTIVE MAPS", ["Home electricity", "prices by state"], ["After inflation,", "1990 to 2026"]
d4.use()


def px(n):
    return n * 72 / d4.DPI


def cover(picture, h):
    fig = plt.figure(figsize=(W / d4.DPI, h / d4.DPI), dpi=d4.DPI)
    y = (h - (40 + 62 + 76 * len(HEADLINE) + 26 + 48 * len(SUBLINE))) // 2 - 20
    fig.add_artist(plt.Rectangle((140 / W, 1 - (y + 8) / h), 64 / W, 8 / h, color=d4.ACCENT, transform=fig.transFigure))

    def t(y, s, size, font, c, w):
        fig.text(140 / W, 1 - y / h, s, fontsize=px(size), family=font, color=c, fontweight=w, va="top")
    t(y + 40, KICKER, 30, "Inter", d4.ACCENT, "semibold")
    y += 102
    for s in HEADLINE:
        t(y, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
        y += 76
    y += 26
    for s in SUBLINE:
        t(y, s, 36, "Inter", d4.TEXT_MUTED, "normal")
        y += 48
    t(h - 138, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")
    im = Image.open(picture).convert("RGB")
    top = im.height - h if h < im.height else 0           # the share picture keeps the towers and loses some sky
    im = im.crop((650, top, 650 + ART, top + h))
    ax = fig.add_axes([(W - ART) / W, 0, ART / W, 1])
    ax.axis("off")
    ax.imshow(im, aspect="auto")
    return fig


if __name__ == "__main__":
    out = Path(sys.argv[2])
    for h, name in ((H, "hero-1680x1080"), (882, "share-1200x630")):
        p = out / f"{SLUG}-{name}.png"
        d4.save(cover(sys.argv[1], h), p)
        if h != H:
            Image.open(p).convert("RGB").resize((1200, 630), Image.LANCZOS).save(p)
        print("wrote", p)
