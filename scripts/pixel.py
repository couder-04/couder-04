"""A small pixel canvas that writes compact SVG, plus a 5x7 bitmap font."""

CELL = 4  # SVG units per art pixel

# Classic 5x7 font, ASCII 32-126. Five column bytes per glyph, lowest bit at the top.
_FONT = bytes.fromhex(
    "0000000000" "00005F0000" "0007000700" "147F147F14" "242A7F2A12" "2313086462"
    "3649562050" "0008070300" "001C224100" "0041221C00" "2A1C7F1C2A" "08083E0808"
    "0080703000" "0808080808" "0000606000" "2010080402" "3E5149453E" "00427F4000"
    "7249494946" "2141494D33" "1814127F10" "2745454539" "3C4A494931" "4121110907"
    "3649494936" "464949291E" "0000140000" "0040340000" "0008142241" "1414141414"
    "0041221408" "0201590906" "3E415D594E" "7C1211127C" "7F49494936" "3E41414122"
    "7F4141413E" "7F49494941" "7F09090901" "3E41415173" "7F0808087F" "00417F4100"
    "2040413F01" "7F08142241" "7F40404040" "7F021C027F" "7F0408107F" "3E4141413E"
    "7F09090906" "3E4151215E" "7F09192946" "2649494932" "03017F0103" "3F4040403F"
    "1F2040201F" "3F4038403F" "6314081463" "0304780403" "6159494D43" "007F414141"
    "0204081020" "004141417F" "0402010204" "4040404040" "0003070800" "2054547840"
    "7F28444438" "3844444428" "384444287F" "3854545418" "00087E0902" "18A4A49C78"
    "7F08040478" "00447D4000" "2040403D00" "7F10284400" "00417F4000" "7C04780478"
    "7C08040478" "3844444438" "FC18242418" "18242418FC" "7C08040408" "4854545424"
    "04043F4424" "3C4040207C" "1C2040201C" "3C4030403C" "4428102844" "4C9090907C"
    "4464544C44" "0008364100" "0000770000" "0041360800" "0201020402"
)
_EXTRA = {
    "\u2713": bytes([0x10, 0x20, 0x40, 0x10, 0x0C]),  # check mark
    "\u2605": bytes([0x04, 0x6C, 0x3E, 0x1F, 0x3E, 0x6C, 0x04]),  # star
    "\u00b7": bytes([0x00, 0x00, 0x08, 0x00, 0x00]),
}
_BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def glyph(ch):
    o = ord(ch) - 32
    return _EXTRA.get(ch) or (_FONT[o * 5:o * 5 + 5] if 0 <= o < 95 else _FONT[155:160])


def text_width(text, scale=1):
    return (sum(len(glyph(ch)) + 1 for ch in text) - 1) * scale


class Canvas:
    """Grid of colours. Each sprite can be its own canvas so it can move alone."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = {}

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[(x, y)] = c

    def rect(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.set(i, j, c)

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.6:
                    self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1):
            self.rect(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), t, t, c)

    def text(self, x, y, s, c, scale=1):
        for ch in s:
            cols = glyph(ch)
            for i, bits in enumerate(cols):
                for j in range(8):
                    if bits >> j & 1:
                        self.rect(x + i * scale, y + j * scale, scale, scale, c)
            x += (len(cols) + 1) * scale
        return x

    def sprite(self, x, y, rows, palette):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in palette:
                    self.set(x + i, y + j, palette[ch])

    def svg(self):
        """Merge pixels into rectangles, then emit one path per colour."""
        left = dict(self.px)
        paths = {}
        for y in range(self.h):
            for x in range(self.w):
                c = left.get((x, y))
                if c is None:
                    continue
                w = 1
                while left.get((x + w, y)) == c:
                    w += 1
                h = 1
                while all(left.get((x + i, y + h)) == c for i in range(w)):
                    h += 1
                for j in range(h):
                    for i in range(w):
                        del left[(x + i, y + j)]
                paths.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}" d="{"".join(p)}"/>' for c, p in paths.items())


def dithered(x, y, t, ramp, spread=0.35):
    """Pick a ramp colour for t in 0..1, dithering only near the handover."""
    v = t * (len(ramp) - 1) + (_BAYER[y % 4][x % 4] / 16 - 0.47) * spread
    return ramp[max(0, min(len(ramp) - 1, round(v)))]


def wrap(w, h, body, title, css=""):
    safe = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * CELL} {h * CELL}" role="img" aria-labelledby="t">'
        f'<title id="t">{safe}</title><style>{css}'
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="4"/></clipPath></defs>'
        f'<g transform="scale({CELL})" clip-path="url(#r)" shape-rendering="crispEdges">{body}</g></svg>\n'
    )
