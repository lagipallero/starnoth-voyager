"""LCARS-style interface graphics for the Starnoth theme (panels, buttons, boxes, icons).

Theme panels are tiled by the engine, not stretched, so bars are drawn as
seamless tiles; fixed-size pieces (elbow, minimap frame, buttons) are drawn at
the exact size the theme gives them.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

SS = 4
BLACK = (0, 0, 0, 255)
BG = (6, 7, 12, 255)
ORANGE = (255, 153, 0, 255)
PEACH = (255, 170, 120, 255)
TAN = (255, 204, 153, 255)
LILAC = (204, 153, 204, 255)
PURPLE = (153, 153, 255, 255)
RED = (204, 102, 102, 255)
GOLD = (255, 204, 102, 255)
# the sidebar column, top to bottom within one tile; drawn identically in the minimap frame
COLUMN = [(ORANGE, 46), (PEACH, 22), (LILAC, 58), (TAN, 14), (PURPLE, 34)]
COLUMN_W = 12
GAP = 3


def _ss(size):
    return Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))


def _down(img, size):
    return img.resize(size, Image.LANCZOS)


def pill(d, box, r, fill):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=min(r, (y1 - y0) / 2, (x1 - x0) / 2), fill=fill)


def column(d, x0, y0, y1, offset=0):
    """Segmented LCARS column from y0 to y1 (supersampled coords), pattern phase `offset` (px)."""
    period = sum(h + GAP for _, h in COLUMN)
    y = y0 - (offset % period) * SS
    i = 0
    while y < y1:
        col, h = COLUMN[i % len(COLUMN)]
        top, bot = max(y, y0), min(y + h * SS, y1)
        if bot > top:
            d.rectangle([x0, top, x0 + COLUMN_W * SS - 1, bot - 1], fill=col)
        y += (h + GAP) * SS
        i += 1


def top_tile():
    """Top bar: near-black with an orange LCARS rail along the bottom (tiles horizontally)."""
    img = Image.new("RGBA", (16, 27), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 23, 15, 26], fill=ORANGE)
    return img


def sidebar_tile():
    period = sum(h + GAP for _, h in COLUMN)
    img = Image.new("RGBA", (181 * SS, period * SS), BG)
    column(ImageDraw.Draw(img), 0, 0, period * SS)
    return _down(img, (181, period))


def elbow():
    """The elbow joining the top bar's rail to the sidebar column (64x48; column starts at x=46)."""
    W, H, cx = 64, 48, 46
    img = _ss((W, H))
    d = ImageDraw.Draw(img)
    s = SS
    # horizontal arm: full bar height over the last part of the top bar, rounded outer corner
    d.rounded_rectangle([8 * s, 0, (cx + COLUMN_W) * s, 27 * s + 8 * s], radius=18 * s, fill=ORANGE)
    d.rectangle([8 * s, 0, (cx + COLUMN_W) * s - 18 * s, 27 * s], fill=ORANGE)
    d.rectangle([8 * s, 10 * s, (cx + COLUMN_W) * s, 27 * s], fill=ORANGE)
    # the vertical column continuing down from the elbow
    d.rectangle([cx * s, 18 * s, (cx + COLUMN_W) * s - 1, H * s], fill=ORANGE)
    # concave inner fillet between arm and column
    fr = 9 * s
    d.rectangle([(cx - fr // s) * s, 27 * s, cx * s, 27 * s + fr], fill=ORANGE)
    # clear under the arm, then cut the fillet's curve (transparent, so the map shows through)
    d.rectangle([0, 27 * s + 1, (cx * s) - fr, H * s], fill=(0, 0, 0, 0))
    d.rectangle([(cx * s) - fr, 27 * s + fr, cx * s - 1, H * s], fill=(0, 0, 0, 0))
    d.ellipse([(cx * s) - 2 * fr, 27 * s, cx * s, 27 * s + 2 * fr], fill=(0, 0, 0, 0))
    # the arm's square left end, separated from the rail by a black gap
    d.rectangle([0, 0, 8 * s - 1, 27 * s], fill=(0, 0, 0, 0))
    d.rectangle([4 * s, 23 * s, 6 * s, 27 * s - 1], fill=ORANGE)
    # black gap where the column's first segment begins
    d.rectangle([cx * s, (H - 3) * s, (cx + COLUMN_W) * s, H * s], fill=BG)
    return _down(img, (W, H))


def minimap_frame(h, map_rect):
    """Frame behind the minimap: column on the left, lilac rounded border around the map."""
    W = 181
    img = Image.new("RGBA", (W * SS, h * SS), BG)
    d = ImageDraw.Draw(img)
    column(d, 0, 0, h * SS, offset=6)
    x0, y0, x1, y1 = (v * SS for v in map_rect)
    d.rounded_rectangle([x0 - 3 * SS, y0 - 3 * SS, x1 + 3 * SS, y1 + 3 * SS], radius=8 * SS, outline=LILAC,
                        width=2 * SS)
    # small LCARS caps on the frame
    pill(d, [x1 - 30 * SS, y1 + 5 * SS, x1 + 3 * SS, y1 + 10 * SS], 3 * SS, PEACH)
    pill(d, [x0 - 3 * SS, y1 + 5 * SS, x0 + 18 * SS, y1 + 10 * SS], 3 * SS, ORANGE)
    return _down(img, (W, h))


def box_pieces():
    """9-slice LCARS status box: lilac 2px frame with rounded corners, dark translucent centre."""
    S = 3 * SS
    corner = _ss((3, 3))
    d = ImageDraw.Draw(corner)
    d.ellipse([0, 0, 6 * SS - 1, 6 * SS - 1], outline=LILAC, width=2 * SS)
    tl = _down(corner, (3, 3))
    out = {
        "topleft": tl,
        "topright": tl.transpose(Image.FLIP_LEFT_RIGHT),
        "botleft": tl.transpose(Image.FLIP_TOP_BOTTOM),
        "botright": tl.transpose(Image.ROTATE_180),
    }
    edge = Image.new("RGBA", (8, 3), (0, 0, 0, 0))
    ImageDraw.Draw(edge).rectangle([0, 0, 7, 1], fill=LILAC)
    out["top"] = edge
    out["bottom"] = edge.transpose(Image.FLIP_TOP_BOTTOM)
    out["left"] = edge.rotate(90, expand=True).transpose(Image.FLIP_LEFT_RIGHT).resize((3, 8))
    out["left"] = Image.new("RGBA", (3, 8), (0, 0, 0, 0))
    ImageDraw.Draw(out["left"]).rectangle([0, 0, 1, 7], fill=LILAC)
    out["right"] = out["left"].transpose(Image.FLIP_LEFT_RIGHT)
    out["center"] = Image.new("RGBA", (8, 8), (10, 10, 22, 235))
    del S
    return out


def button(size, fill, cap, round_left=True, round_right=True):
    """LCARS pill button: coloured body with a brighter end cap on the left."""
    W, H = size
    img = _ss(size)
    d = ImageDraw.Draw(img)
    r = H * SS / 2
    d.rounded_rectangle([0, 0, W * SS - 1, H * SS - 1], radius=r, fill=fill)
    if not round_right:
        d.rectangle([W * SS / 2, 0, W * SS - 1, H * SS - 1], fill=fill)
    # end cap and a thin black separator, LCARS style
    capw = max(8, H // 2 + 4) * SS
    d.rounded_rectangle([0, 0, capw + r, H * SS - 1], radius=r, fill=cap)
    d.rectangle([capw, 0, capw + r, H * SS - 1], fill=fill)
    d.rectangle([capw, 0, capw + 1.5 * SS, H * SS - 1], fill=BLACK)
    return _down(img, size)


def square_button(fill, edge):
    img = _ss((25, 25))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([1 * SS, 1 * SS, 24 * SS - 1, 24 * SS - 1], radius=6 * SS, fill=fill, outline=edge,
                        width=SS)
    return _down(img, (25, 25))


def icon_dilithium(size=(16, 16)):
    """A faceted dilithium crystal."""
    W, H = size
    img = _ss(size)
    d = ImageDraw.Draw(img)
    cx = W * SS / 2
    top, bot = 1 * SS, (H - 1) * SS
    w = 5 * SS
    d.polygon([(cx, top), (cx + w, top + 4 * SS), (cx + w * 0.8, bot - 3 * SS), (cx, bot),
               (cx - w * 0.8, bot - 3 * SS), (cx - w, top + 4 * SS)], fill=(200, 90, 210, 255))
    d.polygon([(cx, top), (cx + w, top + 4 * SS), (cx, top + 6 * SS), (cx - w, top + 4 * SS)],
              fill=(250, 190, 255, 255))
    d.polygon([(cx, top + 6 * SS), (cx + w, top + 4 * SS), (cx + w * 0.8, bot - 3 * SS), (cx, bot)],
              fill=(150, 50, 170, 255))
    d.line([(cx, top + 6 * SS), (cx, bot)], fill=(255, 220, 255, 255), width=SS // 2)
    out = _down(img, size)
    glow = out.filter(ImageFilter.GaussianBlur(1.2))
    base = Image.new("RGBA", size, (0, 0, 0, 0))
    base.alpha_composite(glow)
    base.alpha_composite(out)
    return base


def icon_planet(size=(16, 16)):
    img = _ss(size)
    d = ImageDraw.Draw(img)
    c, r = 8 * SS, 5.5 * SS
    d.ellipse([c - r, c - r, c + r, c + r], fill=(80, 140, 220, 255))
    d.ellipse([c - r * 0.2, c - r * 0.9, c + r * 0.9, c + r * 0.3], fill=(110, 180, 110, 255))
    d.pieslice([c - r, c - r, c + r, c + r], 20, 200, fill=(30, 50, 90, 200))
    d.arc([c - r * 1.55, c - r * 0.5, c + r * 1.55, c + r * 0.5], 160, 380, fill=GOLD, width=int(1.2 * SS))
    return _down(img, size)


def icon_ship(size=(16, 16)):
    img = _ss(size)
    d = ImageDraw.Draw(img)
    s = SS
    # a small saucer-and-nacelles silhouette in LCARS gold
    d.ellipse([8 * s, 3 * s, 15 * s, 10 * s], fill=GOLD)
    d.rectangle([4 * s, 6 * s, 10 * s, 7.5 * s], fill=GOLD)
    d.rounded_rectangle([1 * s, 2 * s, 8 * s, 4 * s], radius=s, fill=PEACH)
    d.rounded_rectangle([1 * s, 9 * s, 8 * s, 11 * s], radius=s, fill=PEACH)
    d.line([(5 * s, 4 * s), (7 * s, 6.5 * s)], fill=PEACH, width=s)
    d.line([(5 * s, 9 * s), (7 * s, 7 * s)], fill=PEACH, width=s)
    return _down(img, size)


def icon_flow(up):
    """24x16: crystal with an arrow (income: green up; upkeep: red down)."""
    img = Image.new("RGBA", (24, 16), (0, 0, 0, 0))
    img.alpha_composite(icon_dilithium((14, 16)), (0, 0))
    a = _ss((10, 16))
    d = ImageDraw.Draw(a)
    col = (120, 230, 140, 255) if up else (240, 110, 100, 255)
    s = SS
    if up:
        d.polygon([(5 * s, 2 * s), (9 * s, 7 * s), (1 * s, 7 * s)], fill=col)
        d.rectangle([3.5 * s, 7 * s, 6.5 * s, 13 * s], fill=col)
    else:
        d.polygon([(5 * s, 14 * s), (9 * s, 9 * s), (1 * s, 9 * s)], fill=col)
        d.rectangle([3.5 * s, 3 * s, 6.5 * s, 9 * s], fill=col)
    img.alpha_composite(_down(a, (10, 16)), (14, 0))
    return img


def offmap_tile():
    """Background behind the map edge: deep space black."""
    return Image.new("RGBA", (72, 72), (3, 4, 9, 255))


def build(save):
    """Write every theme image through save(img, path_relative_to_images)."""
    save(top_tile(), "themes/sn/top.png")
    save(sidebar_tile(), "themes/sn/sidebar.png")
    save(elbow(), "themes/sn/elbow.png")
    save(minimap_frame(255, (15, 6, 172, 216)), "themes/sn/minimap.png")
    save(minimap_frame(170, (45, 5, 172, 163)), "themes/sn/minimap-600.png")
    for name, img in box_pieces().items():
        save(img, f"themes/sn/box-{name}.png")
    save(offmap_tile(), "themes/sn/offmap.png")
    save(icon_dilithium(), "themes/sn/dilithium.png")
    save(icon_planet(), "themes/sn/planets.png")
    save(icon_ship(), "themes/sn/ships.png")
    save(icon_flow(False), "themes/sn/upkeep.png")
    save(icon_flow(True), "themes/sn/income.png")
    # buttons: normal / hover (active) / pressed
    states = {
        "": ((150, 85, 20, 255), ORANGE),
        "-active": ((185, 110, 35, 255), TAN),
        "-pressed": ((95, 70, 125, 255), LILAC),
        "-active-pressed": ((120, 90, 150, 255), TAN),
    }
    for suffix, (fill, cap) in states.items():
        save(button((100, 20), fill, cap), f"buttons/sn/menu_H20{suffix}.png")
        save(button((55, 20), fill, cap), f"buttons/sn/menu_small_H20{suffix}.png")
        save(button((108, 22), fill, cap), f"buttons/sn/button_H22{suffix}.png")
    for suffix, (fill, cap) in {"": ((150, 45, 40, 255), RED), "-active": ((185, 65, 55, 255), PEACH),
                                "-pressed": ((110, 35, 35, 255), ORANGE)}.items():
        save(button((160, 44), fill, cap), f"buttons/sn/large{suffix}.png")
    for suffix, (fill, edge) in {"": ((55, 45, 75, 255), LILAC), "-active": ((80, 65, 105, 255), TAN),
                                 "-pressed": ((150, 90, 30, 255), ORANGE),
                                 "-active-pressed": ((180, 110, 40, 255), TAN),
                                 "-touched": ((120, 80, 40, 255), PEACH)}.items():
        save(square_button(fill, edge), f"buttons/sn/square_25{suffix}.png")


def mockup(path, w=1024, h=768):
    """Rough preview of the theme frame (no live widgets), for eyeballing the layout."""
    import os
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Starnoth", "images")
    L = lambda p: Image.open(os.path.join(root, p)).convert("RGBA")  # noqa: E731
    img = Image.new("RGBA", (w, h), (20, 30, 60, 255))
    sx = w - 182
    top = L("themes/sn/top.png")
    for x in range(0, sx, top.size[0]):
        img.alpha_composite(top, (x, 0))
    side = L("themes/sn/sidebar.png")
    for y in range(0, h, side.size[1]):
        img.alpha_composite(side, (sx, y))
    img.alpha_composite(L("themes/sn/minimap.png"), (sx, 6))
    img.alpha_composite(L("themes/sn/elbow.png"), (sx - 46, 0))
    img.alpha_composite(L("buttons/sn/menu_H20.png"), (2, 1))
    img.alpha_composite(L("buttons/sn/menu_H20-active.png"), (104, 1))
    x = 215
    for ic in ("dilithium", "planets", "ships", "upkeep", "income"):
        im = L(f"themes/sn/{ic}.png")
        img.alpha_composite(im, (x, 4))
        x += 85
    img.alpha_composite(L("buttons/sn/large.png"), (sx + 15, h - 50))
    for k in range(6):
        img.alpha_composite(L("buttons/sn/square_25" + ("-pressed" if k in (1, 2) else "") + ".png"),
                            (sx + 16 + k * 26, 6 + 216 + 4))
    # one status box
    b = {n: L(f"themes/sn/box-{n}.png") for n in
         ("topleft", "top", "topright", "left", "center", "right", "botleft", "bottom", "botright")}
    bx, by, bw, bh = sx + 15, 6 + 255, 158, 15
    for xx in range(bx + 3, bx + 3 + bw, 8):
        img.alpha_composite(b["top"], (xx, by))
        img.alpha_composite(b["bottom"], (xx, by + 3 + bh))
        for yy in range(by + 3, by + 3 + bh, 8):
            img.alpha_composite(b["center"], (xx, yy))
    img.alpha_composite(b["topleft"], (bx, by))
    img.alpha_composite(b["topright"], (bx + 3 + bw, by))
    img.alpha_composite(b["botleft"], (bx, by + 3 + bh))
    img.alpha_composite(b["botright"], (bx + 3 + bw, by + 3 + bh))
    for yy in range(by + 3, by + 3 + bh, 8):
        img.alpha_composite(b["left"], (bx, yy))
        img.alpha_composite(b["right"], (bx + 3 + bw, yy))
    img.save(path)


# ---------------------------------------------------------------------------
# Planned-move route: a glowing starmap course line instead of footprints.
# Wesnoth draws two half-hex images per route hex: "-in-<dir>" (entering the hex while
# moving in <dir>, i.e. from the opposite edge) and "-out-<dir>" (leaving toward <dir>).
# Only n/ne/se exist; the engine flips them for the other three directions.
# ---------------------------------------------------------------------------

EDGE_MID = {"n": (36, 0), "ne": (63, 18), "se": (63, 54), "s": (36, 72), "sw": (9, 54), "nw": (9, 18)}
OPPOSITE = {"n": "s", "ne": "sw", "se": "nw"}
COURSE = (90, 190, 255)
COURSE_CORE = (215, 240, 255)


def _segment(d, p0, p1, style, width, fill):
    (x0, y0), (x1, y1) = p0, p1
    length = math.hypot(x1 - x0, y1 - y0)
    if style == "solid":
        d.line([(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)], fill=fill, width=int(width * SS))
        return
    dash, gap = (6, 4) if style == "dash" else (1.6, 3.4)
    t = 0.0
    while t < length:
        a, b = t / length, min(t + dash, length) / length
        if style == "dot":
            cx, cy = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a
            r = width * 0.8 * SS
            d.ellipse([cx * SS - r, cy * SS - r, cx * SS + r, cy * SS + r], fill=fill)
        else:
            d.line([((x0 + (x1 - x0) * a) * SS, (y0 + (y1 - y0) * a) * SS),
                    ((x0 + (x1 - x0) * b) * SS, (y0 + (y1 - y0) * b) * SS)], fill=fill, width=int(width * SS))
        t += dash + gap


def course_segment(sense, direction, style):
    """One half of the route through a hex, as a glowing line between an edge and the centre."""
    edge = EDGE_MID[OPPOSITE[direction]] if sense == "in" else EDGE_MID[direction]
    centre = (36, 36)
    glow = _ss((72, 72))
    core = _ss((72, 72))
    _segment(ImageDraw.Draw(glow), edge, centre, style, 5.5, COURSE + (185,))
    _segment(ImageDraw.Draw(core), edge, centre, style, 2.1, COURSE_CORE + (255,))
    # waypoint marker at the hex centre (drawn in both halves; they overlap exactly)
    d = ImageDraw.Draw(core)
    r = 2.6 * SS
    d.polygon([(36 * SS, 36 * SS - r), (36 * SS + r, 36 * SS), (36 * SS, 36 * SS + r), (36 * SS - r, 36 * SS)],
              outline=COURSE_CORE + (255,), width=SS)
    out = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    out.alpha_composite(_down(glow, (72, 72)).filter(ImageFilter.GaussianBlur(1.6)))
    out.alpha_composite(_down(core, (72, 72)))
    return out


def build_course(save):
    styles = {"normal": "solid", "medium": "dash", "slow": "dot"}
    for speed, style in styles.items():
        for sense in ("in", "out"):
            for direction in ("n", "ne", "se"):
                save(course_segment(sense, direction, style), f"footsteps/foot-{speed}-{sense}-{direction}.png")
