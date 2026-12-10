"""Generate the Sahil & Shuti logo set as self-contained SVGs.

All lettering is converted to outlines from the site's own OFL fonts
(Instrument Serif / Instrument Sans), so the SVGs render identically
everywhere without needing the fonts installed.

Run:  python3 tools/sahil_shuti_logo.py
Needs: pip install fonttools brotli
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "assets" / "logos" / "sahil-shuti"

INK = "#1b1714"
GOLD = "#b8862f"
CREAM = "#f6f1e7"
NIGHT = "#14110f"
GOLD_LIGHT = "#d9b26a"


def _num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Font:
    def __init__(self, name, wght=None):
        f = TTFont(FONTS / f"{name}.woff2")
        if wght is not None and "fvar" in f:
            from fontTools.varLib.instancer import instantiateVariableFont
            f = instantiateVariableFont(f, {"wght": wght})
        self.f = f
        self.upm = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.gs = f.getGlyphSet()
        self.hmtx = f["hmtx"]

    def glyph(self, ch):
        return self.cmap[ord(ch)]

    def advance(self, ch):
        return self.hmtx[self.glyph(ch)][0]

    def width(self, text, size, tracking=0.0):
        s = size / self.upm
        return sum(self.advance(c) * s for c in text) + tracking * size * (len(text) - 1)

    def glyph_path(self, ch, x, y, size, rot=0.0):
        """Path for one glyph, baseline origin at (x, y), rotated rot radians."""
        s = size / self.upm
        c, si = math.cos(rot), math.sin(rot)
        # font units (y up) -> svg (y down), scaled, rotated, translated
        t = (s * c, s * si, s * si, -s * c, x, y)
        pen = SVGPathPen(self.gs, ntos=_num)
        self.gs[self.glyph(ch)].draw(TransformPen(pen, t))
        return pen.getCommands()

    def text_path(self, text, x, y, size, tracking=0.0, anchor="start"):
        w = self.width(text, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        out = []
        for ch in text:
            if ch != " ":
                out.append(self.glyph_path(ch, x, y, size))
            x += self.advance(ch) * size / self.upm + tracking * size
        return " ".join(out)

    def arc_path(self, text, cx, cy, r, size, tracking=0.0, center_deg=-90, bottom=False):
        """Text set along a circle. Top arc reads clockwise; bottom arc reads
        left-to-right with glyphs upright (counter-clockwise)."""
        total = self.width(text, size, tracking)
        span = total / r
        out = []
        if not bottom:
            a = math.radians(center_deg) - span / 2
            for ch in text:
                adv = self.advance(ch) * size / self.upm
                mid = a + (adv / 2) / r
                rot = mid + math.pi / 2
                gx = cx + r * math.cos(mid) - math.cos(rot) * adv / 2
                gy = cy + r * math.sin(mid) - math.sin(rot) * adv / 2
                if ch != " ":
                    out.append(self.glyph_path(ch, gx, gy, size, rot))
                a += (adv + tracking * size) / r
        else:
            a = math.radians(center_deg) + span / 2
            for ch in text:
                adv = self.advance(ch) * size / self.upm
                mid = a - (adv / 2) / r
                rot = mid - math.pi / 2
                gx = cx + r * math.cos(mid) - math.cos(rot) * adv / 2
                gy = cy + r * math.sin(mid) - math.sin(rot) * adv / 2
                if ch != " ":
                    out.append(self.glyph_path(ch, gx, gy, size, rot))
                a -= (adv + tracking * size) / r
        return " ".join(out)


SERIF = Font("instrument-serif")
ITALIC = Font("instrument-serif-italic")
SANS = Font("instrument-sans", wght=500)


def svg(w, h, body, bg=None, title="Sahil &amp; Shuti"):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{rect}{body}</svg>\n"
    )


def monogram_body(cx, cy, ink, accent, scale=1.0):
    """S & S monogram inside a double ring with names around it."""
    k = scale
    big = 260 * k
    amp = 120 * k
    s_w = ITALIC.width("S", big)
    # two italic S's leaning into each other, small & riding between them
    gap = 58 * k
    base = cy + 82 * k
    left = ITALIC.glyph_path("S", cx - gap - s_w / 2 - 4 * k, base, big)
    right = ITALIC.glyph_path("S", cx + gap - s_w / 2 + 4 * k, base, big)
    a_w = ITALIC.width("&", amp)
    amp_p = ITALIC.glyph_path("&", cx - a_w / 2 + 6 * k, cy + 26 * k, amp)
    r_out, r_in = 250 * k, 238 * k
    r_text = 205 * k
    top = SANS.arc_path("SAHIL", cx, cy, r_text, 26 * k, tracking=0.42, center_deg=-90)
    bot = SANS.arc_path("SHUTI", cx, cy, r_text + 18.5 * k, 26 * k, tracking=0.42,
                        center_deg=90, bottom=True)
    dots = "".join(
        f'<circle cx="{cx + d * r_text * 1.045:.2f}" cy="{cy:.2f}" r="{4 * k:.2f}" fill="{accent}"/>'
        for d in (-1, 1)
    )
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r_out}" fill="none" stroke="{ink}" stroke-width="{3 * k}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="none" stroke="{accent}" stroke-width="{1.4 * k}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{150 * k}" fill="none" stroke="{accent}" stroke-width="{1.2 * k}" opacity=".55"/>'
        # knock the S's out around the ampersand so it reads cleanly on any background
        f'<mask id="ko" maskUnits="userSpaceOnUse" x="{cx - r_out - 10}" y="{cy - r_out - 10}" '
        f'width="{2 * r_out + 20}" height="{2 * r_out + 20}">'
        f'<rect x="{cx - r_out - 10}" y="{cy - r_out - 10}" width="{2 * r_out + 20}" height="{2 * r_out + 20}" fill="#fff"/>'
        f'<path d="{amp_p}" fill="#000" stroke="#000" stroke-width="{11 * k}" stroke-linejoin="round"/></mask>'
        f'<path d="{left} {right}" fill="{ink}" mask="url(#ko)"/>'
        f'<path d="{amp_p}" fill="{accent}"/>'
        f'<path d="{top} {bot}" fill="{ink}"/>'
        f"{dots}"
    )


def wordmark_body(x, y, ink, accent, size=150, centered=True):
    """'Sahil & Shuti' — roman names, italic accent ampersand."""
    left, mid, right = "Sahil", "&", "Shuti"
    sp = size * 0.22
    lw = SERIF.width(left, size)
    mw = ITALIC.width(mid, size * 1.05)
    rw = SERIF.width(right, size)
    total = lw + sp + mw + sp + rw
    x0 = x - total / 2 if centered else x
    a = SERIF.text_path(left, x0, y, size)
    m = ITALIC.text_path(mid, x0 + lw + sp, y, size * 1.05)
    b = SERIF.text_path(right, x0 + lw + sp + mw + sp, y, size)
    return f'<path d="{a} {b}" fill="{ink}"/><path d="{m}" fill="{accent}"/>', total


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {}

    # 1. Monogram (transparent + on cream + on night)
    files["monogram.svg"] = svg(560, 560, monogram_body(280, 280, INK, GOLD))
    files["monogram-cream.svg"] = svg(560, 560, monogram_body(280, 280, INK, GOLD), bg=CREAM)
    files["monogram-dark.svg"] = svg(560, 560, monogram_body(280, 280, CREAM, GOLD_LIGHT), bg=NIGHT)

    # 2. Wordmark
    wm, wm_w = wordmark_body(0, 0, INK, GOLD)
    W = int(wm_w + 120)
    wm, _ = wordmark_body(W / 2, 170, INK, GOLD)
    files["wordmark.svg"] = svg(W, 230, wm)
    wm_d, _ = wordmark_body(W / 2, 170, CREAM, GOLD_LIGHT)
    files["wordmark-dark.svg"] = svg(W, 230, wm_d, bg=NIGHT)

    # 3. Stacked lockup: monogram over wordmark with a tagline rule
    LW = 1000
    mono = monogram_body(LW / 2, 330, INK, GOLD, scale=1.1)
    wm, _ = wordmark_body(LW / 2, 790, INK, GOLD, size=124)
    rule_y = 840
    tag = SANS.text_path("TOGETHER  ·  FOREVER", LW / 2, rule_y + 46, 22, tracking=0.38, anchor="middle")
    lock = (
        mono + wm
        + f'<line x1="{LW/2 - 170}" y1="{rule_y}" x2="{LW/2 + 170}" y2="{rule_y}" stroke="{GOLD}" stroke-width="1.5"/>'
        + f'<path d="{tag}" fill="{INK}"/>'
    )
    files["lockup.svg"] = svg(LW, 950, lock, bg=CREAM)

    # 4. Square icon / avatar (for social profile, favicon-ish uses)
    k = 0.82
    files["icon.svg"] = svg(512, 512, monogram_body(256, 256, CREAM, GOLD_LIGHT, scale=k)
                            .replace(f'stroke="{CREAM}" stroke-width="{3 * k}"', f'stroke="{GOLD_LIGHT}" stroke-width="{3 * k}"'),
                            bg=NIGHT)

    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", (OUT / name).relative_to(ROOT))


if __name__ == "__main__":
    build()
