"""Text-to-path helper: lays out Space Mono text as reusable glyph definitions (<use>),
so the SVGs render identically everywhere without loading any font (GitHub serves README
SVGs as images, which cannot fetch web fonts)."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parent / "fonts"


def _num(v: float) -> str:
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Font:
    def __init__(self, key: str, filename: str):
        self.key = key
        self.tt = TTFont(FONT_DIR / filename)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        self.hmtx = self.tt["hmtx"]

    def gname(self, ch: str) -> str:
        name = self.cmap.get(ord(ch))
        if name is None:
            raise KeyError(f"Space Mono has no glyph for {ch!r}")
        return name

    def advance(self, ch: str) -> int:
        return self.hmtx[self.gname(ch)][0]

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        s = size / self.upm
        return sum(self.advance(c) * s for c in text) + tracking * max(len(text) - 1, 0)

    def glyph_def(self, ch: str) -> str:
        pen = SVGPathPen(self.gs, ntos=_num)
        self.gs[self.gname(ch)].draw(pen)
        return pen.getCommands()


class Typesetter:
    """Collects the glyphs used by an SVG and emits them once in <defs>."""

    def __init__(self):
        self.fonts = {
            "r": Font("r", "space-mono-latin-400-normal.woff"),
            "b": Font("b", "space-mono-latin-700-normal.woff"),
        }
        self.used: dict[str, tuple[str, str]] = {}

    def width(self, text, size, weight="r", tracking=0.0):
        return self.fonts[weight].width(text, size, tracking)

    def run(self, text, size, x, y, *, weight="r", anchor="start", tracking=0.0,
            fill="#e6edf3", attrs="") -> tuple[str, float, float]:
        """Return (svg, start_x, width) for one line of text with its baseline at y."""
        font = self.fonts[weight]
        s = size / font.upm
        w = font.width(text, size, tracking)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        track_units = tracking / s
        uses, cx = [], 0.0
        for ch in text:
            if ch != " ":
                gid = f"{weight}{ord(ch):x}"
                if gid not in self.used:
                    self.used[gid] = (weight, ch)
                uses.append(f'<use xlink:href="#{gid}" x="{_num(cx)}"/>')
            cx += font.advance(ch) + track_units
        svg = (f'<g transform="translate({_num(x)} {_num(y)}) scale({s:.5f} {-s:.5f})" '
               f'fill="{fill}" {attrs}>{"".join(uses)}</g>')
        return svg, x, w

    def defs(self) -> str:
        out = []
        for gid, (weight, ch) in sorted(self.used.items()):
            out.append(f'<path id="{gid}" d="{self.fonts[weight].glyph_def(ch)}"/>')
        return "\n".join(out)
