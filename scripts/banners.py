"""Draws a pixel art README banner for each repository.

python3 scripts/banners.py OUT_DIR [repo ...]
"""

import math
import pathlib
import random
import sys

from pixel import Canvas, dithered, text_width, wrap

W, H, G = 300, 84, 70  # canvas size and ground line, in art pixels
INK, PAPER, RED, BLUE, GREEN, GOLD = "#1B2A41", "#F7F5EE", "#E8502B", "#2F6FC4", "#3C9A5F", "#F2BF3A"
SKY, MINT, STEEL, WOOD, DARKWOOD, SKIN = "#7FB5E0", "#6FE0A0", "#8A95A3", "#C98F5A", "#6B4A32", "#D9A77C"

# sky ramp, far range, near range (lit, shade), snow, hill, ground, night?
MOODS = {
    "morning": (["#79B8E0", "#A9D4EC", "#DCEBEE", "#FBE0BE"], "#B4CEE2", ("#7FA3C4", "#5F86AC"), "#FFFFFF", "#5E9288", "#3D7470", False),
    "noon": (["#5AA9DC", "#8CC6E8", "#C5E4F2"], "#A9CBE0", ("#7C9FBF", "#5C80A5"), "#FFFFFF", "#6FA573", "#4B8558", False),
    "dawn": (["#8FA8D8", "#D3B4D2", "#F7C9B4", "#FCE3BE"], "#C5AFCB", ("#8E86B2", "#6E6996"), "#FFF1EA", "#6D7F96", "#4B5F7A", False),
    "dusk": (["#2E3563", "#6A4C86", "#C8687F", "#F5A76C"], "#7D5686", ("#54406F", "#3E315B"), "#F3C3B5", "#33314F", "#242440", True),
    "night": (["#0C1526", "#14213A", "#223A5E", "#31507A"], "#2A3E62", ("#273A5E", "#1F3051"), "#A9BFDD", "#17303C", "#0F2029", True),
    "desert": (["#8CC4DE", "#C9E0DC", "#F6E3BE", "#F8D09A"], "#E0BE98", ("#CF9C6E", "#B27F55"), None, "#D9AE74", "#BF8F55", False),
    "snow": (["#8FB8DA", "#BDD7E9", "#E6F0F4"], "#CBDDEA", ("#9DB7D0", "#7F9CBA"), "#FFFFFF", "#DCE8F0", "#B9CFDF", False),
}


class Scene:
    """A still canvas plus sprites that each move with one CSS animation."""

    def __init__(self, mood, seed):
        self.c, self.moving, self.rng = Canvas(W, H), [], random.Random(seed)
        ramp, far, (lit, shade), snow, hill, ground, self.night = MOODS[mood]
        self.ground = ground
        c, rng = self.c, self.rng
        for y in range(H):
            for x in range(W):
                c.set(x, y, dithered(x, y, min(1, y / 58), ramp))
        if self.night:
            for _ in range(34):
                c.set(rng.randrange(W), rng.randrange(40), "#DCE6F5")
        self.range(far, far, None, 5, 44, 12, .55)
        self.range(lit, shade, snow, 4, 40, 10, .8)
        for x in range(W):
            c.rect(x, 61 + 3 * math.sin(x / 23 + seed) + 1.5 * math.sin(x / 9), 1, 30, hill)
        c.rect(0, G, W, H, ground)

    def range(self, lit, shade, snow, n, top, vary, slope):
        rng = self.rng
        peaks = [(W * (i + rng.random() * .8) / n, top + rng.uniform(-vary, vary)) for i in range(n)]
        for x in range(W):
            y0, px, py = min((py + abs(x - px) * slope, px, py) for px, py in peaks)
            for y in range(round(y0 + rng.random()), H):
                left = x < px + 2 * math.sin(y * .5) - (y - py) * .15
                white = snow and y - py < 7 + 3 * math.sin(x * 1.1)
                self.c.set(x, y, snow if white else (shade if left else lit))

    def sprite(self, kind="bob", delay=0.0):
        layer = Canvas(W, H)
        self.moving.append((layer, kind, delay))
        return layer

    def pine(self, x, base, h, dark="#23514F", light="#33695F"):
        for j in range(h):
            half = (j % 5) // 2 + j * .24
            self.c.rect(x - int(half), base - h + j, int(half) * 2 + 1, 1, dark)
            self.c.rect(x + 1, base - h + j, int(half), 1, light)
        self.c.rect(x, base, 1, 2, "#4A362A")

    def render(self, title, lines, label):
        c = self.c
        fg, edge = (PAPER, "#101A2E") if self.night else (INK, PAPER)
        # Outline under the text keeps it readable over any mountain
        rows = title if isinstance(title, list) else [title]
        scale = 3 if len(rows) == 1 and text_width(rows[0], 3) <= 164 else 2
        y = 34 - (len(rows) * 9 * scale + len(lines) * 11) // 2 + 1
        jobs = []
        for row in rows:
            jobs.append((y, row, scale)); y += 9 * scale
        y += 2
        for line in lines:
            jobs.append((y, line, 1)); y += 11
        for reach in (1,):
            for ty, s, k in jobs:
                for dx in range(-reach, reach + 1):
                    for dy in range(-reach, reach + 1):
                        c.text(12 + dx, ty + dy, s, edge, k)
        for ty, s, k in jobs:
            c.text(12, ty, s, fg, k)
        body = c.svg() + "".join(
            f'<g class="{k}" style="animation-delay:{d}s">{layer.svg()}</g>' for layer, k, d in self.moving)
        css = (
            "@keyframes b{50%{transform:translateY(-2px)}}.bob{animation:b 1.6s steps(2) infinite}"
            "@keyframes k{50%{opacity:.15}}.blink{animation:k 1.4s steps(1) infinite}"
            "@keyframes g{0%{transform:translateX(-26px)}100%{transform:translateX(26px)}}.drive{animation:g 5s steps(26) infinite alternate}"
            "@keyframes s{50%{transform:translateX(3px)}}.sway{animation:s 2.4s steps(3) infinite}"
            "@keyframes r{50%{transform:translateY(-1px)}}.run{animation:r .4s steps(1) infinite}")
        return wrap(W, H, body, label, css)


