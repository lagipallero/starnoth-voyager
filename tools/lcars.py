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
BLUE = (102, 136, 204, 255)
# the sidebar column, top to bottom within one tile; drawn identically in the minimap frame.
# A long, irregular pattern so the repeat is hard to spot.
# Muted palette: one frame orange plus two quiet accents.
FRAME = (204, 112, 20, 255)
SAND = (178, 146, 110, 255)
DUSK = (120, 104, 132, 255)
# The sidebar column, as (y0, y1, colour) in screen pixels from the top of the sidebar. The tile is taller
# than any screen, so the pattern never repeats. It is frame orange where it meets the minimap frame above
# (which ends at y 255, or 182 in the small layouts) and the bottom elbow below (always lower than y 560),
# so those joins need no gap; the two accents sit in between, separated by gaps because their colours differ.
COLUMN_SEGS = [(0, 330, FRAME), (333, 367, SAND), (370, 430, DUSK), (433, 2400, FRAME)]
COLUMN_H = 2400
# The top frame (rail, MENU/ACTIONS tabs, top-right elbow, minimap header) is one colour: a deeper
# orange, so the engine's pale button text stays readable on the tabs.
MENU_TAB = ACTIONS_TAB = FRAME
# The top bar's rail: one segment under each readout (the theme's fixed x ranges: turn, dilithium, planets,
# ships, upkeep, income, battery, clock), then a long bar with a few breaks. The tile is wide enough for any
# screen, so the pattern never repeats.
RAIL_SEGS = [(2, 2560, FRAME)]  # one continuous bar under the whole top bar
RAIL_Y, RAIL_H = 21, 6
TOP_W = 2560
SIDE_W = 182  # the sidebar's width in every layout (1024 - 842)
COLUMN_W = 12
GAP = 3


def _ss(size):
    return Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))


def _down(img, size):
    # box filter: an exact average of the supersampled pixels, so flat LCARS shapes get clean edges
    # (Lanczos rings at hard edges, leaving faint dark seams where pieces meet)
    return img.resize(size, Image.BOX)


def pill(d, box, r, fill):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=min(r, (y1 - y0) / 2, (x1 - x0) / 2), fill=fill)


def column(d, x0, y0, y1):
    """The LCARS column from y0 to y1 (supersampled coords, measured from the top of the sidebar)."""
    for top, bot, col in COLUMN_SEGS:
        top, bot = max(top * SS, y0), min(bot * SS, y1)
        if bot > top:
            d.rectangle([x0, top, x0 + COLUMN_W * SS - 1, bot - 1], fill=col)


def top_tile():
    """Top bar: near-black with a segmented LCARS rail along the bottom (tiles horizontally)."""
    img = Image.new("RGBA", (TOP_W * SS, 27 * SS), BG)
    d = ImageDraw.Draw(img)
    for i, (x0, x1, col) in enumerate(RAIL_SEGS):
        box = [x0 * SS, RAIL_Y * SS, x1 * SS - 1, (RAIL_Y + RAIL_H) * SS - 1]
        if i == 0:  # the rail starts under the MENU tab: round its outer bottom corner
            d.rounded_rectangle(box, radius=RAIL_H * SS, fill=col, corners=(False, False, False, True))
        else:
            d.rectangle(box, fill=col)
    return _down(img, (TOP_W, 27))


def sidebar_tile():
    img = Image.new("RGBA", (SIDE_W * SS, COLUMN_H * SS), BG)
    column(ImageDraw.Draw(img), 0, 0, COLUMN_H * SS)
    return _down(img, (SIDE_W, COLUMN_H))


