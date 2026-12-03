#!/usr/bin/env python3
"""Render preview sheets (units, terrain, maps) into ../previews for quick visual checks."""
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import CLOUDS, FACTION_DIR, ROOT, TERRAINS, uid  # noqa: E402
from maps import shifted  # noqa: E402
from roster import UNITS  # noqa: E402

OUT = os.path.join(os.path.dirname(ROOT), "previews")
IMG = os.path.join(ROOT, "images")
TEAM = [(255, 40, 40), (40, 90, 255), (40, 200, 60), (255, 200, 0)]


def recolor(img, rgb):
    """Rough team-colour preview: map magenta pixels onto the team colour."""
    img = img.copy()
    px = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = px[x, y]
            if a and r > 50 and g < 0.75 * r and b > 0.3 * r and r > g + 40:
                lum = (r + g + b) / (3 * 200)
                px[x, y] = tuple(min(255, int(c * lum * 1.3)) for c in rgb) + (a,)
    return img


def unit_sheet():
    by_race = {}
    for u in UNITS:
        by_race.setdefault(u["race"], []).append(u)
    cols = max(len(v) for v in by_race.values())
    cell = 150
    W = cols * cell
    H = len(by_race) * (cell + 20)
    sheet = Image.new("RGBA", (W, H), (8, 10, 22, 255))
    d = ImageDraw.Draw(sheet)
    space = Image.open(os.path.join(IMG, "terrain/starnoth/space.png")).resize((144, 144), Image.NEAREST)
    for row, (race, units) in enumerate(by_race.items()):
        for col, u in enumerate(units):
            p = os.path.join(IMG, f"units/{FACTION_DIR[race]}/{uid(u['name'])[3:].lower()}.png")
            img = recolor(Image.open(p).convert("RGBA"), TEAM[row % 4]).resize((144, 144), Image.NEAREST)
            x, y = col * cell, row * (cell + 20)
            sheet.alpha_composite(space, (x + 3, y))
            sheet.alpha_composite(img, (x + 3, y))
            d.text((x + 4, y + 146), f"L{u['level']} {u['name'][:22]}", fill=(220, 220, 240, 255))
    sheet.save(os.path.join(OUT, "units.png"))


def terrain_sheet():
    tiles = []
    for code, tid, name, alias, stem, nvar, *_ in TERRAINS:
        for v in range(nvar):
            suffix = "" if v == 0 else str(v + 1)
            fn = f"{stem}-icon" if code in CLOUDS or code in ("Zy", "Zx") else f"{stem}{suffix}"
            tiles.append((name, Image.open(os.path.join(IMG, f"terrain/starnoth/{fn}.png"))))
    cols = 8
    cell = 160
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * (cell + 16)), (30, 30, 30, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, t) in enumerate(tiles):
        x, y = (i % cols) * cell, (i // cols) * (cell + 16)
        sheet.alpha_composite(t.resize((144, 144), Image.NEAREST), (x + 8, y))
        d.text((x + 8, y + 146), name, fill=(255, 255, 255, 255))
    sheet.save(os.path.join(OUT, "terrain.png"))


def map_previews():
    stems = {code: (stem, nvar) for code, tid, name, alias, stem, nvar, *_ in TERRAINS}
    cache = {}
    rnd = random.Random(1)
    for fn in sorted(os.listdir(os.path.join(ROOT, "maps"))):
        rows = [r.split(",") for r in open(os.path.join(ROOT, "maps", fn)).read().strip().splitlines()]
        h, w = len(rows), len(rows[0])
        img = Image.new("RGBA", (w * 54 + 18, h * 72 + 36), (0, 0, 0, 255))
        d = ImageDraw.Draw(img)
        starts = []
        for y, row in enumerate(rows):
            for x, cell in enumerate(row):
                cell = cell.strip()
                if " " in cell:
                    num, cell = cell.split(" ")
                    starts.append((num, x, y))
                if cell not in stems:
                    continue
                stem, nvar = stems[cell]
                v = rnd.randrange(nvar)
                key = (stem, v)
                if key not in cache:
                    suffix = "" if v == 0 else str(v + 1)
                    cache[key] = Image.open(os.path.join(IMG, f"terrain/starnoth/{stem}{suffix}.png")).convert("RGBA")
                img.alpha_composite(cache[key], (x * 54, y * 72 + (36 if shifted(x) else 0)))
        # soft clouds: one big image per cloud hex, centred on it, spilling into the neighbours
        codes = [[c.strip().split(" ")[-1] for c in row] for row in rows]
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        for y in range(h):
            for x in range(w):
                code = codes[y][x]
                if code in ("Zy", "Zx"):
                    path = "star-glow.png" if code == "Zy" else "blackhole-glow-A01.png"
                    glow = cache.setdefault(code, Image.open(os.path.join(IMG, "terrain/starnoth/" + path)))
                    cx, cy = x * 54 + 36, y * 72 + (36 if shifted(x) else 0) + 36
                    overlay.alpha_composite(glow, (cx - glow.size[0] // 2, cy - glow.size[1] // 2))
                    continue
                if code not in CLOUDS:
                    continue
                stem = CLOUDS[code]
                v = rnd.randrange(stems[code][1])
                key = ("cloud", stem, v)
                if key not in cache:
                    suffix = "" if v == 0 else str(v + 1)
                    cache[key] = Image.open(os.path.join(IMG, f"terrain/starnoth/{stem}-cloud{suffix}.png"))
                blob = cache[key]
                cx, cy = x * 54 + 36, y * 72 + (36 if shifted(x) else 0) + 36
                overlay.alpha_composite(blob, (cx - blob.size[0] // 2, cy - blob.size[1] // 2))
        # warp trails: a segment toward every neighbouring trail, shipyard or planet (as the game draws them)
        from maps import neighbours  # noqa: E402
        segs = {}
        for y in range(h):
            for x in range(w):
                if codes[y][x] != "Zt":
                    continue
                # neighbours() lists them in this order for both column parities
                for dname, (nx, ny) in zip(("n", "s", "nw", "ne", "sw", "se"), neighbours(x, y)):
                    if not (0 <= nx < w and 0 <= ny < h) or codes[ny][nx] not in ("Zt", "Zc", "Zk", "Zv"):
                        continue
                    if dname not in segs:
                        segs[dname] = Image.open(os.path.join(IMG, f"terrain/starnoth/warp-{dname}.png"))
                    img.alpha_composite(segs[dname], (x * 54, y * 72 + (36 if shifted(x) else 0)))
        img.alpha_composite(overlay)
        for num, x, y in starts:
            cx, cy = x * 54 + 36, y * 72 + (36 if shifted(x) else 0) + 36
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(255, 255, 255, 220))
            d.text((cx - 4, cy - 6), num, fill=(0, 0, 0, 255))
        img = img.resize((img.size[0] // 2, img.size[1] // 2), Image.LANCZOS)
        img.save(os.path.join(OUT, fn.replace(".map", ".png")))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    unit_sheet()
    terrain_sheet()
    map_previews()
    print("previews written to", OUT)