# ---------- shared props ----------

def box(c, x, y, w, h, fill, line=INK):
    c.rect(x + 1, y, w - 2, h, line)
    c.rect(x, y + 1, w, h - 2, line)
    c.rect(x + 1, y + 1, w - 2, h - 2, fill)


def ball(c, x, y, r, fill, line=INK):
    c.disc(x, y, r + 1, line)
    c.disc(x, y, r, fill)


def car(c, x, y, colour, plate=None):
    """Side view, 38 wide, wheels resting on y."""
    box(c, x + 8, y - 19, 20, 11, colour)
    c.rect(x + 10, y - 17, 7, 6, "#CFE6F2"); c.rect(x + 19, y - 17, 7, 6, "#CFE6F2")
    box(c, x, y - 11, 38, 9, colour)
    c.rect(x + 35, y - 9, 2, 3, "#FFE9A8"); c.rect(x + 1, y - 9, 2, 3, "#B63A1C")
    for wx in (x + 8, x + 29):
        ball(c, wx, y - 2, 3, STEEL)
    if plate:
        box(c, x + 12, y - 9, text_width(plate) + 4, 0, PAPER)


def bubble(c, x, y, text, fill=PAPER, ink=INK):
    w = text_width(text) + 8
    box(c, x, y, w, 14, fill)
    c.rect(x + 5, y + 13, 4, 3, INK); c.rect(x + 6, y + 13, 2, 2, fill)
    c.text(x + 4, y + 3, text, ink)


def tick(c, x, y, colour, t=2):
    c.line(x, y + 4, x + 3, y + 7, colour, t)
    c.line(x + 3, y + 7, x + 10, y, colour, t)


def light(c, x, y, on):
    box(c, x, y, 13, 33, "#24344E")
    for i, (hot, cold) in enumerate(((RED, "#5B2A2A"), (GOLD, "#5A4A22"), (MINT, "#234A3A"))):
        c.disc(x + 6, y + 6 + i * 10, 3, hot if i == on else cold)


def person(c, x, y, shirt, hair=INK):
    c.rect(x + 1, y - 13, 4, 2, hair); c.rect(x + 1, y - 11, 4, 3, SKIN)
    c.rect(x, y - 8, 6, 5, shirt); c.rect(x + 1, y - 3, 1, 3, INK); c.rect(x + 4, y - 3, 1, 3, INK)


def robot_dog(c, x, y, k=2):
    def r(col, a, b, w, h): c.rect(x + a * k, y + (b - 24) * k, w * k, h * k, col)
    for lx, col, hub, lift in ((7, STEEL, "#C9D0D8", 1), (24, STEEL, "#C9D0D8", 0), (2, INK, RED, 0), (19, INK, RED, 1)):
        r(col, lx + 2, 9, 2, 4); r(col, lx, 12, 2, 4); r(col, lx + 1, 14 - lift, 3, 4)
        r(col, lx + 1, 17 - lift, 5, 7); r(col, lx, 18 - lift, 7, 5); r(hub, lx + 2, 19 - lift, 3, 3); r(col, lx + 3, 20 - lift, 1, 1)
    r(INK, 2, 2, 25, 9); r("#F6F4EE", 3, 3, 23, 7); r(RED, 5, 5, 12, 2)
    r(INK, 23, -1, 9, 9); r("#2C3D59", 24, 0, 7, 7); r("#7FE3F5", 25, 2, 2, 2); r("#7FE3F5", 28, 2, 2, 2)


# ---------- one scene per repository ----------

