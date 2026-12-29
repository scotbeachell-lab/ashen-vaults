"""The walls of Ashen Vaults, painted here: rock, its stone rim, wall faces, arches and doors.

There are four kinds of masonry (STYLE says which theme has which). A set has one tile for
each entry of SET, in that order. The stone and rock colours follow the theme's tint. Tiles of
the background may also use the shadow bank (+64), which gives the stone 8 shades instead of 5.
"""
import math

TS = 16
ASHLAR, SLABS, RUBBLE, BRICK = range(4)
STYLES = 4
#        sandstone crypts mossy   flooded mines   frozen sewers crimson forge  bone    void   temple
STYLE = [ASHLAR, SLABS, RUBBLE, ASHLAR, RUBBLE, SLABS, BRICK, BRICK, SLABS, RUBBLE, SLABS, ASHLAR]

# rock seen from above: which neighbours are open (corners in lower case), as rock_tile() in src/level.c
ROCK = [('ROCK', ''), ('ROCK2', ''), ('ROCK3', ''), ('S', 'S'), ('SW', 'SW'), ('SE', 'SE'), ('E', 'E'), ('W', 'W'),
        ('N', 'N'), ('NW', 'NW'), ('NE', 'NE'), ('NS', 'NS'), ('IN_SE', 'a'), ('IN_SW', 'b'), ('IN_NE', 'c'), ('IN_NW', 'd')]
SET = [n for n, _ in ROCK] + ['FACE', 'FACE2', 'FACE3', 'TORCH', 'GRATE', 'BANNER', 'STATUE',
                              'ARCH_L', 'ARCH_R', 'DDOOR_L', 'DDOOR_R', 'DOOR']

def noise(*k):
    n = 0
    for v in k: n = (n * 7919 + int(v) * 104729 + 12345) & 0x7fffffff
    n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
    return ((n ^ (n >> 16)) & 1023) / 1023.0

