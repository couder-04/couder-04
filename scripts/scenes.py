"""The two pixel-art cards on the profile: the mountain desk and the year ridgeline."""

import math
import random

from pixel import Canvas, dithered, text_width, wrap

INK = "#1B2A41"
SKY = ["#79B8E0", "#97CAE8", "#B5DAEE", "#D3E8F0", "#EFEBDD", "#FBE0BE"]
FLAGS = [("#2F6FC4", "#24569B"), ("#F7F7F2", "#D5DCE2"), ("#D8453B", "#AD332C"),
         ("#3C9A5F", "#2D7748"), ("#F2BF3A", "#CB9B25")]


def stars(n):
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def ridge(rng, w, peaks):
    """Skyline height per column, and which peak owns the column."""
    out, jitter = [], 0
    for x in range(w):
        if x % 3 == 0:
            jitter = rng.choice([-1, 0, 0, 1])
        y, px, py = min((py + abs(x - px) * s, px, py) for px, py, s in peaks)
        out.append((round(y) + jitter, px, py))
    return out


def mountains(c, rng, peaks, base, lit, shade, snow=None):
    for x, (top, px, py) in enumerate(ridge(rng, c.w, peaks)):
        for y in range(max(top, 0), base):
            # The sun is on the right, so the face right of each wandering ridge is lit.
            edge = px + 3 * math.sin((y - py) * 0.35) - (y - py) * 0.18
            bright = x > edge
            if snow and y - py < 13 + 4 * math.sin(x * 1.1) + 3 * math.sin(x * 0.45):
                c.set(x, y, snow[0] if bright else snow[1])
            else:
                c.set(x, y, lit if bright else shade)


def pine(c, x, base, h, dark, light):
    for j in range(h):
        half = (j % 5) // 2 + j * 0.24
        for i in range(-int(half), int(half) + 1):
            c.set(x + i, base - h + j, light if i > half * 0.35 else dark)
    c.rect(x, base, 1, 2, "#5A4030")