def dhav(s):
    c = s.c
    for i in range(12):
        c.rect(180 + i * 10, G + 5, 5, 1, "#CFE0DC")
    c.rect(286, 22, 2, 48, DARKWOOD)
    for i in range(4):
        for j in range(3):
            c.rect(268 + i * 5 - 2, 22 + j * 5, 5, 5, INK if (i + j) % 2 else PAPER)
    robot_dog(s.sprite("run"), 196, G + 1)
    d = s.sprite("blink")
    for y, w in ((30, 14), (38, 20), (47, 12)):
        d.rect(192 - w, y, w, 1, PAPER)


def crosssight(s):
    c = s.c
    c.rect(0, G - 1, W, 15, "#3B4557")
    for i in range(20):
        c.rect(2 + i * 15, G + 6, 8, 1, GOLD)
    c.rect(284, 20, 2, 50, INK); box(c, 268, 16, 18, 9, PAPER); c.rect(264, 18, 4, 5, INK); c.rect(265, 19, 2, 3, SKY)
    beam = s.sprite("blink")
    for i in range(0, 26, 2):
        beam.line(263 - i * 1.6, 20 + i * 1.5, 263 - i * .7, 22 + i * 1.7, "#BFEFFF")
    v = s.sprite("bob")
    car(c, 186, G + 4, BLUE)
    box(v, 192, 32, 56, 14, "#FFE27A"); v.text(196, 36, "BR01 AB4", INK)
    for x, y, dx, dy in ((188, 28, 1, 1), (251, 28, -1, 1), (188, 49, 1, -1), (251, 49, -1, -1)):
        v.rect(min(x, x + dx * 4), y, 5, 1, RED); v.rect(x, min(y, y + dy * 4), 1, 5, RED)


def crossflow(s):
    c = s.c
    c.rect(0, G - 2, W, 16, "#3B4557")
    for x in range(178, 226, 8):
        h = s.rng.randint(18, 36)
        c.rect(x, G - 2 - h, 8, h, "#4C6285"); [c.rect(x + 2, y, 2, 2, "#FFE27A") for y in range(G - h, G - 6, 5)]
    c.rect(250, 48, 2, 22, INK); light(c, 245, 16, 2)
    for x in range(262, 298, 6):
        c.rect(x, G, 3, 12, "#D8DEE6")
    car(s.sprite("drive"), 205, G + 5, RED)
    g = s.sprite("blink"); g.rect(268, 40, 16, 3, MINT); [g.rect(284 - i, 41 - i - 1, 1, 2 * i + 3, MINT) for i in range(-1, 5)]


def xtraflow(s):
    c = s.c
    c.rect(180, 12, 112, 66, "#7FA36A"); c.rect(180, 36, 112, 18, "#3B4557"); c.rect(227, 12, 18, 66, "#3B4557")
    for i in range(7):
        c.rect(182 + i * 7, 45, 4, 1, GOLD); c.rect(248 + i * 7, 45, 4, 1, GOLD) if i < 6 else None
        if i < 3: c.rect(236, 13 + i * 8, 1, 4, GOLD); c.rect(236, 57 + i * 8, 1, 4, GOLD)
    for x, y in ((196, 25), (208, 65), (270, 24), (258, 66), (284, 66), (186, 66)):
        c.disc(x, y, 4, "#3E7A4E"); c.disc(x - 1, y - 1, 2, "#6FBF8B")
    def top(k, x, y, col, up=False):
        w, h = (7, 11) if up else (11, 7)
        box(k, x, y, w, h, col); k.rect(x + 2, y + 2, w - 4, h - 4, "#CFE6F2")
    top(c, 228, 14, GOLD, True); top(c, 228, 24, PAPER, True); top(c, 237, 58, BLUE, True)
    top(s.sprite("drive"), 206, 46, RED); top(s.sprite("drive", -2.5), 262, 37, "#6FBF8B")
    b = s.sprite("blink"); b.rect(224, 38, 2, 14, MINT); b.rect(246, 38, 2, 14, MINT); c.rect(229, 34, 14, 2, RED); c.rect(229, 54, 14, 2, RED)


def cortex(s):
    c, on = s.c, s.sprite("blink")
    layers = [(190, (24, 40, 56)), (218, (16, 32, 48, 64)), (246, (16, 32, 48, 64)), (274, (28, 52))]
    for (xa, a), (xb, b) in zip(layers, layers[1:]):
        for i, ya in enumerate(a):
            for j, yb in enumerate(b):
                c.line(xa, ya, xb, yb, "#7FB5E0" if (i + j) % 3 == 0 else "#46618C")
    for k, (x, ys) in enumerate(layers):
        for i, y in enumerate(ys):
            ball(c, x, y, 4, (GOLD, MINT, SKY, RED)[k])
            if (i + k) % 2: on.disc(x, y, 2, PAPER)