def build(style, env, sprite, flames, ui):
    """-> tiles in the order of SET; env and sprite give the index of a colour 0xrrggbb"""
    N, n, m, M, q = [env(c) for c in (0x262b44, 0x52607c, 0x8b9bb4, 0xc0cbdc, 0xe4edf9)]
    STONE = [N + 64, N, m + 64, n, q + 64, m, M, q]
    k, b = env(0x3f2631), env(0x763b36)
    EARTH = [k + 64, b + 64, k, b]
    f, D = env(0xeaa56c), env(0xbd6c4a)
    wk, wb, wB, wo = [sprite(c) for c in (0x3f2631, 0x763b36, 0xbd6c4a, 0xcf8254)]
    iron = [sprite(c) for c in (0x262b44, 0x52607c, 0x8b9bb4, 0xc0cbdc)]

    def stone(v, x=0, y=0):                 # 0..1 -> a shade; a little grain between two shades
        i = v * 8 - .5 + (noise(x, y, 91) - .5) * .2
        return STONE[max(0, min(7, int(round(i))))]

    # -------------------------------------------------------------- blocks
    def block(x, y, x0, y0, w, h, seed):
        """a hewn block with its joint on the right and at the bottom"""
        i, j = x - x0, y - y0
        if i == w - 1 or j == h - 1: return .10
        v = .56 + (noise(seed, 1) - .5) * .15
        if j == 0: v += .20
        elif i == 0: v += .11
        if j == h - 2: v -= .15
        elif i == w - 2: v -= .09
        if (i, j) in ((0, 0), (w - 2, h - 2), (w - 2, 0), (0, h - 2)): v -= .14
        return v + (noise(x, y, seed) - .5) * .06

    def rows(x, y, var, heights, widths):
        y0 = 1
        for r, h in enumerate(heights):
            if y < y0 + h:
                w = widths[(r + (var if style == SLABS else 0)) % len(widths)]
                x0 = w[0]
                for i, ww in enumerate(w[1:]):
                    for shift in (-TS, 0, TS):  # blocks go on in the next tile
                        if x0 <= x + shift < x0 + ww: return block(x + shift, y, x0, y0, ww, h, r * 9 + i + var * 50 + style * 200)
                    x0 += ww
            y0 += h
        return .1

    PTS = [[(1, 3), (6, 2), (12, 3), (4, 7), (9, 7), (15, 8), (1, 12), (7, 12), (12, 12)],
           [(3, 3), (9, 3), (14, 4), (0, 8), (6, 8), (12, 9), (3, 13), (9, 13), (15, 13)],
           [(2, 4), (8, 2), (13, 5), (6, 7), (0, 9), (11, 10), (4, 12), (8, 14), (15, 13)]]
    def rubble(x, y, var):
        # all variants share the stones at the sides, so that they fit together
        pts = [(px, py) for px, py in PTS[var] if 3 <= px <= 12] + [(0, 3), (15.4, 8), (0, 13)]
        near = sorted((math.hypot((x - px - s) * .92, (y - py) * 1.15), i, px + s, py) for i, (px, py) in enumerate(pts) for s in (-TS, 0, TS))
        d, i, px, py = near[0]
        gap = next(e[0] for e in near if e[1] != i) - d
        if gap < 1.0: return .12
        v = .56 + (noise(i, var, 5) - .5) * .16 - ((x - px) * .035 + (y - py) * .068)
        if gap < 2.0: v -= .04 if (x - px) + (y - py) < 0 else .13
        return v + (noise(x, y, 7) - .5) * .08

    def face_v(x, y, var):
        if y == 0: return .02               # under the rim
        if style == ASHLAR: v = rows(x, y, var, (5, 5, 5), ([0, 9, 7], [-4, 8, 8], [2, 7, 9]))
        elif style == SLABS: v = rows(x, y, var, (8, 7), ([0, 16], [-8, 16], [0, 16]))
        elif style == BRICK: v = rows(x, y, var, (4, 4, 4, 3), ([0, 8, 8], [-4, 8, 8]))
        else: v = rubble(x, y, var)
        if style == SLABS and v > .3:       # a chiselled groove around the slab
            j, x0 = (y - 1, 0) if y < 9 else (y - 9, 8)
            if var == 1: x0 = 8 - x0
            i = (x - x0) % 16
            h = 8 if y < 9 else 7
            if 3 <= i <= 11 and j in (2, h - 3) or 2 < j < h - 3 and i in (3, 11): v -= .16
        if y < 3: v -= .17 if y == 1 else .08
        if y == 15: v = min(v, .10)
        return v

    def cracks(p, var):                     # wear and tear on the variants
        if var == 0: return p
        x, y = (4, 3) if var == 1 else (6, 2) if style == SLABS else (12, 5)
        for i in range(7):
            p[y][x] = STONE[1]
            if x + 1 < TS and p[y][x + 1] != STONE[1]: p[y][x + 1] = STONE[5]
            x += -1 if noise(i, var, style, 3) < .35 else 1 if noise(i, var, style, 3) > .6 else 0
            x = max(2, min(13, x)); y += 1
            if y > 13: break
        return p

    def face(var=0):
        return cracks([[stone(face_v(x, y, var), x, y) for x in range(TS)] for y in range(TS)], var)

    # -------------------------------------------------------------- rock from above
    RIM = 6
    def rock(name, opened):
        var = {'ROCK2': 1, 'ROCK3': 2}.get(name, 0)
        p = []
        for y in range(TS):
            row = []
            for x in range(TS):
                side = []                   # distance to each open side
                if 'N' in opened: side.append((y, 'N', x))
                if 'S' in opened: side.append((15 - y, 'S', x))
                if 'W' in opened: side.append((x, 'W', y))
                if 'E' in opened: side.append((15 - x, 'E', y))
                for c, dx, dy, ex, ey in (('a', 15 - x, 15 - y, 'E', 'S'), ('b', x, 15 - y, 'W', 'S'),
                                          ('c', 15 - x, y, 'E', 'N'), ('d', x, y, 'W', 'N')):
                    if c in opened: side.append((dx, ex, y) if dx > dy else (dy, ey, x))
                d, e, along = min(side) if side else (99, '', 0)
                if d < RIM:
                    corner = len(opened) == 2 and opened != 'NS' and all(s[0] < RIM for s in side)
                    joint = (along + (4 if style in (ASHLAR, BRICK) else 9)) % (8 if style in (ASHLAR, BRICK) else 16)
                    v = .67 + (noise(along // 8, e == 'N', e == 'W', style) - .5) * .10
                    if style == RUBBLE: v += (noise(x // 3, y // 3, 4) - .5) * .20
                    if e in 'NW': v += .15 if d == 1 else 0
                    if e in 'SE': v += .10 if d == RIM - 2 else 0
                    if e == 'S' and d == 0: v += .17        # the front edge catches the light
                    elif d == 0: v = .06
                    elif e == 'E' and d == 1: v -= .17
                    if d == RIM - 1: v = .20
                    elif d == RIM - 2 and e in 'NW': v -= .14
                    if joint == 0 and not corner and 0 < d < RIM - 1: v -= .34
                    if joint == 1 and not corner and 0 < d < RIM - 1: v += .08
                    row.append(stone(v + (noise(x, y, 17) - .5) * .04, x, y))
                    continue
                # packed earth and broken stone behind the rim, the same pattern in every tile
                near = sorted((math.hypot(x - px - sx, y - py - sy), i, px + sx, py + sy)
                              for i, (px, py) in enumerate(((2, 3), (8, 1), (13, 5), (5, 8), (10, 10), (1, 13), (7, 14), (14, 14)))
                              for sx in (-16, 0, 16) for sy in (-16, 0, 16))
                g = near[1][0] - near[0][0]
                lit = (x - near[0][2]) + (y - near[0][3])
                c = 0 if g < 1.1 else 2 if lit < -2.5 and g > 1.6 else 1
                if d in (RIM, RIM + 1): c = 0 if d == RIM else min(c, 1)
                if var and near[0][1] == (3 if var == 1 else 4) and g > 1.4 and not side: c = 3 if lit < 0 else 2
                row.append(EARTH[c])
            p.append(row)
        return p

    # -------------------------------------------------------------- things on the wall
    def torch():
        p = face()
        for y in range(16):                 # soot
            for x in range(4, 12):
                if y < 5 and p[y][x] in STONE[4:]: p[y][x] = STONE[3]
        for y, txt in enumerate(("......aa........", ".......aa.......", "......abba......", ".....abaab......", ".....abaabc.....",
                                 ".....cbabbc.....", "......cbbc......", ".....0iIi0......", ".....0wWw0......", "......0wW0......",
                                 "......0ww0......", ".....0iIi0......", "......0ww0......", ".......00.......")):
            for x, ch in enumerate(txt):
                c = {'a': flames[0], 'b': flames[1], 'c': flames[2], '0': iron[0], 'i': iron[1], 'I': iron[2], 'w': wb, 'W': wB}.get(ch)
                if c is not None: p[y][x] = c
        return p

    def grate():
        p = face()
        for y in range(2, 14):
            for x in range(2, 14):
                edge = min(x - 2, 13 - x, y - 2 + (abs(x - 7.5) > 4) * -1, 13 - y)
                if edge < 0: continue
                if edge == 0: v = .80 if y <= 3 or x == 2 else .46
                elif edge == 1 and (y == 3 or x == 3): v = .02
                else: v = .0
                p[y][x] = stone(v)
                if edge >= 1 and x in (5, 8, 11): p[y][x] = iron[1]
                if edge >= 1 and x in (4, 7, 10) and x > 3: p[y][x] = iron[2]
                if edge >= 1 and y == 8: p[y][x] = iron[2] if x % 3 == 1 else iron[1]
        return p

    def banner():
        p = face()
        red, dark, gold = ui['red'], ui['darkred'], ui['yellow']
        for x in range(1, 15): p[1][x] = iron[0]; p[2][x] = wB if 1 < x < 14 else iron[2]
        for y in range(3, 16):
            for x in range(3, 13):
                if y > 12 and abs(x - 7.5) < (y - 12) * 1.6: continue       # swallow tail
                fold = x in (5, 10)
                p[y][x] = dark if x in (3, 12) or y == 3 or fold else red
                if x in (4, 11): p[y][x] = gold if y > 3 else dark
        for x, y in ((7, 5), (8, 5), (6, 7), (9, 7), (7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (6, 9), (9, 9), (7, 10), (8, 10)): p[y][x] = gold
        p[7][7] = p[7][8] = dark
        return p

    def statue():                           # a horned gargoyle, left half
        half = ("........", "..5.....", ".56...33", ".565.355", "..565566", "...56667", "..355555", "..300356",
                "..30r036", "..350056", "...55567", "...33222", "...30707", "...35555", "....3344", ".....111")
        p = face()
        for y, r in enumerate(half):
            for x, ch in enumerate(r):
                if ch == '.': continue
                for X, dim in ((x, 0), (15 - x, 1)):
                    p[y][X] = ui['red'] if ch == 'r' else STONE[max(0, int(ch) - (dim if ch in '567' else 0))]
        for y in range(TS):                 # a dark line around it
            for x in range(TS):
                X = min(x, 15 - x)
                if half[y][X] == '.' and any(0 <= y + j < 16 and 0 <= X + i < 8 and half[y + j][X + i] != '.' for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    p[y][x] = STONE[0]
        return p

    def gateway(shut):
        """the way out, two tiles wide"""
        L = face()
        p = [L[y] + face()[y] for y in range(TS)]
        for y in range(TS):
            for x in range(32):
                dx = x - 15.5
                d = math.hypot(dx, (y - 9) * 1.35) if y < 9 else abs(dx)
                if d < 10:
                    if not shut:            # the floor goes on into the dark
                        p[y][x] = f + 64 if y == 15 else D + 64 if y == 14 or y == 13 and (x + y) & 1 else N + 64
                        continue
                    i = int(abs(dx))
                    c = wk if i == 0 or i % 4 == 3 else wB if i % 4 == 0 else wb
                    if y in (5, 12): c = iron[2] if i % 4 == 1 else iron[1]
                    if y in (6, 13): c = iron[0]
                    if i in (2, 3) and y in (8, 9, 10) and not (i == 3 and y == 9): c = iron[3] if y == 8 else iron[2]
                    if d > 8.8: c = wk
                    p[y][x] = c
                elif d < 14:                # arch stones
                    a = math.degrees(math.atan2(9 - y, dx)) if y < 9 else 0
                    v = .72 - (.10 if dx > 0 else 0)
                    if y < 9 and (a + 11) % 22.5 < 5 or y in (9, 13): v = .26
                    elif d < 11: v = .92 if dx < 0 or y < 3 else .52
                    elif d > 13: v = .14
                    if y == 15: v = .1
                    p[y][x] = stone(v, x, y)
        return [[r[:16] for r in p], [r[16:] for r in p]]

    def door():                             # a barred gate that closes the other ways out
        p = [[None] * TS for _ in range(TS)]
        for y in range(TS):
            for x in range(TS):
                i = min(x, 15 - x)
                c = wk if x % 4 == 0 else wB if x % 4 == 1 else wb
                if noise(x // 2, y // 3, 8) > .86 and c == wb: c = wk
                if y in (3, 11): c = iron[2]
                if y in (4, 12): c = iron[1]
                if y in (5, 13): c = iron[0]
                if y in (3, 11) and x % 4 == 2: c = iron[3]
                if i == 0 or y in (0, 15): c = iron[0]
                elif i == 1 or y == 1: c = iron[2] if x < 8 else iron[1]
                p[y][x] = c
        return p

    open_, shut = gateway(False), gateway(True)
    return [rock(*r) for r in ROCK] + [face(0), face(1), face(2), torch(), grate(), banner(), statue()] + open_ + shut + [door()]
