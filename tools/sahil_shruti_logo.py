"""Vector recreation of the Sahil & Shruti wedding monogram (from the
#साथी envelope card): gold श + S monogram with a swash tail, an arc with
hanging latkans, "#साthi" hashtag and the "Sahil and Shruti" name line.

All lettering is outlined, so the SVGs need no fonts to display.
Fonts (SIL OFL, in tools/fonts/): Rozha One, Playfair Display.

Run:  python3 tools/sahil_shruti_logo.py
Needs: pip install fonttools
"""
import math
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
OUT = ROOT / "assets" / "logos" / "sahil-shruti"

MINT = "#bfdcc0"
SKY = "#b5d9df"
BLUSH = "#ecb8bb"
IVORY = "#fbf6ea"
NIGHT = "#1d1a17"


def _num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Font:
    def __init__(self, file, wght=None):
        f = TTFont(FONTS / file)
        if wght is not None and "fvar" in f:
            from fontTools.varLib.instancer import instantiateVariableFont
            f = instantiateVariableFont(f, {"wght": wght})
        self.upm = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.gs = f.getGlyphSet()
        self.hmtx = f["hmtx"]

    def adv(self, ch, size):
        return self.hmtx[self.cmap[ord(ch)]][0] * size / self.upm

    def width(self, text, size, tracking=0.0):
        return sum(self.adv(c, size) for c in text) + tracking * size * (len(text) - 1)

    def _t(self, x, y, size, rot):
        s = size / self.upm
        c, si = math.cos(rot), math.sin(rot)
        return (s * c, s * si, s * si, -s * c, x, y)

    def glyph(self, ch, x, y, size, rot=0.0):
        pen = SVGPathPen(self.gs, ntos=_num)
        self.gs[self.cmap[ord(ch)]].draw(TransformPen(pen, self._t(x, y, size, rot)))
        return pen.getCommands()

    def bounds(self, ch, x, y, size):
        pen = BoundsPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(TransformPen(pen, self._t(x, y, size, 0)))
        x0, y0, x1, y1 = pen.bounds
        return x0, min(y0, y1), x1, max(y0, y1)

    def text(self, s, x, y, size, tracking=0.0, anchor="start", rot=0.0):
        w = self.width(s, size, tracking)
        if anchor == "middle":
            x -= w / 2 * math.cos(rot)
            y -= w / 2 * math.sin(rot)
        out = []
        for ch in s:
            if ch != " ":
                out.append(self.glyph(ch, x, y, size, rot))
            step = self.adv(ch, size) + tracking * size
            x += step * math.cos(rot)
            y += step * math.sin(rot)
        return " ".join(out)


ROZHA = Font("RozhaOne-Regular.ttf")
PLAY = Font("PlayfairDisplay[wght].ttf", wght=700)
PLAY_S = Font("PlayfairDisplay[wght].ttf", wght=500)
PLAY_I = Font("PlayfairDisplay-Italic[wght].ttf", wght=500)


def latkan(x, y, drop, k=1.0):
    """A hanging tassel: thread, two beads, a bell, and a fringe."""
    bell_y = y + drop
    parts = [
        f'<path d="M{_num(x)} {_num(y)}V{_num(bell_y - 14 * k)}" fill="none" stroke-width="{_num(1.4 * k)}"/>',
        f'<circle cx="{_num(x)}" cy="{_num(y + drop * 0.35)}" r="{_num(3 * k)}"/>',
        f'<circle cx="{_num(x)}" cy="{_num(y + drop * 0.62)}" r="{_num(3.6 * k)}"/>',
        # bell / dome
        f'<path d="M{_num(x - 10 * k)} {_num(bell_y + 4 * k)}'
        f'Q{_num(x - 10 * k)} {_num(bell_y - 14 * k)} {_num(x)} {_num(bell_y - 14 * k)}'
        f'Q{_num(x + 10 * k)} {_num(bell_y - 14 * k)} {_num(x + 10 * k)} {_num(bell_y + 4 * k)}Z"/>',
    ]
    fringe = " ".join(
        f"M{_num(x + dx * k)} {_num(bell_y + 4 * k)}l{_num(dx * 0.25 * k)} {_num(14 * k)}"
        for dx in (-8, -4, 0, 4, 8)
    )
    parts.append(f'<path d="{fringe}" fill="none" stroke-width="{_num(1.6 * k)}" stroke-linecap="round"/>')
    parts.append(f'<circle cx="{_num(x)}" cy="{_num(bell_y + 21 * k)}" r="{_num(2.4 * k)}"/>')
    return "".join(parts)


