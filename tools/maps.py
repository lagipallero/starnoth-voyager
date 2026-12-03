"""Symmetric map generator for Starnoth multiplayer maps.

Each map is built on a grid that includes the 1-hex border. Every placement is
mirrored by a 180-degree rotation, which keeps hex geometry exact when the full
width is even, so both halves of the map are identical for fairness.
"""
import random

BORDER = "_off^_usr"
SPACE, NEBULA, ASTEROID, DENSE, ION, PLASMA, DUST = "Zs", "Zn", "Za", "Zd", "Zi", "Zp", "Zg"
PLANET, BASE, KEEP, BLACKHOLE, STAR = "Zv", "Zc", "Zk", "Zx", "Zy"


# Wesnoth shifts odd *internal* columns down half a hex. The map file has a
# 1-hex border, so internal x = file x - 1: even file columns are the shifted ones.
def shifted(x):
    return x % 2 == 0


def to_cube(x, y):
    q = x
    r = y - (x + (1 if shifted(x) else 0)) // 2
    return q, r, -q - r


def hex_dist(a, b):
    aq, ar, as_ = to_cube(*a)
    bq, br, bs = to_cube(*b)
    return max(abs(aq - bq), abs(ar - br), abs(as_ - bs))


def neighbours(x, y):
    if shifted(x):
        offs = [(0, -1), (0, 1), (-1, 0), (1, 0), (-1, 1), (1, 1)]
    else:
        offs = [(0, -1), (0, 1), (-1, -1), (1, -1), (-1, 0), (1, 0)]
    return [(x + dx, y + dy) for dx, dy in offs]


class Map:
    def __init__(self, w, h, seed):
        assert w % 2 == 0, "full width must be even for exact 180-degree symmetry"
        self.w, self.h = w, h
        self.g = [[SPACE] * w for _ in range(h)]
        self.starts = {}
        self.rnd = random.Random(seed)

    def inside(self, x, y):
        return 1 <= x < self.w - 1 and 1 <= y < self.h - 1

    def mirror(self, x, y):
        return self.w - 1 - x, self.h - 1 - y

    def set(self, x, y, t, sym=True):
        if self.inside(x, y):
            self.g[y][x] = t
        if sym:
            mx, my = self.mirror(x, y)
            if self.inside(mx, my):
                self.g[my][mx] = t

    def get(self, x, y):
        return self.g[y][x]

    def blob(self, cx, cy, r, t, density=0.8, protect=(PLANET, BASE, KEEP)):
        for y in range(self.h):
            for x in range(self.w):
                d = hex_dist((x, y), (cx, cy))
                if d <= r and self.rnd.random() < density * (1.0 if d < r else 0.55):
                    if self.inside(x, y) and self.get(x, y) not in protect:
                        self.set(x, y, t)

    def keep(self, player, x, y, castles):
        self.set(x, y, KEEP)
        self.starts[player] = (x, y)
        for cx, cy in castles:
            self.set(cx, cy, BASE)

    def mirrored_start(self, player, of):
        x, y = self.starts[of]
        self.starts[player] = self.mirror(x, y)

    def village(self, x, y):
        self.set(x, y, PLANET)

    def render(self):
        rows = []
        pos = {v: k for k, v in self.starts.items()}
        for y in range(self.h):
            row = []
            for x in range(self.w):
                if not self.inside(x, y):
                    row.append(BORDER)
                elif (x, y) in pos:
                    row.append(f"{pos[(x, y)]} {self.g[y][x]}")
                else:
                    row.append(self.g[y][x])
            rows.append(", ".join(row))
        return "\n".join(rows) + "\n"


def castle_ring(x, y, n=5):
    return neighbours(x, y)[:n]


def neutral_zone():
    m = Map(28, 24, seed=1701)
    # The Neutral Zone: a band of nebulae and ion storms through the middle.
    for cx, cy, r, t in [(14, 12, 3, NEBULA), (10, 13, 2, ION), (17, 9, 2, NEBULA), (8, 9, 2, NEBULA),
                         (6, 17, 2, ASTEROID), (12, 5, 2, ASTEROID), (20, 4, 1, DENSE), (4, 4, 1, DENSE),
                         (9, 20, 1, PLASMA), (16, 16, 1, DUST)]:
        m.blob(cx, cy, r, t)
    m.set(13, 11, BLACKHOLE)
    m.keep(1, 4, 12, castle_ring(4, 12, 5))
    m.mirrored_start(2, 1)
    for v in [(3, 8), (7, 5), (3, 17), (8, 14), (11, 9), (11, 18), (6, 21), (15, 3), (12, 13)]:
        m.village(*v)
    return m