def elbow():
    """The elbow joining the top bar's rail to the sidebar column (64x48; column starts at x=46).
    A tall block rises out of the rail and turns down into the column, with rounded inner corners on
    both sides: where the rail meets the block, and where the block meets the column."""
    W, H, cx = 64, 48, 46
    img = _ss((W, H))
    d = ImageDraw.Draw(img)
    s = SS
    x0, x1 = 16 * s, (cx + COLUMN_W) * s  # the block spans x0..x1; the top bar's rail runs into it from the left
    clear = (0, 0, 0, 0)
    d.rectangle([x0, 0, x1 - 1, 27 * s], fill=FRAME)  # flat top: it runs into the minimap's header bar
    # rounded outer corner where the block's left side meets the top of the screen
    tr = 8 * s
    d.rectangle([x0, 0, x0 + tr, tr], fill=BG)
    d.ellipse([x0, 0, x0 + 2 * tr, 2 * tr], fill=FRAME)
    d.rectangle([cx * s, 0, x1 - 1, H * s], fill=FRAME)  # the column continuing down
    # rounded corner where the rail's top edge meets the block (drawn over the top bar's black)
    r = 10 * s
    rail_top = RAIL_Y * s
    d.rectangle([x0 - r, rail_top - r, x0, rail_top], fill=FRAME)
    d.ellipse([x0 - 2 * r, rail_top - 2 * r, x0, rail_top], fill=BG)
    d.rectangle([0, rail_top, x0, 27 * s], fill=FRAME)  # the rail itself, so the curve meets it seamlessly
    # rounded corner where the block's bottom meets the column (cut out, so the map shows through)
    fr = 12 * s
    d.rectangle([cx * s - fr, 27 * s, cx * s, 27 * s + fr], fill=FRAME)
    d.rectangle([0, 27 * s + 1, cx * s - fr, H * s], fill=clear)
    d.rectangle([cx * s - fr, 27 * s + fr, cx * s - 1, H * s], fill=clear)
    d.ellipse([cx * s - 2 * fr, 27 * s, cx * s, 27 * s + 2 * fr], fill=clear)
    d.rectangle([0, 27 * s + 1, x0 - 1, H * s], fill=clear)
    d.rectangle([0, 0, x0 - r - 1, rail_top - 1], fill=clear)
    return _down(img, (W, H))


HEADER_H = 13  # height of the labelled bar above the minimap


RIGHT_W = 5  # the frame's bar down the right screen edge


def minimap_frame(h, map_rect, foot):
    """Frame behind the minimap: the column, a labelled header bar, a bar down the right screen edge and a
    footer bar below the map buttons form one closed LCARS frame. Its outer corners at the screen edge
    are rounded, and so are its inner corners. `foot` = (y0, y1) of the footer bar."""
    W = SIDE_W
    s = SS
    img = Image.new("RGBA", (W * s, h * s), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, COLUMN_W * s - 1, h * s], fill=BG)
    # solid frame with rounded outer corners on the right, then the hole for the map and its buttons
    d.rounded_rectangle([0, 0, W * s - 1, foot[1] * s - 1], radius=12 * s, fill=FRAME,
                        corners=(False, True, True, False))
    d.rounded_rectangle([COLUMN_W * s, HEADER_H * s, (W - RIGHT_W) * s - 1, foot[0] * s - 1], radius=6 * s,
                        fill=BG)
    d.rectangle([0, 0, COLUMN_W * s - 1, h * s - 1], fill=FRAME)  # the column runs on into the sidebar's, no gap
    # thin frame around the map itself
    x0, y0, x1, y1 = (v * s for v in map_rect)
    d.rectangle([x0 - 1 * s, y0 - 1 * s, x1, y1], outline=(70, 64, 78, 255), width=s)
    return _down(img, (W, h))


def bottom_elbow():
    """The column curving into a bar along the bottom of the sidebar, closing the LCARS frame."""
    W, H = SIDE_W, 40
    s = SS
    img = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bar, col, cw = 7, FRAME, COLUMN_W * s
    d.rectangle([0, 0, cw - 1, H * s], fill=BG)  # hide the tiled column behind this piece
    # column coming down into a rounded outer corner, a concave fillet, then the bar with a rounded cap
    d.rounded_rectangle([0, 0, cw + 10 * s, H * s - 1], radius=10 * s, fill=col)
    d.rectangle([0, 0, cw + 10 * s, (H - 12) * s], fill=col)
    d.rectangle([cw, 0, cw + 10 * s, (H - bar) * s - 1], fill=(0, 0, 0, 0))
    r = 6 * s
    d.rectangle([cw, (H - bar) * s - r, cw + r, (H - bar) * s], fill=col)
    d.ellipse([cw, (H - bar) * s - 2 * r, cw + 2 * r, (H - bar) * s], fill=(0, 0, 0, 0))
    pill(d, [cw + 4 * s, (H - bar) * s, (W - 1) * s, H * s - 1], bar * s / 2, col)
    d.rectangle([cw + 4 * s, (H - bar) * s, (W - 20) * s, H * s - 1], fill=col)
    return _down(img, (W, H))


