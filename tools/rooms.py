"""Things that make rooms play differently: pits and pools, bridges, spikes, powder kegs, shrines.

Order of the tiles (the same as TL_PIT ... in src/game.h):
    0-15   pit, 16-31 pool; the number is the sum of the sides that have a bank:
           1 north, 2 west, 4 east, 8 south
    32,33  bridge you cross left-right, up-down
    34-36  spikes: in the floor, just showing, out
    37     powder keg
    38,39  healing font: full, dry
    40,41  blood altar: ready, used
Banks and cliffs follow the theme's tint; the liquid has the theme's scenery colours, which
move in the themes where scenery.SCENE says so.
"""
from walls import noise

TS = 16
FONT = """
................
................
...kkkkkkkkkk...
..kllllllllllk..
.klCcccWccccClk.
.klcccccccWcclk.
.klCccWcccccClk.
.ksllllllllllsk.
..kSSSSSSSSSSk..
...kssssssssk...
.....kSSSSk.....
.....kSlSsk.....
.....kSSSsk.....
....kSlSSSsk....
...kSSSSSSssk...
...kkkkkkkkkk...
"""
ALTAR = """
................
................
..kkkkkkkkkkkk..
.kSllllllllllSk.
.kSlRRllllRRlSk.
.kSllRRRRRRllSk.
.kSlllRYYRlllSk.
.kSllRRRRRRllSk.
.kSSSSSSSSSSSSk.
.kkkkkkkkkkkkkk.
..kssRssssRssk..
..kssRssssRssk..
..ksssssssRssk..
..kssssssssssk..
.kSSSSSSSSSSSSk.
.kkkkkkkkkkkkkk.
"""

def build(tiles, env, sprite, scene, darkred):
    """-> the tiles in the order above; env and sprite give the index of a colour 0xrrggbb"""
    F, f, d, D = env(0xfec99c), env(0xeaa56c), env(0xcf8254), env(0xbd6c4a)
    N, n, m = env(0x262b44), env(0x52607c), env(0x8b9bb4)
    dark = env(0x3f2631)
    S = {'k': sprite(0x262b44), 's': sprite(0x52607c), 'S': sprite(0x8b9bb4), 'l': sprite(0xc0cbdc),
         'W': sprite(0xffffff), 'R': sprite(0xe84537), 'Y': sprite(0xfee761), 'C': sprite(0x0099db),
         'c': sprite(0x75e3ff)}
    wk, wb, wB, wo, wO = [sprite(c) for c in (0x3f2631, 0x763b36, 0xbd6c4a, 0xcf8254, 0xeaa56c)]

    def bank(p, sides, water):
        """the edge of the floor around a hole; the north side shows the cliff below it"""
        west, east = 2 if sides & 2 else 0, 2 if sides & 4 else 0
        for i in range(TS):
            if sides & 8: p[14][i], p[15][i] = D, F
        for y in range(TS):
            if sides & 2: p[y][0], p[y][1] = d, D
            if sides & 4: p[y][14], p[y][15] = D, d
        if sides & 1:
            deep = 3 if water else 7
            for x in range(TS):
                p[0][x] = d
                p[1][x] = D
                for y in range(2, 2 + deep):
                    if x < west or x >= TS - east: continue
                    joint = (x + (y // 3) * 4) % 8 == 0 or y % 3 == 1
                    v = n if y < 5 else N
                    p[y][x] = (dark if water else N + 64) if joint else v + (64 if y > 6 else 0)
        return p

    def pit(sides):
        p = [[0] * TS for _ in range(TS)]
        for y in range(TS):
            for x in range(TS):
                if noise(x, y, 5) > .985: p[y][x] = N + 64
        return bank(p, sides, False)

    def pool(sides):
        p = [[scene[1]] * TS for _ in range(TS)]
        for y0, x0, w, c in ((2, 1, 5, 2), (5, 9, 6, 3), (8, 3, 4, 2), (10, 11, 4, 2), (12, 1, 6, 3), (14, 8, 5, 2)):
            for i in range(w):
                p[(y0 + (1 if i in (0, w - 1) else 0)) % TS][(x0 + i) % TS] = scene[c]
        for i in range(TS):                      # darker along the banks
            if sides & 8: p[13][i] = scene[0]
            if sides & 2: p[i][2] = scene[0]
            if sides & 4: p[i][13] = scene[0]
            if sides & 1: p[5][i] = p[6][i] = scene[0]
        return bank(p, sides, True)

    def bridge(across):
        p = [[wo] * TS for _ in range(TS)]
        for a in range(TS):                      # a: along the way you walk, b: across it
            for b in range(TS):
                board = a // 4
                c = wk if a % 4 == 3 else wO if a % 4 == 0 else wo if noise(board, b // 5, 3) > .3 else wB
                if a % 4 != 3 and b in (2, 13): c = wb           # nails
                if across: p[b][a] = c
                else: p[a][b] = c
        return p

    def spikes(state):
        p = [list(r) for r in tiles[48]]
        for cy in (4, 11):
            for cx in (3, 8, 13):
                for x in range(cx - 2, cx + 2): p[cy + 1][x] = dark
                for x in range(cx - 1, cx + 1): p[cy][x] = p[cy + 2][x] = dark
                if state == 1:
                    p[cy][cx - 1], p[cy + 1][cx - 1], p[cy + 1][cx] = S['W'], S['l'], S['S']
                elif state == 2:
                    for y in range(cy - 4, cy + 2):
                        wide = y > cy - 2
                        p[y][cx - 1], p[y][cx] = S['W'] if y < cy else S['l'], S['S']
                        if wide: p[y][cx - 2], p[y][cx + 1] = S['l'], S['s']
                        else: p[y][cx + 1] = S['k']
        return p

    def keg():
        p = tiles[82]
        wood = {}                                # painted red all over
        for r in p:
            for c in r:
                if c in (wB, wo, wO): wood[c] = S['R']
                elif c in (S['l'], S['S']): wood[c] = darkred             # hoops
        p = [[wood.get(c, c) for c in r] for r in p]
        for x, y in ((7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (7, 10), (8, 10)): p[y][x] = S['Y']
        for x, y, c in ((8, 1, wk), (9, 0, S['Y'])): p[y][x] = c             # the fuse
        return p

    def pic(rows, swap={}):
        return [[None if c == '.' else S[swap.get(c, c)] for c in r] for r in rows.strip().split('\n')]

    out = [pit(i) for i in range(16)] + [pool(i) for i in range(16)]
    out += [bridge(True), bridge(False)] + [spikes(i) for i in range(3)] + [keg()]
    out += [pic(FONT), pic(FONT, {'C': 's', 'c': 's', 'W': 'S'})]
    out += [pic(ALTAR), pic(ALTAR, {'R': 's', 'Y': 's'})]
    return out