def badlands():
    m = Map(30, 22, seed=2369)
    # The Badlands: plasma storms everywhere, a few safe corridors.
    for cx, cy, r, t in [(15, 11, 3, PLASMA), (9, 6, 2, PLASMA), (11, 15, 2, PLASMA), (5, 17, 2, ION),
                         (18, 5, 2, ION), (7, 11, 1, DUST), (13, 3, 1, ASTEROID), (4, 3, 2, NEBULA),
                         (20, 15, 1, DENSE), (12, 10, 1, NEBULA)]:
        m.blob(cx, cy, r, t)
    m.set(15, 10, STAR)
    m.keep(1, 3, 10, castle_ring(3, 10, 5))
    m.mirrored_start(2, 1)
    for v in [(2, 5), (6, 3), (3, 15), (7, 18), (8, 9), (10, 13), (12, 6), (14, 16), (17, 2), (12, 19)]:
        m.village(*v)
    return m


def wolf_359():
    m = Map(22, 18, seed=359)
    # Wolf 359: a small, cramped graveyard of wrecked ships around a dim red star.
    for cx, cy, r, t in [(11, 9, 2, ASTEROID), (6, 5, 1, DENSE), (7, 12, 2, ASTEROID), (13, 4, 1, NEBULA),
                         (4, 15, 1, ION), (15, 13, 1, NEBULA)]:
        m.blob(cx, cy, r, t, density=0.7)
    m.set(10, 8, STAR)
    m.keep(1, 3, 8, castle_ring(3, 8, 4))
    m.mirrored_start(2, 1)
    for v in [(2, 3), (6, 2), (3, 13), (7, 9), (9, 14), (12, 11), (9, 4)]:
        m.village(*v)
    return m


def alpha_quadrant():
    m = Map(40, 38, seed=74656)
    # Four corners; for 2v2 the natural teams are 1+2 (west) and 3+4 (east).
    for cx, cy, r, t in [(20, 19, 3, NEBULA), (14, 10, 3, ASTEROID), (25, 7, 2, ION), (10, 26, 2, PLASMA),
                         (16, 21, 2, DUST), (6, 18, 2, NEBULA), (30, 15, 2, NEBULA), (19, 30, 2, DENSE),
                         (8, 8, 1, DENSE), (26, 25, 2, ASTEROID), (13, 33, 2, ION), (33, 4, 2, ASTEROID)]:
        m.blob(cx, cy, r, t)
    m.set(19, 18, BLACKHOLE)
    m.set(11, 16, STAR)
    m.keep(1, 5, 6, castle_ring(5, 6, 5))
    m.keep(2, 5, 31, castle_ring(5, 31, 5))
    m.mirrored_start(3, 1)
    m.mirrored_start(4, 2)
    for v in [(3, 3), (10, 4), (4, 11), (9, 13), (15, 5), (21, 3), (3, 34), (10, 33), (4, 25), (9, 22),
              (15, 28), (14, 16), (21, 12), (24, 21), (18, 24), (28, 10), (2, 18), (21, 35)]:
        m.village(*v)
    return m


MAPS = {
    "2p_Neutral_Zone": (neutral_zone, "2p — The Neutral Zone",
                        "A tense border region of nebulae and ion storms. Cloaked ships thrive here."),
    "2p_Badlands": (badlands, "2p — The Badlands",
                    "Plasma storms swirl around a blazing star. Navigate carefully or burn."),
    "2p_Wolf_359": (wolf_359, "2p — Wolf 359",
                    "A small, brutal map around a dim star, littered with the debris of a lost fleet."),
    "4p_Alpha_Quadrant": (alpha_quadrant, "4p — Alpha Quadrant",
                          "A four-way war across the quadrant, free-for-all by default. For 2v2, put sides 1 and 2 on one team "
                          "(west) and sides 3 and 4 on the other (east)."),
}