def box_pieces():
    """9-slice LCARS readout box: a solid peach bar down the left side (rounded at its ends), a faint
    lilac rule along the top and bottom, and a dark centre."""
    dim = (120, 112, 128, 120)
    centre = (12, 12, 24, 240)
    out = {}
    cap = _ss((3, 3))
    d = ImageDraw.Draw(cap)
    d.rectangle([0, 0, 3 * SS, 3 * SS], fill=centre)
    d.pieslice([0, 0, 6 * SS - 1, 6 * SS - 1], 180, 270, fill=SAND)
    out["topleft"] = _down(cap, (3, 3))
    out["botleft"] = out["topleft"].transpose(Image.FLIP_TOP_BOTTOM)
    out["left"] = Image.new("RGBA", (3, 8), SAND)
    top = Image.new("RGBA", (8, 3), centre)
    ImageDraw.Draw(top).line([(0, 0), (7, 0)], fill=dim)
    out["top"] = top
    out["bottom"] = top.transpose(Image.FLIP_TOP_BOTTOM)
    right = Image.new("RGBA", (3, 8), centre)
    ImageDraw.Draw(right).line([(2, 0), (2, 7)], fill=dim)
    out["right"] = right
    tr = Image.new("RGBA", (3, 3), centre)
    ImageDraw.Draw(tr).line([(0, 0), (1, 0), (2, 1), (2, 2)], fill=dim)
    out["topright"] = tr
    out["botright"] = tr.transpose(Image.FLIP_TOP_BOTTOM)
    out["center"] = Image.new("RGBA", (8, 8), centre)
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


def _ui_font(size):
    """Wesnoth's own UI font (Lato) when it can be found, so the tab labels match the rest of the interface."""
    import glob
    import os
    from PIL import ImageFont
    pats = ["~/Library/Application Support/Steam/steamapps/common/wesnoth/**/fonts/Lato-Regular.ttf",
            "~/.steam/steam/steamapps/common/wesnoth/**/fonts/Lato-Regular.ttf",
            "/Applications/**/fonts/Lato-Regular.ttf", "/usr/share/wesnoth/fonts/Lato-Regular.ttf",
            "/usr/share/fonts/**/Lato-Regular.ttf"]
    for pat in pats:
        hits = glob.glob(os.path.expanduser(pat), recursive=True)
        if hits:
            return ImageFont.truetype(hits[0], size)
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def tab(size, fill, label):
    """A top-bar menu button drawn as an LCARS tab: rounded top corners, a square bottom that sits on the
    rail, and its label in white (the engine cannot colour menu button text, so it is drawn in)."""
    W, H = size
    s = SS
    img = _ss(size)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W * s - 1, H * s - 1], radius=7 * s, fill=fill, corners=(True, True, False, False))
    font = _ui_font(13 * s if W > 60 else 11 * s)
    tw = d.textlength(label, font=font)
    box = d.textbbox((0, 0), label, font=font)
    d.text(((W * s - tw) / 2, (H * s - (box[3] - box[1])) / 2 - box[1]), label, font=font, fill=(255, 255, 255, 255))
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
    save(minimap_frame(255, (19, 20, 173, 216), foot=(248, 254)), "themes/sn/minimap.png")
    save(minimap_frame(182, (45, 16, 172, 163), foot=(176, 182)), "themes/sn/minimap-600.png")
    save(bottom_elbow(), "themes/sn/elbow-bottom.png")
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
        "": ((150, 85, 20, 255), FRAME),
        "-active": ((175, 100, 25, 255), SAND),
        "-pressed": ((100, 88, 110, 255), DUSK),
        "-active-pressed": ((120, 104, 130, 255), SAND),
    }
    for suffix, (fill, cap) in states.items():
        save(button((108, 22), fill, cap), f"buttons/sn/button_H22{suffix}.png")
    # MENU and ACTIONS: tabs in the frame colour with white labels; lighter on hover, darker when open
    tab_states = {"": 1.0, "-active": 1.18, "-pressed": 0.78, "-active-pressed": 0.9}
    for name, base, label in (("menu", MENU_TAB, "MENU"), ("menu2", ACTIONS_TAB, "ACTIONS")):
        for suffix, k in tab_states.items():
            fill = tuple(min(255, int(c * k)) for c in base[:3]) + (255,)
            save(tab((100, 20), fill, label), f"buttons/sn/{name}_H20{suffix}.png")
            save(tab((55, 20), fill, label), f"buttons/sn/{name}_small_H20{suffix}.png")
    for suffix, (fill, cap) in {"": ((150, 64, 30, 255), (196, 100, 44, 255)),
                                "-active": ((176, 80, 38, 255), SAND),
                                "-pressed": ((110, 50, 26, 255), FRAME)}.items():
        save(button((160, 44), fill, cap), f"buttons/sn/large{suffix}.png")
    for suffix, (fill, edge) in {"": ((40, 38, 46, 255), (96, 88, 104, 255)), "-active": ((58, 54, 66, 255), SAND),
                                 "-pressed": ((132, 74, 18, 255), FRAME),
                                 "-active-pressed": ((156, 88, 22, 255), SAND),
                                 "-touched": ((100, 64, 28, 255), SAND)}.items():
        save(square_button(fill, edge), f"buttons/sn/square_25{suffix}.png")


