"""The title picture of Ashen Vaults: a vaulted hall lit from its far end, with the logo.

It has the whole screen to itself, so it replaces the 15 wall and floor colours of the
palette with its own (PAL). The braziers use the three flame colours, which the game cycles.
`python3 -I tools/title.py out.png` writes a preview without the text and the characters.
"""
import math

W, H = 320, 256
STONE = [(9, 7, 16), (20, 15, 32), (34, 26, 50), (52, 40, 70), (78, 62, 96), (120, 102, 132), (178, 164, 180)]
EMBER = [(40, 12, 20), (82, 22, 22), (134, 38, 22), (188, 66, 26), (232, 112, 38), (250, 166, 70), (254, 212, 128), (255, 244, 208)]
PAL = STONE + EMBER                         # 15 colours
FLAMES = [(255, 236, 120), (255, 150, 40), (220, 64, 24)]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
VX, VY = 160, 146                           # vanishing point
FLOOR, SPRING, ROOF = 1.0, 0.55, 1.95       # the hall's section: half as wide as 1
FAR = 9.0

def noise(*k):
    n = 0
    for v in k: n = (n * 7919 + int(v) * 104729 + 12345) & 0x7fffffff
    n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
    return ((n ^ (n >> 16)) & 1023) / 1023.0

def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(p + (q - p) * t for p, q in zip(a, b))

# ------------------------------------------------------------------ the hall
def inside(x, y):
    """is (x, y) inside the section? y is up from eye height; a pointed arch on two walls"""
    x = abs(x)
    if x > 1 or y < -FLOOR: return False
    if y <= SPRING: return True
    r = (1 + (ROOF - SPRING) ** 2) / 2      # arc through the wall's top and the point
    return (x + r - 1) ** 2 + (y - SPRING) ** 2 < r * r

def hall(px, py):
    dx, dy = (px + .5 - VX) / 100.0, (VY - py - .5) / 100.0
    lo, hi = 0.0, 40.0
    for _ in range(18):                     # how far this ray gets from the axis
        m = (lo + hi) / 2
        if inside(dx * m, dy * m): lo = m
        else: hi = m
    z = lo
    if z >= FAR:                            # the fire behind the last arch
        d = math.hypot(dx * 1.3, dy + .02) * FAR
        return mix((255, 246, 210), (236, 116, 40), d / 1.7)
    x, y = dx * z, dy * z
    deep = z / FAR
    glow = 0.17 + 0.83 * deep ** 1.2
    if y <= -FLOOR + 1e-3:                  # flagstones, with the light lying along the middle
        u, v = x * 3 + 100, z * 1.6
        row = int(v)
        u += .5 * (row & 1)
        gap = min(u % 1, 1 - u % 1) < .05 * (.5 + z * .3) or v % 1 < .09
        t = glow * (1.15 - .55 * abs(x)) + .10 * math.exp(-(x * 2.2) ** 2)
        t *= .82 + .3 * noise(int(u), row)
        if gap: t *= .45
    else:
        seg = z * 1.15 % 1
        around = y if y < SPRING else SPRING + math.hypot(1 - abs(x), y - SPRING)
        if seg < .24:                       # a rib or pillar: its near face is in shadow
            t = glow * 1.1 * (.5 + 2.6 * seg)
            if around * 4 % 1 < .1: t *= .6
        else:
            v = around * 5 + 50
            row = int(v)
            u = z * 3.2 + .5 * (row & 1)
            t = glow * (.5 + .3 * noise(int(u), row, 7)) * (.55 + .45 * min(1, (seg - .24) * 4))
            if v % 1 < .13 or u % 1 < .07: t *= .6
        t *= 1.05 - .28 * max(0, y)
    cold = mix((9, 7, 16), (92, 74, 112), t * 2.2)
    warm = mix((40, 12, 20), (250, 160, 66), t * 1.05)
    return mix(cold, warm, (deep - .12) * 2.1)

# ------------------------------------------------------------------ the logo
def stem(x, w=9, top=0, bot=40, s=4):       # an upright with wedge serifs
    return [(x - s, top), (x + w + s, top), (x + w, top + 5), (x + w, bot - 5), (x + w + s, bot), (x - s, bot), (x, bot - 5), (x, top + 5)]