def logo_body(fill, with_names=True):
    """Everything in a 600 x 560 box, centred on x=300."""
    cx = 300
    # --- monogram -------------------------------------------------------
    sha_size, s_size = 250, 230
    sha_x, sha_y = 150, 250
    bx0, by0, bx1, by1 = ROZHA.bounds("श", sha_x, sha_y, sha_size)
    sha = ROZHA.glyph("श", sha_x, sha_y, sha_size)
    # S overlaps the श's stem and sits lower, like the card
    s_w = PLAY_S.adv("S", s_size)
    s_x = bx1 - s_w * 0.12
    s_y = sha_y + 58
    sx0, sy0, sx1, sy1 = PLAY_S.bounds("S", s_x, s_y, s_size)
    s_glyph = PLAY_S.glyph("S", s_x, s_y, s_size)

    # swash: leaves the श's lower-left, dives under the S and flicks right
    tx, ty = bx0 + 34, by1 - 6
    swash = (
        f"M{_num(tx)} {_num(ty)}"
        f"C{_num(tx - 30)} {_num(ty + 40)} {_num(tx - 20)} {_num(sy1 + 46)} {_num(tx + 60)} {_num(sy1 + 50)}"
        f"C{_num(sx0 + 90)} {_num(sy1 + 54)} {_num(sx1 + 10)} {_num(sy1 + 40)} {_num(sx1 + 30)} {_num(sy1 + 30)}"
    )
    ax, ay = sx1 + 30, sy1 + 30
    arrow = f"M{_num(ax - 14)} {_num(ay - 9)}L{_num(ax + 4)} {_num(ay - 2)}L{_num(ax - 10)} {_num(ay + 12)}"

    # --- arc with latkans ----------------------------------------------
    acx, acy, r = cx + 8, 238, 196
    a0, a1 = math.radians(-150), math.radians(-12)
    p0 = (acx + r * math.cos(a0), acy + r * math.sin(a0))
    p1 = (acx + r * math.cos(a1), acy + r * math.sin(a1))
    arc = f"M{_num(p0[0])} {_num(p0[1])}A{r} {r} 0 0 1 {_num(p1[0])} {_num(p1[1])}"
    tassels = ""
    for deg, drop in ((-48, 70), (-36, 92), (-26, 64)):
        a = math.radians(deg)
        tassels += latkan(acx + r * math.cos(a), acy + r * math.sin(a), drop, 0.95)

    # --- hashtag: "#सा" + "thi" riding the arc's left end ---------------
    rot = math.radians(-24)
    hx, hy = 62, 128
    hash_sa = ROZHA.text("#सा", hx, hy, 40, rot=rot)
    w = ROZHA.width("#सा", 40)
    hash_thi = PLAY_I.text("thi", hx + w * math.cos(rot), hy + w * math.sin(rot), 38, rot=rot)

    stroke = f'stroke="{fill}"'
    body = (
        f'<g fill="{fill}">'
        f'<path d="{sha} {s_glyph} {hash_sa} {hash_thi}"/>'
        f'<path d="{arc}" fill="none" {stroke} stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="{swash}" fill="none" {stroke} stroke-width="5.5" stroke-linecap="round"/>'
        f'<path d="{arrow}" fill="none" {stroke} stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<g {stroke}>{tassels}</g>'
    )
    if with_names:
        body += f'<path d="{PLAY.text("Sahil and Shruti", cx, 478, 54, anchor="middle")}"/>'
    return body + "</g>"


def gold_defs():
    return (
        '<defs><linearGradient id="foil" gradientUnits="userSpaceOnUse" x1="80" y1="40" x2="520" y2="520">'
        '<stop offset="0" stop-color="#9a6a1c"/><stop offset=".35" stop-color="#e7c26a"/>'
        '<stop offset=".55" stop-color="#b8862f"/><stop offset=".8" stop-color="#f0d488"/>'
        '<stop offset="1" stop-color="#93641a"/></linearGradient></defs>'
    )


def svg(body, bg=None, w=600, h=530, defs=""):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="Sahil and Shruti"><title>Sahil and Shruti</title>'
        f"{defs}{rect}{body}</svg>\n"
    )


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    foil = "url(#foil)"
    files = {
        # gold foil, transparent: drop onto any card or video
        "logo-gold.svg": svg(logo_body(foil), defs=gold_defs()),
        # flat gold, transparent: for printers / embroidery / single-colour foil
        "logo-flat-gold.svg": svg(logo_body("#b8862f")),
        "logo-white.svg": svg(logo_body("#ffffff")),
        "logo-black.svg": svg(logo_body("#1d1a17")),
        # on the card colours
        "logo-mint.svg": svg(logo_body(foil), bg=MINT, defs=gold_defs()),
        "logo-sky.svg": svg(logo_body(foil), bg=SKY, defs=gold_defs()),
        "logo-blush.svg": svg(logo_body(foil), bg=BLUSH, defs=gold_defs()),
        "logo-ivory.svg": svg(logo_body(foil), bg=IVORY, defs=gold_defs()),
        "logo-dark.svg": svg(logo_body(foil), bg=NIGHT, defs=gold_defs()),
        # monogram only (no name line), square
        "monogram-gold.svg": svg(logo_body(foil, with_names=False), h=440, defs=gold_defs()),
    }
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", (OUT / name).relative_to(ROOT))


if __name__ == "__main__":
    build()