def cloud(w):
    c = Canvas(w, 9)
    c.rect(3, 5, w - 6, 3, "#FFFFFF")
    c.rect(0, 6, w, 2, "#FFFFFF")
    c.rect(w // 4, 2, w // 3, 4, "#FFFFFF")
    c.rect(w // 2, 3, w // 4, 3, "#FFFFFF")
    c.rect(2, 8, w - 5, 1, "#DCEAF3")
    return c.svg()


def robot():
    """DHAV-Hy: four legs that end in wheels."""
    c = Canvas(48, 36)
    o, w, d, g = "#E8502B", "#F6F4EE", INK, "#8A95A3"
    for x, hue in ((9, g), (33, g), (5, d), (29, d)):
        c.line(x + 4, 13, x, 20, hue, 2)
        c.line(x, 20, x + 4, 27, hue, 2)
        c.disc(x + 5, 29, 4, d)
        c.disc(x + 5, 29, 1, o if hue == d else g)
    c.rect(4, 5, 35, 10, d)
    c.rect(5, 6, 33, 8, w)
    c.rect(5, 12, 33, 2, "#D6D9DC")
    c.rect(8, 8, 18, 3, o)
    c.rect(34, 2, 11, 10, d)
    c.rect(35, 3, 9, 8, "#2C3D59")
    c.rect(41, 5, 2, 3, "#7FE3F5")
    c.rect(37, 5, 2, 3, "#7FE3F5")
    c.rect(13, 1, 1, 4, d)
    return c.svg()


def desk_scene(projects, merged_count):
    """projects: [{name, stars}] sorted by stars. One prayer flag per merged PR."""
    W, H = 300, 184
    rng = random.Random(4)
    c = Canvas(W, H)
    for y in range(110):
        for x in range(W):
            c.set(x, y, dithered(x, y, y / 92, SKY))
    for r, hue in ((17, "#FBEBCB"), (13, "#FDF1D2")):
        c.disc(263, 52, r, hue)
    c.disc(263, 52, 9, "#FFFBEA")

    far = [(18, 62, 0.8), (70, 58, 0.7), (128, 62, 0.6), (188, 62, 0.7), (238, 68, 0.7), (292, 62, 0.8)]
    mountains(c, rng, far, 125, "#B4CEE2", "#A2C0D9")
    mid = [(36, 58, 1.05), (4, 78, 0.9), (94, 57, 0.9), (150, 60, 0.9), (208, 57, 0.95), (248, 84, 0.9), (288, 76, 1.0)]
    mountains(c, rng, mid, 135, "#7FA3C4", "#5F86AC", ("#FFFFFF", "#CFE0EE"))

    trees = Canvas(W, H)
    for x in range(W):
        trees.rect(x, 113 + 4 * math.sin(x / 21) + 2 * math.sin(x / 7), 1, 40, "#5E9288")
    for x in range(0, W, 7):
        pine(trees, x + rng.randint(-1, 2), 126 + rng.randint(-2, 2), rng.randint(13, 21), "#3D7470", "#4E8A80")
    for x in list(range(-1, 66, 10)) + list(range(236, 304, 10)):
        pine(trees, x + rng.randint(-1, 1), 146, rng.randint(24, 35), "#23514F", "#33695F")

    desk = Canvas(W, H)
    desk.rect(0, 147, W, 37, "#CC9562")
    for y, hue in ((147, "#E4B482"), (148, "#D9A572"), (157, "#B67F4F"), (168, "#B67F4F")):
        desk.rect(0, y, W, 1, hue)
    for _ in range(46):
        desk.rect(rng.randint(0, W), rng.choice([151, 154, 161, 164]), rng.randint(5, 20), 1, "#C28A58")
    desk.rect(0, 177, W, 1, "#E0AE7C")
    desk.rect(0, 178, W, 6, "#8F5F3B")

    # Laptop
    mac = Canvas(W, H)
    mac.rect(54, 164, 194, 2, "#A87446")
    mac.rect(61, 53, 178, 99, "#AEB6C0")
    mac.rect(62, 52, 176, 1, "#D9DEE4")
    mac.rect(62, 53, 176, 97, "#12161E")
    mac.rect(65, 56, 170, 91, "#17233A")
    mac.rect(141, 53, 18, 6, "#12161E")
    mac.set(150, 55, "#3A4A63")
    for i in range(12):
        mac.rect(61 - i // 2, 151 + i, 178 + 2 * (i // 2), 1, "#CDD3DA" if i < 10 else "#98A1AD")
    for row in range(3):
        for k in range(30):
            mac.rect(66 + k * 5.6, 153 + row * 2, 4, 1, "#3B4452")
    mac.rect(134, 159, 32, 2, "#B4BCC6")

    top = 62
    mac.text(68, top, "$ gh pr list -s merged", "#F4F1EA")
    for i, p in enumerate(projects[:6]):
        y = top + 13 + i * 10
        tally = f"\u2605{stars(p['stars'])}"
        mac.text(68, y, "\u2713", "#6FE0A0")
        mac.text(80, y, p["name"][:18], "#BFE6FF")
        mac.text(233 - text_width(tally), y, tally, "#FFC95C")
    foot = f"{merged_count} PRs, {len(projects)} projects"
    end = mac.text(68, top + 75, foot, "#FF8A65")

    # Books, mug and a Raspberry Pi
    props = Canvas(W, H)
    for y, x, w, hue, band in ((163, 256, 40, "#2F6FC4", "#F2BF3A"), (157, 259, 36, "#E8502B", "#F6F4EE"),
                               (151, 257, 34, "#2D7F6D", "#BFE6D3")):
        props.rect(x, y, w, 6, hue)
        props.rect(x + 5, y, 3, 6, band)
        props.rect(x, y + 5, w, 1, INK)
    props.rect(264, 138, 15, 13, "#F6F4EE")
    props.rect(264, 138, 3, 13, "#D6DDE4")
    props.rect(265, 138, 13, 2, "#5B3A26")
    for x, y, w, h in ((279, 140, 4, 2), (282, 141, 2, 6), (279, 146, 4, 2)):
        props.rect(x, y, w, h, "#F6F4EE")
    props.rect(269, 143, 6, 4, "#E8502B")
    props.rect(14, 170, 26, 6, "#2F8F5B")
    props.rect(14, 175, 26, 1, "#1F6B42")
    props.rect(18, 171, 6, 3, INK)
    props.rect(34, 170, 6, 4, "#C9D0D8")
    props.rect(27, 171, 4, 2, "#E0B84C")

    steam = Canvas(20, 16)
    for x, y in ((4, 12), (4, 11), (5, 10), (5, 9), (4, 8), (10, 13), (11, 12), (11, 11), (10, 10), (10, 9), (11, 8)):
        steam.set(x, y, "#FFFFFF")
    bird = Canvas(9, 4)
    bird.sprite(0, 0, ["##...##..", "..#.#....", "...#....."], {"#": INK})

    name = Canvas(W, 24)
    label = "PARTH TOMAR"
    nx = (W - text_width(label, 2)) // 2
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2)):
        name.text(nx + dx, 5 + dy, label, "#FFFFFF", 2)
    name.text(nx, 5, label, INK, 2)

    # Prayer flags. More merges pack the line tighter instead of dropping flags.
    rope = Canvas(W, 60)
    sag = lambda x: 24 + 11 * (1 - ((x - W / 2) / (W / 2)) ** 2)
    for x in range(W):
        rope.rect(x, round(sag(x)), 1, 1, "#6B5442")
    n = min(max(merged_count, 1), 40)
    step = (W - 16) / n
    fw = max(4, min(13, int(step) - 3))
    flags = []
    for i in range(n):
        light, dark = FLAGS[i % 5]
        f = Canvas(fw, 12)
        f.rect(0, 0, fw, 11, light)
        f.rect(0, 0, fw, 1, dark)
        f.rect(fw - 2, 1, 2, 10, dark)
        if fw > 8:
            f.rect(3, 4, fw - 7, 1, dark)
            f.rect(3, 6, fw - 7, 1, dark)
        x = round(8 + step * i + (step - fw) / 2)
        flags.append(f'<g transform="translate({x} {round(sag(x + fw / 2)) + 1})">'
                     f'<g class="fl" style="animation-delay:-{i * 0.35 % 2.4:.2f}s">{f.svg()}</g></g>')

    body = "".join([
        c.svg(),
        f'<g class="c1"><g transform="translate(18 8)">{cloud(34)}</g></g>',
        f'<g class="c2"><g transform="translate(232 14)">{cloud(42)}</g></g>',
        f'<g class="bd"><g transform="translate(236 48)">{bird.svg()}</g>'
        f'<g transform="translate(248 50)">{bird.svg()}</g></g>',
        '<g class="mi" fill="#FFFFFF"><rect x="-20" y="101" width="190" height="4" opacity=".5"/>'
        '<rect x="130" y="106" width="200" height="4" opacity=".42"/></g>',
        trees.svg(), name.svg(), rope.svg(), *flags, desk.svg(), mac.svg(),
        f'<rect class="cur" x="{end + 1}" y="{top + 75}" width="5" height="7" fill="#F4F1EA"/>',
        props.svg(),
        '<rect class="led" x="16" y="172" width="1" height="1" fill="#FF5B45"/>',
        f'<g transform="translate(264 122)"><g class="st">{steam.svg()}</g></g>',
        '<rect x="7" y="167" width="42" height="1" fill="#A87446"/>',
        f'<g transform="translate(4 134)"><g class="bot">{robot()}</g></g>',
    ])
    css = (
        "@keyframes drift{50%{transform:translateX(26px)}}@keyframes wave{50%{transform:translateY(1px)}}"
        "@keyframes blink{50%{opacity:0}}@keyframes rise{0%{opacity:0;transform:translateY(3px)}40%{opacity:.8}"
        "100%{opacity:0;transform:translateY(-5px)}}@keyframes fly{to{transform:translate(-226px,0)}}"
        ".c1{animation:drift 60s ease-in-out infinite}.c2{animation:drift 80s ease-in-out infinite reverse}"
        ".mi{animation:drift 34s ease-in-out infinite}.fl{animation:wave 2.4s steps(1) infinite}"
        ".cur{animation:blink 1.1s steps(1) infinite}.led{animation:blink .9s steps(1) infinite}"
        ".st{animation:rise 3.6s steps(9) infinite}.bot{animation:wave 1.4s steps(1) infinite}"
        ".bd{animation:fly 45s linear infinite alternate}"
    )
    title = (f"Pixel art: a MacBook on a wooden desk on a bright mountain morning. Its screen lists "
             f"{merged_count} merged pull requests in {len(projects)} open source projects. "
             "One prayer flag hangs for each merged pull request, and a wheeled robot dog stands on the desk.")
    return wrap(W, H, body, title, css)


def ridgeline(weeks, total):
    """weeks: [{start: 'YYYY-MM-DD', count}] oldest first. The year drawn as a mountain range."""
    W, H, base = 300, 88, 76
    c = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            c.set(x, y, dithered(x, y, y / 84, SKY))
    weeks = weeks[-53:]
    peak = max(max(w["count"] for w in weeks), 1)
    step = (W - 12) / max(len(weeks) - 1, 1)
    pts = [(6 + i * step, math.sqrt(w["count"] / peak) * 44) for i, w in enumerate(weeks)]
    rng = random.Random(9)
    mountains(c, rng, [(x, 54 + rng.randint(-5, 5), 0.6) for x in range(10, W, 42)], base, "#B4CEE2", "#A2C0D9")
    for x in range(W):
        i = max(0, min(len(pts) - 2, int((x - 6) / step)))
        (x0, h0), (x1, h1) = pts[i], pts[i + 1]
        k = max(0, min(1, (x - x0) / (x1 - x0)))
        h = 3 + h0 + (h1 - h0) * k
        top = round(base - h)
        for y in range(top, base):
            if h > 24 and y - top < 5 + 2 * math.sin(x * 1.3):
                c.set(x, y, "#FFFFFF" if h1 <= h0 else "#CFE0EE")
            else:
                c.set(x, y, "#7FA3C4" if h1 <= h0 else "#5F86AC")
    c.rect(0, base, W, H - base, "#33695F")
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    marks = [(round(x), int(w["start"][5:7])) for (x, _), w in zip(pts, weeks)]
    marks = [m for i, m in enumerate(marks) if i == 0 or m[1] != marks[i - 1][1]]
    for i, (x, m) in enumerate(marks):
        space = marks[i + 1][0] - x if i + 1 < len(marks) else W - x
        if space > 18:
            c.text(x, base + 3, names[m - 1], "#E9F3EC")
    best = max(range(len(weeks)), key=lambda i: weeks[i]["count"])
    bx, by = round(pts[best][0]), round(base - 3 - pts[best][1])
    c.rect(bx, by - 9, 1, 10, INK)
    room = bx + 8 < W - 3  # near the right edge the flag flies left
    c.rect(bx + 1 if room else bx - 7, by - 9, 7, 4, "#E8502B")
    c.text(8, 7, f"{total} contributions", INK)
    c.text(8, 17, "in the last year", "#3E5C7E")
    tag = f"best week: {weeks[best]['count']}"
    c.text(max(8, min(W - text_width(tag) - 6, bx - text_width(tag) - (4 if room else 11))), max(27, by - 9), tag, INK)
    title = f"{total} GitHub contributions in the last year, drawn as a mountain range with one point per week. The best week had {weeks[best]['count']}."
    return wrap(W, H, c.svg(), title)