LETTERS = {                                 # (width, polygons), 40 high
    'A': (42, [[(17, -3), (24, -3), (38, 35), (43, 40), (24, 40), (28, 35), (17, 6)],
               [(17, -3), (21, 6), (9, 35), (13, 40), (-1, 40), (4, 35)],
               [(11, 23), (28, 23), (30, 28), (9, 28)]]),
    'S': (31, [[(29, 0), (29, 12), (24, 6), (14, 5), (10, 9), (11, 13), (28, 22), (31, 29), (27, 37), (19, 41),
                (8, 40), (1, 41), (1, 27), (7, 34), (15, 36), (20, 32), (19, 28), (4, 20), (0, 12), (4, 4), (12, -1), (22, 1)]]),
    'H': (40, [stem(4), stem(27), [(12, 17), (28, 17), (28, 23), (12, 23)]]),
    'E': (32, [stem(4), [(12, 0), (30, 0), (30, 11), (25, 5), (12, 5)], [(12, 17), (21, 17), (24, 13), (24, 27), (21, 23), (12, 23)],
               [(12, 35), (25, 35), (31, 28), (31, 40), (12, 40)]]),
    'N': (42, [[(0, 0), (13, 0), (34, 30), (38, 40), (31, 40), (6, 9)], stem(4, 5), stem(33, 5, 0, 40)[:4] + [(38, 40), (33, 40), (33, 5)]]),
    'V': (42, [[(-1, 0), (18, 0), (14, 5), (25, 32), (24, 43), (19, 43), (4, 5)], [(28, 0), (43, 0), (38, 5), (24, 43), (21, 36), (33, 5)]]),
    'U': (41, [stem(4)[:4] + [(16, 34), (24, 35), (24, 40), (17, 42), (8, 39), (4, 33), (4, 5)],
               stem(29, 6)[:4] + [(39, 40), (29, 40), (22, 41), (22, 35), (29, 31), (29, 5)]]),
    'L': (31, [stem(4), [(12, 35), (24, 35), (31, 27), (31, 40), (12, 40)]]),
    'T': (37, [stem(14, 9, 0), [(0, 0), (37, 0), (37, 12), (31, 5), (6, 5), (0, 12)]]),
}

def logo(Image, ImageDraw):
    """a mask of the letters, and for each of their pixels the way to the nearest edge"""
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    for word, y in (('ASHEN', 14), ('VAULTS', 63)):
        gap = 4
        x = (W - sum(LETTERS[c][0] + gap for c in word) + gap) // 2
        for c in word:
            for poly in LETTERS[c][1]: d.polygon([(x + a, y + b) for a, b in poly], fill=255)
            x += LETTERS[c][0] + gap
    px = m.load()
    on = [[px[x, y] > 0 for x in range(W)] for y in range(H)]
    near = sorted(((i * i + j * j, i, j) for i in range(-7, 8) for j in range(-7, 8)))
    edge = {}
    for y in range(H):
        for x in range(W):
            if on[y][x]:
                best, sx, sy = None, 0, 0
                for r, i, j in near:
                    if best is not None and r > best: break
                    if 0 <= y + j < H and not on[y + j][x + i]: best = r; sx += i; sy += j
                n = math.hypot(sx, sy) or 1
                edge[x, y] = (math.sqrt(best or 49), sx / n, sy / n)
    flat = {}                               # even out the steps of the slanted edges
    for (x, y), (d, _, _) in edge.items():
        v = [edge[p] for p in ((x + i, y + j) for i in (-1, 0, 1) for j in (-2, -1, 0, 1, 2)) if p in edge]
        sx, sy = sum(e[1] for e in v), sum(e[2] for e in v)
        n = max(1, math.hypot(sx, sy))
        flat[x, y] = d, sx / n, sy / n
    return on, flat

HEAT = [(0, (206, 194, 204)), (.26, (150, 132, 152)), (.44, (224, 150, 104)), (.60, (252, 184, 84)), (.80, (236, 112, 38)), (1, (170, 48, 24))]
def heat(t):                                # ash on top, embers below
    for (a, p), (b, q) in zip(HEAT, HEAT[1:]):
        if t <= b: return mix(p, q, (t - a) / (b - a))
    return HEAT[-1][1]