def unihelp(s):
    c = s.c
    box(c, 184, 38, 62, 33, "#F1DFC0")
    for i in range(16):
        c.rect(181 + i * 2, 38 - i * .8, 68 - i * 4, 1, RED if i % 4 else "#B63A1C")
    for x in (190, 201, 222, 233):
        for y in (43, 55):
            box(c, x, y, 6, 8, SKY)
    box(c, 211, 54, 8, 17, DARKWOOD)
    s.pine(176, G, 22); s.pine(294, G, 26)
    person(c, 258, G + 2, BLUE); person(c, 274, G + 2, RED, "#6B4A32")
    bubble(s.sprite("bob"), 248, 36, "bus?"); bubble(s.sprite("bob", -.8), 256, 14, "5:15", GOLD)


def reporelic(s):
    c = s.c
    for i in range(16):  # dig site
        c.rect(196 + i, G - 2 + i * .7, 76 - 2 * i, 1, "#8F6840")
    box(c, 208, 18, 48, 56, "#C9B28A"); c.rect(210, 20, 44, 2, "#E3D2AE"); c.rect(252, 22, 2, 50, "#A38D66")
    c.text(214, 26, "def", "#6B4A32")
    for i, (a, w, col) in enumerate(((0, 26, "#8F7650"), (4, 18, RED), (4, 24, "#8F7650"), (8, 14, "#3D7470"), (0, 20, "#8F7650"))):
        c.rect(214 + a, 38 + i * 6, w, 2, col)
    c.line(240, 20, 244, 32, "#8F7650"); c.line(244, 32, 240, 38, "#8F7650")
    m = s.sprite("sway"); ball(m, 262, 46, 9, "#DDF3FA"); m.disc(262, 46, 7, "#F4FCFF"); m.line(269, 53, 279, 63, DARKWOOD, 3)
    m.text(258, 42, "?", RED)
    person(c, 184, G + 2, GREEN, DARKWOOD); c.rect(182, G - 12, 9, 1, DARKWOOD)


def vault(s):
    c = s.c
    box(c, 212, 12, 60, 60, STEEL); box(c, 216, 16, 52, 52, "#AEB8C4")
    ball(c, 242, 42, 21, "#C9D0D8"); ball(c, 242, 42, 13, "#8A95A3")
    for a in range(8):
        x, y = 242 + 17 * math.cos(a * math.pi / 4), 42 + 17 * math.sin(a * math.pi / 4)
        c.rect(round(x) - 1, round(y) - 1, 2, 2, INK)
    for a in range(3):
        dx, dy = 12 * math.cos(a * math.pi / 3 + .5), 12 * math.sin(a * math.pi / 3 + .5)
        c.line(242 - dx, 42 - dy, 242 + dx, 42 + dy, INK, 2)
    ball(c, 242, 42, 3, GOLD)
    for y, d in ((24, 6), (42, 0), (60, -6)):
        c.rect(178, y + d, 34, 2, GOLD); c.rect(272, y + d, 24, 2, MINT); box(c, 174, y + d - 3, 8, 8, RED); box(c, 291, y + d - 3, 8, 8, GREEN)
    p = s.sprite("sway"); [p.rect(190 + i * 8, y, 3, 2, PAPER) for i, y in enumerate((30, 42, 54))]


def playground(s):
    c = s.c
    c.rect(196, 26, 2, 45, RED); c.rect(208, 26, 2, 45, RED); [c.rect(198, y, 10, 1, RED) for y in range(32, 70, 6)]
    box(c, 194, 22, 20, 5, GOLD)
    for i in range(40):
        c.rect(212 + i, 26 + i * 1.05, 4, 3, BLUE); c.rect(212 + i, 25 + i * 1.05, 1, 1, INK)
    c.rect(258, 24, 38, 2, DARKWOOD); c.line(260, 24, 255, 71, DARKWOOD, 2); c.line(292, 24, 297, 71, DARKWOOD, 2)
    w = s.sprite("sway"); w.rect(268, 26, 1, 30, INK); w.rect(282, 26, 1, 30, INK); w.rect(266, 56, 19, 3, RED)
    box(w, 269, 43, 13, 13, STEEL); w.rect(272, 47, 2, 3, MINT); w.rect(277, 47, 2, 3, MINT); w.rect(273, 52, 5, 1, INK)
    for x, y, ch, col in ((176, 60, "A", GOLD), (187, 60, "I", MINT), (181, 49, "?", RED)):
        box(c, x, y, 11, 11, col); c.text(x + 3, y + 2, ch, INK)


def emu(s):
    c = s.c
    box(c, 176, 34, 46, 36, "#24443F"); box(c, 188, 42, 22, 20, INK); c.text(192, 48, "32", MINT)
    for i in range(6):
        c.rect(180 + i * 7, 30, 3, 4, GOLD); c.rect(180 + i * 7, 70, 3, 3, GOLD)
    b = s.sprite("bob")
    for x, y, r in ((252, 48, 11), (262, 46, 11), (270, 49, 8)):
        b.disc(x, y, r + 1, INK)
    for x, y, r in ((252, 48, 11), (262, 46, 11), (270, 49, 8)):
        b.disc(x, y, r, "#7A5B43")
    for i in range(12):
        b.line(246 + i * 2.4, 42 + i % 3 * 4, 249 + i * 2.4, 47 + i % 3 * 4, "#9C7A5C")
    b.rect(242, 20, 6, 26, INK); b.rect(243, 20, 4, 27, "#6D8FB0"); box(b, 239, 12, 11, 10, "#4A3A30")
    b.rect(233, 16, 7, 3, INK); b.rect(234, 17, 5, 1, GOLD); b.rect(241, 15, 3, 3, PAPER); b.rect(241, 16, 2, 2, INK); b.rect(242, 9, 1, 4, INK); b.rect(246, 8, 1, 5, INK)
    for x in (255, 264):
        c.rect(x, 56, 2, 15, INK); c.rect(x - 4, 71, 7, 2, INK)