def mockup(path, map_png=None, w=1024, h=768):
    """Approximate in-game screenshot of the 1024x768 layout: theme images at their theme positions,
    a map picture behind them and placeholder text where the engine draws its reports."""
    import os
    from PIL import ImageFont
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Starnoth", "images")
    L = lambda p: Image.open(os.path.join(root, p)).convert("RGBA")  # noqa: E731

    def font(size):
        for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if os.path.exists(f):
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()

    img = Image.new("RGBA", (w, h), (3, 4, 9, 255))
    sx = w - 182
    if map_png and os.path.exists(map_png):
        m = Image.open(map_png).convert("RGBA")
        m = m.resize((max(sx, int(m.size[0] * (h - 27) / m.size[1])), h - 27), Image.LANCZOS)
        img.alpha_composite(m.crop((0, 0, sx, h - 27)), (0, 27))
    d = ImageDraw.Draw(img)
    top = L("themes/sn/top.png")
    for x in range(0, sx, top.size[0]):
        img.alpha_composite(top, (x, 0))
    side = L("themes/sn/sidebar.png")
    for y in range(0, h, side.size[1]):
        img.alpha_composite(side, (sx, y))
    mm = L("themes/sn/minimap.png")
    img.alpha_composite(mm, (sx, 0))
    if map_png and os.path.exists(map_png):
        m = Image.open(map_png).convert("RGBA").resize((154, 196), Image.LANCZOS)
        img.alpha_composite(m, (sx + 19, 20))
    img.alpha_composite(L("themes/sn/elbow.png"), (sx - 46, 0))
    img.alpha_composite(L("themes/sn/elbow-bottom.png"), (sx, h - 40))
    f10, f11, f13, f15, f17 = font(10), font(11), font(13), font(15), font(17)
    d.text((sx + 86, 0), "Starnoth", font=f10, fill=(0, 0, 0))
    d.text((sx + 146, 0), "1.0a", font=f10, fill=(0, 0, 0))
    # top bar: menus and readouts
    for x, label, im in ((2, "MENU", "menu"), (104, "ACTIONS", "menu2")):
        img.alpha_composite(L(f"buttons/sn/{im}_H20.png"), (x, 1))
    x = 215
    for ic, val, wbox in (("dilithium", "100", 78), ("planets", "4/18", 73), ("ships", "6", 68),
                          ("upkeep", "3 (8)", 88), ("income", "+7", 63)):
        img.alpha_composite(L(f"themes/sn/{ic}.png"), (x, 3))
        d.text((x + 28, 3), val, font=f15, fill=(236, 196, 128))
        x += wbox + 3
    d.text((218 - 100, 3), "", font=f15)
    # status boxes, at the theme's positions
    b = {n: L(f"themes/sn/box-{n}.png") for n in
         ("topleft", "top", "topright", "left", "center", "right", "botleft", "bottom", "botright")}

    def box(bx, by, bw, bh):
        for xx in range(bx + 3, bx + 3 + bw, 8):
            img.alpha_composite(b["top"], (xx, by))
            img.alpha_composite(b["bottom"], (xx, by + 3 + bh))
            for yy in range(by + 3, by + 3 + bh, 8):
                img.alpha_composite(b["center"], (xx, yy))
        for yy in range(by + 3, by + 3 + bh, 8):
            img.alpha_composite(b["left"], (bx, yy))
            img.alpha_composite(b["right"], (bx + 3 + bw, yy))
        img.alpha_composite(b["topleft"], (bx, by))
        img.alpha_composite(b["topright"], (bx + 3 + bw, by))
        img.alpha_composite(b["botleft"], (bx, by + 3 + bh))
        img.alpha_composite(b["botright"], (bx + 3 + bw, by + 3 + bh))

    for k in range(6):
        img.alpha_composite(L("buttons/sn/square_25" + ("-pressed" if k in (1, 2) else "") + ".png"),
                            (sx + 16 + k * 26, 226))
    box(sx + 15, 261, 158, 15)
    d.text((sx + 20, 262), "12, 7", font=f15, fill=(222, 186, 150))
    d.text((sx + 110, 262), "(60%)", font=f15, fill=(255, 255, 255))
    box(sx + 15, 280, 158, 15)
    d.text((sx + 20, 282), "Nebula (Forest)", font=f13, fill=(222, 186, 150))
    box(sx + 15, 304, 108, 36)
    img.alpha_composite(L("misc/sn-tod-dusk.png"), (sx + 17, 305))
    d.text((sx + 133, 314), "+0%", font=f15, fill=(236, 196, 128))
    box(sx + 15, 349, 72, 72)
    unit = os.path.join(root, "units/federation/uss_voyager.png")
    if os.path.exists(unit):
        img.alpha_composite(L("units/federation/uss_voyager.png"), (sx + 18, 352))
    for i, (k, v) in enumerate((("HP", "56/56"), ("XP", "0/120"), ("MP", "6/6"))):
        d.text((sx + 96, 350 + i * 28), k, font=f13, fill=(170, 158, 182))
        d.text((sx + 96, 364 + i * 28), v, font=f13, fill=(255, 255, 255))
    d.text((sx + 155, 378), "def", font=f13, fill=(170, 158, 182))
    d.text((sx + 155, 392), "60%", font=f13, fill=(255, 255, 255))
    lines = [("Kathryn Janeway", (255, 204, 102), f17), ("Prometheus Cruiser", (255, 180, 130), font(13)),
             ("lawful              lvl 2", (204, 153, 204), f15), ("leadership, regenerates", (204, 153, 204), f15),
             ("Federation", (255, 255, 255), f15), ("overcharged, reinforced", (204, 153, 204), font(13))]
    y = 432
    for t, c, fnt in lines:
        d.text((sx + 18, y), t, font=fnt, fill=c)
        y += 19
    y += 12
    for t in ("9-3 phaser array", "  melee, blade", "10-2 photon torpedo", "  ranged, pierce"):
        d.text((sx + 18, y), t, font=f15, fill=(255, 255, 255))
        y += 18
    img.alpha_composite(L("buttons/sn/large.png"), (sx + 16, h - 54))
    d.text((sx + 60, h - 42), "END TURN", font=f15, fill=(220, 210, 200))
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