# ------------------------------------------------------------------ all of it
def brazier(img, cx, foot, flames):
    """img[y][x] = colour or ('i', palette index)"""
    top = foot - 34
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H: img[y][x] = c
    for y in range(top, foot + 1):
        k = y - top
        w = 11 - k if k < 7 else 2 if k < 29 else 2 + (k - 28) * 2
        for x in range(-w, w + 1):
            lit = k < 2 or x == -w + 1
            put(cx + x, y, (0, 0, 0) if abs(x) == w or k == 34 else EMBER[4] if lit else STONE[3] if x < 0 else STONE[2])
    for y in range(26):
        for x in range(-11, 12):
            sway = math.sin(y * .42 + cx) * y * .10
            w = 10.5 * (1 - y / 26.0) ** .8 * (.72 + .28 * math.cos(y * .75 + (x > 0) * 2))
            a = abs(x - sway) / max(.1, w)
            if a < 1: put(cx + x, top - 1 - y, ('i', flames[0 if a + y / 30.0 < .55 else 1 if a + y / 40.0 < .95 else 2]))

def render(first, flames):
    """rows of palette indices; `first` is where PAL is in the palette"""
    from PIL import Image, ImageDraw
    img = [[hall(x, y) for x in range(W)] for y in range(H)]
    for y in range(H):
        for x in range(W):
            c = img[y][x]
            if y < 118:                     # keep it dark behind the logo
                c = mix(c, (12, 8, 18), .6 * min(1, (118 - y) / 26.0))
            for cx in (38, 281):            # firelight
                d = math.hypot(x - cx, (y - 140) * .9)
                if d < 84:              # it brings out the stones
                    k = (1 - d / 84) ** 1.4 * 1.7
                    c = tuple(min(255, v + sum(c) / 3 * f * k) for v, f in zip(c, (1.75, .62, .1)))
            if y > 196: c = mix(c, (9, 7, 16), (y - 196) / 14.0)
            img[y][x] = c
    for cx in (38, 281): brazier(img, cx, 186, flames)
    on, edge = logo(Image, ImageDraw)
    for y in range(H):
        for x in range(W):
            if on[y][x]: continue
            r = min((i * i + j * j for i in range(-3, 4) for j in range(-4, 3)
                     if 0 <= y + j < H and 0 <= x + i < W and on[y + j][x + i]), default=99)
            if r <= 5: img[y][x] = (9, 7, 16)
            elif r <= 14: img[y][x] = mix(img[y][x], (9, 7, 16), .6)
    for (x, y), (d, nx, ny) in edge.items():
        c = heat((y - 12) / 94.0)
        s = nx * -.55 + ny * -.83           # towards the light, up and to the left
        if d < 4.6: c = mix(c, (255, 246, 214), .62 * s) if s > 0 else mix(c, (60, 16, 26), -.66 * s)
        if noise(x // 2, y // 2, 3) > .955: c = mix(c, (40, 12, 20), .45)
        img[y][x] = c
    out, seen = [], {}
    for y in range(H):
        row = []
        for x in range(W):
            c = img[y][x]
            if c[0] == 'i': row.append(c[1]); continue
            k = (BAYER[y & 3][x & 3] - 7.5) / 16 * (12 if (x, y) in edge else min(22, sum(c) * .22))
            q = tuple(int(v + k) >> 1 for v in c)
            if q not in seen:
                seen[q] = min(range(len(PAL)), key=lambda i: sum(f * (2 * a - b) ** 2 for f, a, b in zip((3, 5, 2), q, PAL[i])))
            row.append(first + seen[q])
        out.append(row)
    return out

def pack(data):
    """PackBits"""
    out, i = bytearray(), 0
    while i < len(data):
        n = 1
        while i + n < len(data) and n < 128 and data[i + n] == data[i]: n += 1
        if n > 2: out += bytes((257 - n, data[i])); i += n; continue
        j = i
        while i < len(data) and i - j < 128 and not (i + 2 < len(data) and data[i] == data[i + 1] == data[i + 2]): i += 1
        out += bytes((i - j - 1,)) + data[j:i]
    return bytes(out)

if __name__ == '__main__':
    import sys
    from PIL import Image
    pic = render(0, (15, 16, 17))
    im = Image.new('RGB', (W, H))
    im.putdata([(PAL + FLAMES)[i] for row in pic for i in row])
    im.resize((W * 3, H * 3), Image.NEAREST).save(sys.argv[1])