def tower(s):
    c = s.c
    c.rect(0, G - 2, W, 9, "#D8B98A"); c.rect(0, G - 2, W, 1, "#B99262")
    box(c, 226, 30, 24, 42, "#AEB8C4")
    for y in range(34, 70, 5):
        for x in range(228 + (y // 5 % 2) * 4, 248, 8):
            c.rect(x, y, 5, 3, "#8A95A3")
    for x in (222, 230, 238, 246):
        box(c, x, 22, 7, 9, "#AEB8C4")
    c.rect(222, 28, 31, 4, "#8A95A3"); box(c, 233, 58, 10, 14, DARKWOOD); c.rect(237, 8, 1, 14, DARKWOOD); f = s.sprite("sway"); f.rect(238, 8, 10, 6, RED)
    s.pine(290, G - 2, 24); s.pine(278, G - 3, 18)
    for i, col in enumerate((GREEN, "#8E6BC0")):
        e = s.sprite("bob", -i * .5); ball(e, 182 + i * 18, G - 1, 5, col); e.rect(179 + i * 18, G - 3, 2, 2, PAPER); e.rect(184 + i * 18, G - 3, 2, 2, PAPER)
    b = s.sprite("blink"); ball(b, 213, 38, 2, GOLD)


def geo(s):
    c = s.c
    cols = ("#6FA573", "#D9C27A", "#3E7A4E", "#8FC1DC", "#B7BFC8", "#A8C76A")
    for j in range(4):
        for i in range(8):
            c.rect(182 + i * 14 - j * 2, 46 + j * 8, 13, 7, cols[(i * 5 + j * 3) % 6])
            if (i + j) % 3 == 0: c.rect(184 + i * 14 - j * 2, 48 + j * 8, 8, 1, "#FFFFFF")
    sat = s.sprite("bob"); box(sat, 226, 10, 16, 13, PAPER); sat.rect(222, 15, 4, 2, INK); sat.rect(242, 15, 4, 2, INK)
    for x in (202, 246):
        box(sat, x, 11, 20, 11, BLUE); [sat.rect(x + k, 11, 1, 11, INK) for k in (6, 13)]
    ball(sat, 234, 24, 3, GOLD)
    b = s.sprite("blink"); [b.line(234, 28, x, 45, "#EAF6FF") for x in (222, 249)]; b.rect(222, 45, 28, 1, RED); b.rect(222, 62, 28, 1, RED); b.rect(222, 45, 1, 18, RED); b.rect(249, 45, 1, 18, RED)


def mono(s):
    c = s.c
    c.rect(0, G - 1, W, 15, "#3B4557")
    car(c, 216, G + 4, GOLD)
    b = s.sprite("blink")
    ax, ay, bx, by, d, e = 210, 50, 258, 76, 14, -12
    for (x0, y0) in ((0, 0), (d, e)):
        for p in ((ax, ay, bx, ay), (ax, by, bx, by), (ax, ay, ax, by), (bx, ay, bx, by)):
            b.line(p[0] + x0, p[1] + y0, p[2] + x0, p[3] + y0, MINT)
    for x, y in ((ax, ay), (bx, ay), (ax, by), (bx, by)):
        b.line(x, y, x + d, y + e, MINT)
    box(c, 176, 34, 22, 16, INK); ball(c, 188, 42, 5, SKY); c.rect(180, 31, 7, 3, INK)
    c.line(186, 50, 180, 71, INK); c.line(187, 50, 194, 71, INK)


def auth(s):
    c = s.c
    box(c, 184, 24, 66, 42, BLUE); c.rect(185, 32, 64, 7, INK); box(c, 190, 44, 11, 8, GOLD)
    for i in range(4):
        c.rect(190 + i * 13, 56, 9, 3, "#CFE6F2")
    sh = s.sprite("bob")
    for j in range(40):
        half = 17 if j < 18 else 17 * math.sqrt(max(0, 1 - ((j - 18) / 22) ** 2))
        sh.rect(264 - half - 1, 22 + j, 2 * half + 2, 1, INK)
        if 1 < j < 38: sh.rect(264 - half + 1, 22 + j, 2 * half - 2, 1, GREEN)
    tick(sh, 257, 34, PAPER, 3)


def sketch(s):
    c = s.c
    box(c, 186, 8, 62, 62, PAPER)
    for k in range(1, 12):
        c.rect(187, 9 + k * 5, 60, 1, "#DDE3EA"); c.rect(187 + k * 5, 9, 1, 60, "#DDE3EA")
    seven = [(3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2), (8, 3), (7, 4), (7, 5), (6, 6), (6, 7), (5, 8), (5, 9)]
    for x, y in seven:
        c.rect(188 + x * 5, 10 + y * 5, 4, 4, INK)
    p = s.sprite("sway")
    for i in range(24):
        p.rect(217 + i, 53 - i, 5, 4, INK if i < 3 else "#F0D3A8" if i < 7 else GOLD if i < 21 else RED)
    for i, w in enumerate((6, 3, 8, 4, 2, 5, 3, 26, 4, 6)):
        c.rect(258, 10 + i * 6, w, 4, RED if i == 7 else "#8A95A3")


def news(s):
    c = s.c
    box(c, 184, 12, 60, 62, "#EFE7D6"); c.rect(186, 14, 56, 12, INK); c.text(196, 17, "NJACK", PAPER)
    box(c, 189, 30, 24, 18, SKY); c.disc(196, 36, 2, GOLD); [c.rect(190 + i, 47 - i // 2, 22 - i, 1, GREEN) for i in range(0, 12, 2)]
    for i in range(8):
        c.rect(217, 31 + i * 5, 21 - (i % 3) * 3, 2, "#8A95A3")
    for i in range(4):
        c.rect(189, 53 + i * 5, 24 - (i % 2) * 5, 2, "#8A95A3")
    box(c, 258, 54, 22, 18, "#24344E"); c.rect(262, 51, 14, 4, INK)
    q = s.sprite("bob")
    for i in range(34):
        w = 3 + 5 * math.sin(i / 33 * math.pi)
        q.rect(268 + i * .5 - w / 2, 50 - i, w, 1, PAPER if i % 5 else "#CFE0EE")
    q.line(268, 54, 285, 17, STEEL)


def ttt(s):
    c = s.c
    box(c, 200, 6, 68, 68, WOOD, DARKWOOD)
    for k in (1, 2):
        c.rect(200 + k * 22, 11, 2, 58, DARKWOOD); c.rect(205, 6 + k * 22, 58, 2, DARKWOOD)
    def put(k, col, row, who):
        x, y = 211 + col * 22 + 1, 17 + row * 22 + 1
        if who == "x": k.line(x - 6, y - 6, x + 5, y + 5, RED, 2); k.line(x + 5, y - 6, x - 6, y + 5, RED, 2)
        else: k.disc(x, y, 7, BLUE); k.disc(x, y, 4, WOOD)
    for col, row, who in ((0, 0, "x"), (1, 0, "o"), (2, 0, "o"), (1, 1, "x"), (0, 2, "o")):
        put(c, col, row, who)
    put(s.sprite("blink"), 2, 2, "x")
    s.pine(186, G, 24); s.pine(286, G, 28)


def transcript(s):
    c = s.c
    box(c, 186, 20, 48, 38, "#17233A"); c.rect(190, 52, 40, 2, "#46618C"); c.rect(190, 52, 18, 2, RED); ball(c, 210, 36, 9, RED, PAPER)
    for i in range(9):
        c.rect(207 + i, 32 + i // 2, 1, 9 - 2 * (i // 2), PAPER)
    box(c, 250, 8, 42, 64, PAPER)
    for i, w in enumerate((30, 34, 26, 32, 20)):
        c.rect(254, 13 + i * 5, w, 2, "#A9B4C0")
    c.rect(254, 41, 34, 1, INK)
    for i, w in enumerate((32, 24)):
        c.rect(254, 47 + i * 7, w, 4, GOLD)
    a = s.sprite("sway"); a.rect(237, 37, 5, 3, PAPER); [a.rect(242 + i, 34 + i, 1, 9 - 2 * i, PAPER) for i in range(5)]


def bench(s):
    c = s.c
    for y in (48, 54):
        box(c, 188, y, 94, 5, WOOD, DARKWOOD)
    box(c, 184, 61, 102, 5, WOOD, DARKWOOD); [c.rect(x, 66, 3, 9, INK) for x in (192, 275)]
    cat, dog = s.sprite("bob"), s.sprite("bob", -.8)
    o, o2 = "#E89A4F", "#C9742F"  # cat
    box(cat, 204, 40, 17, 22, o); box(cat, 202, 26, 21, 16, o); cat.sprite(202, 21, ["#....", "##...", "#o#..", "#oo#.", "#ooo#"], {"#": INK, "o": o}); cat.sprite(218, 21, ["....#", "...##", "..#o#", ".#oo#", "#ooo#"], {"#": INK, "o": o})
    [cat.rect(x, 27, 2, 4, o2) for x in (208, 212, 216)]; cat.rect(206, 33, 3, 3, INK); cat.rect(216, 33, 3, 3, INK); cat.rect(211, 36, 3, 2, "#D8607A"); cat.rect(208, 48, 9, 13, "#F6D9B8")
    f, e = "#B98A5E", "#7A5238"  # dog
    box(dog, 244, 40, 18, 22, f); box(dog, 241, 24, 24, 18, f); box(dog, 237, 24, 6, 16, e); box(dog, 263, 24, 6, 16, e)
    dog.rect(246, 30, 3, 3, INK); dog.rect(257, 30, 3, 3, INK); dog.rect(248, 34, 10, 7, "#EBD3B8"); dog.rect(251, 34, 4, 3, INK); dog.rect(252, 39, 2, 4, "#D8607A"); dog.rect(248, 48, 10, 13, "#EBD3B8")


def truth(s):
    c = s.c
    c.line(196, 72, 212, 8, DARKWOOD, 2); c.line(254, 72, 238, 8, DARKWOOD, 2); box(c, 188, 14, 74, 46, PAPER); c.rect(186, 60, 78, 3, DARKWOOD)
    ball(c, 206, 32, 8, RED); box(c, 222, 26, 15, 15, BLUE)
    for j in range(14):
        c.rect(249 - j / 2, 27 + j, j + 1, 1, INK if j in (0, 13) else GOLD)
    for i, w in enumerate((40, 26)):
        c.rect(195, 47 + i * 5, w, 2, "#A9B4C0")
    t = s.sprite("bob"); ball(t, 272, 50, 11, GREEN); tick(t, 266, 46, PAPER, 2)
    e = s.sprite("blink"); [e.rect(x, 18, 3, 1, INK) for x in (198, 204, 210)]


def simplex(s):
    c = s.c
    box(c, 180, 8, 108, 66, PAPER); c.rect(190, 14, 2, 52, INK); c.rect(190, 64, 92, 2, INK)
    pts = [(192, 63), (192, 34), (212, 22), (242, 26), (262, 44), (266, 63)]
    for y in range(20, 64):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y) != (y1 <= y): xs.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
        if len(xs) > 1: c.rect(min(xs), y, max(xs) - min(xs), 1, "#CFE6F2")
    for a, b in zip(pts, pts[1:]):
        c.line(*a, *b, BLUE)
    for a, b in zip(pts[:3], pts[1:4]):
        c.line(*a, *b, RED, 2)
    for x, y in pts[:3]:
        ball(c, x, y, 2, GOLD)
    f = s.sprite("sway"); c.rect(242, 11, 1, 16, INK); f.rect(243, 11, 11, 7, RED); ball(c, 242, 26, 3, MINT)


def stage(s):
    c = s.c
    c.rect(176, 8, 118, 66, "#2B1B36"); c.rect(176, 62, 118, 12, WOOD); c.rect(176, 62, 118, 1, DARKWOOD)
    for x in range(176, 192, 4):
        c.rect(x, 8, 3, 54, RED); c.rect(x + 102, 8, 3, 54, RED); c.rect(x + 3, 8, 1, 54, "#A2331A"); c.rect(x + 105, 8, 1, 54, "#A2331A")
    box(c, 206, 14, 40, 26, SKY); c.disc(236, 21, 3, GOLD); [c.rect(207 + i, 39 - min(i, 24 - i) * .9, 1, max(1, min(i, 24 - i) * .9), GREEN) for i in range(25)]
    for i in range(46):
        c.rect(262 - i * .26, 16 + i, i * .52 + 2, 1, "#4A3350")
    c.rect(249, 61, 27, 2, "#F9E7A0"); c.rect(259, 12, 8, 4, STEEL)
    person(c, 260, 62, GOLD, "#D9A77C"); g = s.sprite("blink")
    for x, y, w, h in ((253, 45, 20, 1), (253, 66, 20, 1), (253, 45, 1, 22), (272, 45, 1, 22)):
        g.rect(x, y, w, h, GOLD)
    for i in range(10):
        c.disc(182 + i * 12, 81, 5, "#120C1A")


def drive(s):
    c = s.c
    box(c, 178, 34, 116, 42, "#2A3547"); box(c, 182, 10, 108, 26, "#F0A878"); c.rect(183, 28, 106, 7, "#4B4A6B"); c.rect(232, 28, 8, 7, "#777591")
    [c.rect(235, y, 2, 2, GOLD) for y in (29, 33)]
    ball(c, 206, 60, 16, INK); c.disc(206, 60, 12, "#2A3547"); c.rect(194, 59, 25, 3, INK); ball(c, 206, 60, 4, STEEL)
    box(c, 236, 40, 46, 30, "#0F1A2E")
    f = s.sprite("blink")
    for r in (2, 5, 8, 11):
        for a in range(-10, 191, 6):
            x, y = 251 + r * .8 * math.cos(math.radians(a)), 56 - r * math.sin(math.radians(a))
            f.set(round(x), round(y), MINT)
        f.rect(round(251 - r * .8), 57, 1, 6 - r // 3, MINT); f.rect(round(251 + r * .8), 57, 1, 6 - r // 3, MINT)
    tick(c, 266, 50, PAPER, 2)


def evolve(s):
    c = s.c
    for x in range(0, 300, 10):
        for y in (G, G + 7):
            box(c, x, y, 10, 7, "#C9743F", "#7A3E1D")
    for x in (206, 216, 236):
        box(c, x, 36, 10, 10, "#C9743F", "#7A3E1D")
    q = s.sprite("bob"); box(q, 226, 36, 10, 10, GOLD, "#8F6A14"); q.text(229, 38, "?", INK)
    box(c, 270, 44, 18, 26, GREEN); box(c, 267, 40, 24, 7, GREEN)
    for i in range(5):
        r = s.sprite("run", -i * .13); x = 178 + i * 14
        ball(r, x + 4, G - 13, 3, SKIN); r.rect(x + 1, G - 17, 7, 2, (BLUE, "#8E6BC0", GOLD, MINT, RED)[i]); r.rect(x + 1, G - 9, 7, 5, (BLUE, "#8E6BC0", GOLD, MINT, RED)[i]); r.rect(x + 1, G - 4, 2, 4, INK); r.rect(x + 6, G - 4, 2, 4, INK)
    for a in ((250, 12), (250, 26)):
        for b in ((268, 8), (268, 19), (268, 30)):
            c.line(*a, *b, INK); c.line(*b, 286, 19, INK)
    for x, y, col in ((250, 12, GOLD), (250, 26, GOLD), (268, 8, SKY), (268, 19, SKY), (268, 30, SKY), (286, 19, RED)):
        ball(c, x, y, 2, col)


REPOS = {
    "DHAV-Hy": (dhav, "morning", "DHAV-Hy", ["A robot dog on wheels", "that gallops blind"]),
    "CrossSight": (crosssight, "dusk", ["CrossSight"], ["Number plates from many", "cameras, on one city map"]),
    "CrossFlow": (crossflow, "dawn", "CrossFlow", ["See every vehicle, then", "decide who gets green"]),
    "XtraFlow": (xtraflow, "noon", "XtraFlow", ["Signals that react to", "who is waiting"]),
    "CortexCPP": (cortex, "night", "CortexCPP", ["Machine learning from", "scratch in C++17"]),
    "UNIHELP": (unihelp, "noon", "UniHelp", ["One assistant for", "everything on campus"]),
    "RepoRelic": (reporelic, "desert", "RepoRelic", ["Digs through Python code", "and tests the risky parts"]),
    "circuit-vault": (vault, "night", "Circuit Vault", ["Save and restore single", "circuits in Logisim"]),
    "ai-ml-playground": (playground, "noon", ["AI/ML", "Playground"], ["Learn by changing things"]),
    "AMU_EMU": (emu, "desert", "AMU_EMU", ["An assembler and emulator", "for a 32-bit processor"]),
    "gamedev": (tower, "morning", ["Tower Defense"], ["An early prototype in", "C++ and SDL2"]),
    "GeoVision": (geo, "dawn", "GeoVision", ["Reading land use from", "satellite images"]),
    "Mono3DBench": (mono, "dusk", "Mono3DBench", ["3D boxes from one camera", "(design stage)"]),
    "NeuralAuth": (auth, "snow", ["NeuralAuth"], ["Scores payment risk", "and tells you why"]),
    "NeuroSketch": (sketch, "dawn", "NeuroSketch", ["Draw a digit, and NumPy", "tells you what it is"]),
    "njack-articles": (news, "morning", ["NJACK Articles"], ["Machine learning,", "explained in writing"]),
    "tic_tac_toe": (ttt, "snow", ["Tic Tac Toe"], ["Two players, one", "terminal, plain C++"]),
    "TranscriptMind": (transcript, "dusk", ["TranscriptMind"], ["Long videos into", "short summaries"]),
    "VisionBench": (bench, "noon", "VisionBench", ["Cat or dog? Six models", "take the same test"]),
    "truthvis": (truth, "morning", "TruthVis", ["Do vision models really", "look at the picture?"]),
    "OT_assign_2501CS09": (simplex, "snow", ["Optimization", "Techniques"], ["Big-M, VAM and MODI"]),
    "fun_demo": (stage, "night", ["Live Event", "Demos"], ["Pick a student, paint", "a spoken idea"]),
    "Drive_auth_edge": (drive, "dusk", ["DriveAuth", "Edge"], ["Pay from the car with", "a face or fingerprint"]),
    "mario-game": (evolve, "noon", ["Mario AI"], ["Small neural networks", "evolve to finish a level"]),
}


def main():
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for i, (repo, (draw, mood, title, lines)) in enumerate(REPOS.items()):
        if len(sys.argv) > 2 and repo not in sys.argv[2:]:
            continue
        scene = Scene(mood, i + 3)
        draw(scene)
        name = " ".join(title) if isinstance(title, list) else title
        svg = scene.render(title, lines, f"{name}: {' '.join(lines)}")
        (out / f"{repo}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
