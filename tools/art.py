"""Procedural art for Starnoth: ship sprites, terrain hexes, projectiles, icons.

All ships are drawn in a ship-local frame (x = forward, y = starboard) in
final-pixel units on a 72x72 canvas, supersampled 4x, then tilted, shaded,
outlined and given a drop shadow. Team-colour areas are painted with the exact
Wesnoth magenta palette so the engine can recolour them per side.
"""
import math
import random
import zlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage

SS = 4  # supersampling factor
SIZE = 72

# Wesnoth's magenta team-colour reference palette (dark -> light).
TC_PALETTE = [
    (0x3F, 0x00, 0x16), (0x55, 0x00, 0x2A), (0x69, 0x00, 0x39), (0x7B, 0x00, 0x45),
    (0x8C, 0x00, 0x51), (0x9E, 0x00, 0x5D), (0xB1, 0x00, 0x69), (0xC3, 0x00, 0x74),
    (0xD6, 0x00, 0x7F), (0xEC, 0x00, 0x8C), (0xEE, 0x3D, 0x96), (0xEF, 0x5B, 0xA1),
    (0xF1, 0x72, 0xAC), (0xF2, 0x87, 0xB6), (0xF4, 0x9A, 0xC1), (0xF6, 0xAD, 0xCD),
    (0xF8, 0xC1, 0xD9), (0xFA, 0xD5, 0xE5), (0xFD, 0xE9, 0xF1),
]


def hexcol(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


# ---------------------------------------------------------------------------
# Ship canvas
# ---------------------------------------------------------------------------

class Ship:
    def __init__(self, tilt=18, scale=1.0, cx=36, cy=38, size=SIZE):
        self.size = size
        n = size * SS
        self.hull = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        self.tc = Image.new("L", (n, n), 0)
        self.glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        self.dh = ImageDraw.Draw(self.hull)
        self.dt = ImageDraw.Draw(self.tc)
        self.dg = ImageDraw.Draw(self.glow)
        self.tilt = math.radians(tilt)
        self.scale = scale
        self.cx, self.cy = cx, cy
        # Height field (in supersampled pixels) used for 3D lighting; every hull
        # part is extruded with a rounded bevel and stacked on what is below it.
        self.height = np.zeros((n, n), np.float32)
        self.metal = np.zeros((n, n), np.float32)
        self.z = 0.0
        self.rnd = random.Random(int(tilt * 1000 + scale * 100 + cx))

    def _extrude(self, mask_img, bevel=4.0, lift=0.35, shine=1.0):
        m = np.asarray(mask_img, np.uint8) > 127
        if not m.any():
            return
        d = ndimage.distance_transform_edt(m)
        R = max(1.0, min(d.max(), bevel * SS * self.scale))
        t = np.clip(d / R, 0, 1)
        profile = np.sqrt(1 - (1 - t) ** 2)  # quarter-circle bevel
        self.z += lift * SS
        base = self.height[m] if lift < 0.1 else self.z
        self.height[m] = base + (R * (0.85 if lift >= 0.1 else 0.3) * profile)[m]
        self.metal[m] = shine

    # transform ship-local -> supersampled canvas
    def T(self, pts):
        ca, sa = math.cos(self.tilt), math.sin(self.tilt)
        out = []
        for x, y in pts:
            x *= self.scale
            y *= self.scale
            rx = x * ca - y * sa
            ry = x * sa + y * ca
            out.append(((self.cx + rx) * SS, (self.cy + ry) * SS))
        return out

    @staticmethod
    def ell(cx, cy, rx, ry, n=48, a0=0.0, a1=2 * math.pi):
        return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
                 cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 2 * math.pi else 1))]

    @staticmethod
    def box(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def poly(self, pts, fill, tc=False, bevel=4.0, shine=1.0):
        p = self.T(pts)
        mask = Image.new("L", self.hull.size, 0)
        ImageDraw.Draw(mask).polygon(p, fill=255)
        m = np.asarray(mask) > 127
        covered = (np.asarray(self.hull)[..., 3] > 0)[m].mean() if m.any() else 0
        self.dh.polygon(p, fill=fill)
        if covered > 0.97:
            # a detail drawn on top of an existing part: a soft, low swell, not a step
            self._extrude(mask, bevel * 2.0, lift=0.05, shine=shine)
        else:
            self._extrude(mask, bevel, shine=shine)
        if tc:
            self.dt.polygon(p, fill=255)

    def tc_poly(self, pts):
        self.dt.polygon(self.T(pts), fill=255)

    def line(self, pts, fill, width, tc=False):
        p = self.T(pts)
        w = max(1, int(width * SS * self.scale))
        self.dh.line(p, fill=fill, width=w, joint="curve")
        # engrave the line into the hull so it catches the light like a panel seam
        mask = Image.new("L", self.hull.size, 0)
        ImageDraw.Draw(mask).line(p, fill=255, width=w, joint="curve")
        m = np.asarray(mask) > 127
        self.height[m] -= 0.6 * SS
        if tc:
            self.dt.line(p, fill=255, width=w, joint="curve")

    def glow_dot(self, x, y, r, col):
        (px, py), = self.T([(x, y)])
        rr = r * SS * self.scale
        self.dg.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)

    def glow_poly(self, pts, col):
        self.dg.polygon(self.T(pts), fill=col)

    def glow_line(self, pts, col, width):
        self.dg.line(self.T(pts), fill=col, width=max(1, int(width * SS * self.scale)))

    def render(self, light=True, outline=(14, 16, 22, 255), shadow=True):
        n = self.size
        if light:
            self.hull = self._lit()
        hull = self.hull.resize((n, n), Image.LANCZOS)
        tcm = self.tc.resize((n, n), Image.BILINEAR)
        # Team colour: snap to exact palette by luminance.
        hp = hull.load()
        tp = tcm.load()
        for y in range(n):
            for x in range(n):
                if tp[x, y] >= 120 and hp[x, y][3] > 0:
                    r, g, b, a = hp[x, y]
                    lum = (r * 3 + g * 6 + b) / 10
                    idx = int(4 + (lum / 255) * 10)
                    idx = max(3, min(15, idx))
                    hp[x, y] = TC_PALETTE[idx] + (255,)
        alpha = hull.split()[3]
        out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        if shadow:
            sh = alpha.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * 0.45))
            shadow_img = Image.new("RGBA", (n, n), (0, 0, 0, 255))
            shadow_img.putalpha(ImageChops.offset(sh, 3, 6))
            out = Image.alpha_composite(out, shadow_img)
        if outline:
            ol = alpha.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3))
            ol_img = Image.new("RGBA", (n, n), outline)
            ol_img.putalpha(ol)
            out = Image.alpha_composite(out, ol_img)
        out = Image.alpha_composite(out, hull)
        # Glow (additive-ish): blurred halo + sharp core.
        g = self.glow.resize((n, n), Image.LANCZOS)
        halo = g.filter(ImageFilter.GaussianBlur(1.6))
        out = add_light(out, halo, 1.0)
        out = add_light(out, g, 0.9)
        return out


def _plating(shape, rnd, cell):
    """Random rectangular hull plates with slightly different tints."""
    h, w = shape
    tex = np.ones(shape, np.float32)
    for _ in range(int(w * h / (cell * cell) * 1.6)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        pw, ph = rnd.randint(cell // 2, cell * 2), rnd.randint(cell // 2, cell)
        tex[y:y + ph, x:x + pw] *= rnd.choice([0.96, 0.98, 1.02, 1.04])
    return tex


def _lit(self):
    """Shade the flat-coloured hull with normals from the height field."""
    arr = np.asarray(self.hull, np.float32)
    rgb, alpha = arr[..., :3], arr[..., 3:]
    hgt = ndimage.gaussian_filter(self.height, 0.8 * SS)
    gy, gx = np.gradient(hgt)
    nz = np.ones_like(gx)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz)
    nx, ny, nz = -gx / norm, -gy / norm, nz / norm
    L = np.array([-0.5, -0.65, 0.95])
    L /= np.linalg.norm(L)
    H = L + np.array([0, 0, 1.0])
    H /= np.linalg.norm(H)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    spec = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 28 * self.metal
    rim = np.clip(1 - nz, 0, 1) ** 2  # darken steep edges a touch for volume
    tex = ndimage.gaussian_filter(_plating(gx.shape, self.rnd, 4 * SS), 0.5 * SS)
    shade_k = (0.36 + 0.68 * diff - 0.25 * rim)[..., None] * tex[..., None]
    out = rgb * shade_k + (spec * 90)[..., None]
    out = np.clip(out, 0, 255)
    return Image.fromarray(np.concatenate([out, alpha], axis=2).astype(np.uint8), "RGBA")


Ship._lit = _lit


def add_light(base, light, k):
    """Additively blend RGBA `light` onto `base` (alpha-weighted)."""
    n = base.size
    lr, lg, lb, la = light.split()
    la = la.point(lambda v: int(v * k))
    add = Image.merge("RGB", (
        ImageChops.multiply(lr, la), ImageChops.multiply(lg, la), ImageChops.multiply(lb, la)))
    br, bg, bb, ba = base.split()
    rgb = ImageChops.add(Image.merge("RGB", (br, bg, bb)), add)
    alpha = ImageChops.lighter(ba, la)
    out = Image.merge("RGBA", (*rgb.split(), alpha))
    return out


# ---------------------------------------------------------------------------
# Faction ship designs. Each takes a params dict and returns an Image.
# ---------------------------------------------------------------------------

FED_HULL = hexcol("#c9cfd8")
FED_DARK = hexcol("#7d8796")
FED_PANEL = hexcol("#aab3c0")


def draw_federation(p):
    s = Ship(tilt=p.get("tilt", 16), scale=p.get("scale", 1.0), cx=p.get("cx", 36))
    sx, srx, sry = p.get("saucer", (8, 13, 12))
    hull_col = hexcol(p.get("hull", "#bcc3ce"))
    dark = shade(hull_col, 0.62)
    nac = p.get("nacelles", [(-16, -3, 9, 2.6), (-16, -3, -9, 2.6)])  # (x0, x1, y, w)
    neck = p.get("neck")  # (x0, x1, w)
    sec = p.get("secondary")  # (cx, rx, ry)
    # pylons
    for x0, x1, y, w in nac:
        attach = sec[0] if sec else sx - srx * 0.6
        s.poly([(x0 + (x1 - x0) * 0.5 - 2, y), (x0 + (x1 - x0) * 0.5 + 2, y),
                (attach + 1.5, 0 + 1.5 * (1 if y > 0 else -1)), (attach - 2.5, 0)], dark)
    for x0, x1, y, w in nac:
        s.poly(Ship.ell((x0 + x1) / 2, y, (x1 - x0) / 2, w / 2), shade(hull_col, 0.9))
        s.line([(x0 + 1, y), (x1 - 1, y)], dark, 0.6)
        s.glow_line([(x0 + 1.5, y), (x1 - 2, y)], (90, 170, 255, 200), 0.9)
        s.glow_dot(x1 - 0.6, y, w * 0.45, (255, 70, 40, 255))
        s.tc_poly(Ship.ell(x0 + (x1 - x0) * 0.25, y, (x1 - x0) * 0.12, w / 2 * 0.9))
    if sec:
        cx, rx, ry = sec
        s.poly(Ship.ell(cx, 0, rx, ry), shade(hull_col, 0.92))
        s.glow_dot(cx + rx * 0.85, 0, 1.2, (120, 200, 255, 230))  # deflector
    if neck:
        x0, x1, w = neck
        s.poly(Ship.box(x0, -w / 2, x1, w / 2), shade(hull_col, 0.85))
    # saucer
    s.poly(Ship.ell(sx, 0, srx, sry), hull_col, bevel=2.2)
    s.poly(Ship.ell(sx, 0, srx * 0.62, sry * 0.62), shade(hull_col, 1.06), bevel=3)
    s.line(Ship.ell(sx, 0, srx * 0.86, sry * 0.86) + [Ship.ell(sx, 0, srx * 0.86, sry * 0.86)[0]],
           shade(hull_col, 0.82), 0.3)
    for k in range(18):  # window rows along the rim
        a = k * 2 * math.pi / 18 + 0.17
        if abs(math.cos(a)) < 0.95:
            s.glow_dot(sx + srx * 0.93 * math.cos(a), sry * 0.93 * math.sin(a), 0.28, (255, 236, 180, 200))
    # TC rim stripe
    ring = Ship.ell(sx, 0, srx * 0.92, sry * 0.92) + list(reversed(Ship.ell(sx, 0, srx * 0.78, sry * 0.78)))
    s.tc_poly(Ship.ell(sx, 0, srx * 0.92, sry * 0.92, a0=-0.6, a1=0.6, n=16) +
              list(reversed(Ship.ell(sx, 0, srx * 0.78, sry * 0.78, a0=-0.6, a1=0.6, n=16))))
    del ring
    # panel lines
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        s.line([(sx + srx * 0.3 * math.cos(a), sry * 0.3 * math.sin(a)),
                (sx + srx * 0.75 * math.cos(a), sry * 0.75 * math.sin(a))], shade(hull_col, 0.8), 0.35)
    s.poly(Ship.ell(sx, 0, srx * 0.18, sry * 0.18), shade(hull_col, 1.15))  # bridge
    s.glow_dot(sx - srx * 0.95, -sry * 0.35, 0.9, (255, 150, 60, 220))  # impulse
    s.glow_dot(sx - srx * 0.95, sry * 0.35, 0.9, (255, 150, 60, 220))
    for wx, wy in p.get("windows", [(sx + srx * 0.5, sry * 0.5), (sx + srx * 0.5, -sry * 0.5)]):
        s.glow_dot(wx, wy, 0.45, (255, 240, 200, 160))
    if p.get("roll_bar"):
        s.poly(Ship.box(sx - srx * 0.75, -sry * 1.05, sx - srx * 0.45, sry * 1.05), dark, tc=True)
        s.glow_dot(sx - srx * 0.6, sry * 1.0, 1.0, (255, 80, 60, 230))
        s.glow_dot(sx - srx * 0.6, -sry * 1.0, 1.0, (255, 80, 60, 230))
    if p.get("sphere"):
        cx, r = p["sphere"]
        s.poly(Ship.ell(cx, 0, r, r), shade(hull_col, 0.95))
        s.poly(Ship.box(cx - r * 0.25, -r * 0.9, cx + r * 0.25, r * 0.9), hexcol("#e6e9ee"))
        s.poly(Ship.box(cx - r * 0.9, -r * 0.25, cx + r * 0.9, r * 0.25), hexcol("#e6e9ee"))
        s.poly(Ship.ell(cx, 0, r * 0.32, r * 0.32), hexcol("#3b8fd4"))
        s.glow_dot(cx, 0, r * 0.14, (200, 240, 255, 255))
    if p.get("arrow"):  # compact arrowhead hull (Delta Flyer, Maquis raider)
        L, W = p["arrow"]
        s.poly([(L, 0), (L * 0.2, W), (-L * 0.75, W * 0.85), (-L, W * 0.4), (-L, -W * 0.4),
                (-L * 0.75, -W * 0.85), (L * 0.2, -W)], hull_col)
        s.poly([(L * 0.6, 0), (L * 0.05, W * 0.55), (-L * 0.5, W * 0.45), (-L * 0.5, -W * 0.45),
                (L * 0.05, -W * 0.55)], shade(hull_col, 1.1))
        s.tc_poly([(L * 0.1, W * 0.95), (-L * 0.4, W * 0.88), (-L * 0.4, W * 0.7), (L * 0.1, W * 0.75)])
        s.tc_poly([(L * 0.1, -W * 0.95), (-L * 0.4, -W * 0.88), (-L * 0.4, -W * 0.7), (L * 0.1, -W * 0.75)])
        s.glow_dot(L * 0.85, W * 0.3, 0.9, (255, 120, 40, 240))
        s.glow_dot(L * 0.85, -W * 0.3, 0.9, (255, 120, 40, 240))
        s.glow_dot(-L * 0.98, W * 0.25, 1.0, (100, 170, 255, 240))
        s.glow_dot(-L * 0.98, -W * 0.25, 1.0, (100, 170, 255, 240))
    if p.get("shuttle"):
        L, W = p["shuttle"]
        s.poly([(L, -W * 0.6), (L, W * 0.6), (L * 0.7, W), (-L, W), (-L, -W), (L * 0.7, -W)], hull_col)
        s.poly(Ship.box(L * 0.55, -W * 0.55, L * 0.95, W * 0.55), hexcol("#28344a"))
        s.tc_poly(Ship.box(-L * 0.6, -W, L * 0.3, -W * 0.65))
        s.tc_poly(Ship.box(-L * 0.6, W * 0.65, L * 0.3, W))
        for yy in (-W * 1.25, W * 1.25):
            s.poly(Ship.ell(-L * 0.2, yy, L * 0.75, W * 0.32), shade(hull_col, 0.85))
            s.glow_line([(-L * 0.8, yy), (L * 0.4, yy)], (90, 170, 255, 220), 0.7)
        s.glow_dot(-L, 0, 1.0, (255, 160, 80, 200))
    if p.get("armor"):  # Endgame ablative armor: dark angular plates over saucer and nacelles
        plate = shade(hull_col, 0.7)
        for k in range(10):
            a0 = k * 2 * math.pi / 10 + 0.1
            a1 = a0 + 2 * math.pi / 10 - 0.12
            s.poly([(sx + srx * 0.55 * math.cos(a0), sry * 0.55 * math.sin(a0)),
                    (sx + srx * 0.97 * math.cos(a0), sry * 0.97 * math.sin(a0)),
                    (sx + srx * 0.97 * math.cos(a1), sry * 0.97 * math.sin(a1)),
                    (sx + srx * 0.55 * math.cos(a1), sry * 0.55 * math.sin(a1))], plate, bevel=1.5)
        for x0, x1, y, w in nac:
            s.poly(Ship.box(x0 + 1.5, y - w * 0.55, x1 - 2.5, y + w * 0.55), plate, bevel=1.2)
        s.poly(Ship.ell(sx, 0, srx * 0.18, sry * 0.18), shade(hull_col, 1.15))
    return s.render()


def _mask(s, pts):
    m = Image.new("L", s.hull.size, 0)
    ImageDraw.Draw(m).polygon(s.T(pts), fill=255)
    return m


def _curve(p0, p1, p2, n=12):
    """Quadratic Bezier points from p0 through control p1 to p2."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def _tapered(path, w0):
    """Outline of a stroke along `path` that tapers from width w0 to a point."""
    left, right = [], []
    n = len(path) - 1
    for i, (x, y) in enumerate(path):
        x2, y2 = path[min(i + 1, n)]
        x1, y1 = path[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = w0 * (1 - i / n) ** 0.8 / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + list(reversed(right))


def _vid_warship(s, p, hull, dark, L, W):
    """Warship line: arrowhead hull with forward-hooking claw wings."""
    wings = [(1.0, 1.0)] + ([(0.7, 1.45)] if p.get("ridge") else [])
    for k, (sx, sy) in enumerate(reversed(wings)):
        for sgn in (1, -1):
            s.poly([(L * 0.25 * sx, sgn * W * 0.2), (-L * 0.15 * sx, sgn * W * 0.95 * sy),
                    (L * 0.2 * sx, sgn * W * 1.05 * sy), (L * 0.05 * sx, sgn * W * 1.25 * sy),
                    (-L * 0.45 * sx, sgn * W * 1.05 * sy), (-L * 0.65 * sx, sgn * W * 0.35)],
                   shade(hull, 0.92 - 0.1 * (len(wings) - 1 - k)))
            s.tc_poly([(L * 0.2 * sx, sgn * W * 1.05 * sy), (L * 0.05 * sx, sgn * W * 1.25 * sy),
                       (-L * 0.15 * sx, sgn * W * 1.12 * sy), (-L * 0.05 * sx, sgn * W * 0.95 * sy)])
            s.glow_dot(L * 0.12 * sx, sgn * W * 1.1 * sy, 0.7, (255, 150, 60, 230))
    s.poly([(L, 0), (L * 0.35, W * 0.38), (-L * 0.8, W * 0.42), (-L, W * 0.2), (-L, -W * 0.2),
            (-L * 0.8, -W * 0.42), (L * 0.35, -W * 0.38)], hull)
    s.poly([(L * 0.75, 0), (L * 0.25, W * 0.2), (-L * 0.6, W * 0.22), (-L * 0.6, -W * 0.22),
            (L * 0.25, -W * 0.2)], shade(hull, 1.12))
    if p.get("ridge"):
        s.poly(Ship.box(-L * 0.7, -0.9, L * 0.55, 0.9), shade(hull, 0.8))
    s.line([(L * 0.85, 0), (-L * 0.9, 0)], dark, 0.35)
    s.glow_dot(L * 0.96, 0, 0.9, (255, 170, 70, 255))
    for sgn in (1, -1):
        s.glow_dot(-L * 0.98, sgn * W * 0.12, 0.9, (255, 120, 60, 220))


def _vid_harvester(s, p, hull, dark, L, W):
    """Harvester line: a squat, boxy hull with two grappling pincers and organ pods."""
    for sgn in (1, -1):  # organ pods
        s.poly(Ship.ell(-L * 0.45, sgn * W * 0.78, L * 0.32, W * 0.24), shade(hull, 0.8))
        s.glow_dot(-L * 0.45, sgn * W * 0.78, 0.8, (255, 110, 90, 220))
    for sgn in (1, -1):  # pincers
        arm = _curve((L * 0.2, sgn * W * 0.45), (L * 0.95, sgn * W * 1.05), (L * 1.05, sgn * W * 0.12), n=10)
        s.poly(_tapered(arm, W * 0.32), shade(hull, 0.9), bevel=2)
        s.tc_poly(_tapered(arm[:4], W * 0.36))
        s.glow_dot(*arm[-2], 0.6, (255, 160, 80, 230))
    s.poly([(L * 0.45, -W * 0.35), (L * 0.55, 0), (L * 0.45, W * 0.35), (L * 0.2, W * 0.55), (-L * 0.75, W * 0.55),
            (-L * 0.9, W * 0.3), (-L * 0.9, -W * 0.3), (-L * 0.75, -W * 0.55), (L * 0.2, -W * 0.55)], hull)
    for k in range(3):
        x = -L * 0.6 + k * L * 0.32
        s.poly(Ship.box(x, -W * 0.4, x + L * 0.24, W * 0.4), shade(hull, 1.1 - 0.05 * k), bevel=1.5)
    s.glow_dot(L * 0.5, 0, 1.3, (110, 190, 255, 240))  # tractor emitter between the pincers
    for sgn in (1, -1):
        s.glow_dot(-L * 0.92, sgn * W * 0.2, 0.9, (255, 120, 60, 220))


def _vid_scout(s, p, hull, dark, L, W):
    """Scout line: a thin needle with a delta of rear fins."""
    for sgn in (1, -1):
        s.poly([(-L * 0.1, sgn * W * 0.15), (-L * 0.8, sgn * W), (-L * 0.95, sgn * W * 0.9),
                (-L * 0.85, sgn * W * 0.15)], shade(hull, 0.9))
        s.tc_poly([(-L * 0.62, sgn * W * 0.72), (-L * 0.8, sgn * W), (-L * 0.95, sgn * W * 0.9),
                   (-L * 0.8, sgn * W * 0.62)])
        s.glow_dot(-L * 0.88, sgn * W * 0.9, 0.5, (255, 150, 60, 220))
    s.poly([(L * 1.1, 0), (L * 0.3, W * 0.2), (-L * 0.9, W * 0.22), (-L, 0), (-L * 0.9, -W * 0.22),
            (L * 0.3, -W * 0.2)], hull)
    s.poly(Ship.ell(L * 0.35, 0, L * 0.22, W * 0.12), hexcol("#c9d2c0"))  # cockpit
    s.glow_dot(-L, 0, 1.1, (255, 150, 70, 240))


def _vid_bioweapon(s, p, hull, dark, L, W):
    """Bio-weapon line: a gun-barrel spine flanked by glowing Phage tanks."""
    tank = hexcol("#8a9a3a")
    for sgn in (1, -1):
        s.poly([(-L * 0.4, sgn * W * 0.2), (-L * 0.9, sgn * W * 0.65), (-L, sgn * W * 0.55),
                (-L * 0.8, sgn * W * 0.2)], shade(hull, 0.85))
    s.poly(Ship.box(-L * 0.9, -W * 0.22, L * 0.6, W * 0.22), hull)
    s.poly(Ship.box(L * 0.55, -W * 0.12, L * 1.1, W * 0.12), shade(hull, 0.75))  # launcher barrel
    n = 2 if L < 14 else 3
    for k in range(n):
        x = -L * 0.5 + k * L * 0.45
        for sgn in (1, -1):
            s.poly(Ship.ell(x, sgn * W * 0.5, L * 0.18, W * 0.26), tank, bevel=2.5)
            s.glow_dot(x, sgn * W * 0.5, 1.0, (210, 255, 80, 200))
            s.tc_poly(Ship.box(x - L * 0.04, sgn * W * 0.22, x + L * 0.04, sgn * W * 0.3))
    s.glow_dot(L * 1.1, 0, 1.0, (210, 255, 80, 255))
    s.glow_dot(-L * 0.95, 0, 0.9, (255, 120, 60, 220))


def _vid_medical(s, p, hull, dark, L, W):
    """Medical line: a rounded ovoid hull with engine pods and a pale cross."""
    for sgn in (1, -1):
        s.poly(Ship.ell(-L * 0.6, sgn * W * 0.75, L * 0.35, W * 0.18), shade(hull, 0.85))
        s.glow_dot(-L * 0.93, sgn * W * 0.75, 0.8, (255, 120, 60, 220))
        s.tc_poly(Ship.ell(-L * 0.45, sgn * W * 0.75, L * 0.12, W * 0.16))
    s.poly(Ship.ell(0, 0, L * 0.85, W * 0.65), hull, bevel=3)
    s.poly(Ship.ell(L * 0.05, 0, L * 0.6, W * 0.45), shade(hull, 1.1), bevel=3)
    cross = hexcol("#ecebe2")
    s.poly(Ship.box(-L * 0.3, -W * 0.09, L * 0.3, W * 0.09), cross)
    s.poly(Ship.box(-L * 0.08, -W * 0.32, L * 0.08, W * 0.32), cross)
    s.glow_dot(0, 0, 0.8, (255, 90, 80, 240))
    s.glow_dot(L * 0.82, 0, 0.8, (255, 200, 150, 230))


VIDIIAN_FORMS = {"warship": _vid_warship, "harvester": _vid_harvester, "scout": _vid_scout,
                 "bioweapon": _vid_bioweapon, "medical": _vid_medical}


def draw_vidiian(p):
    """Vidiian ships: angular, olive-brown hulls with amber engines. Each ship line has its own form."""
    s = Ship(tilt=p.get("tilt", 16), scale=p.get("scale", 1.0), cx=p.get("cx", 36))
    hull = hexcol(p.get("hull", "#626b52"))
    VIDIIAN_FORMS[p.get("form", "warship")](s, p, hull, shade(hull, 0.55), p.get("length", 14), p.get("width", 9))
    return s.render()


def _bio_body(s, hull, L, W, x=-0.05, rx=0.45, ry=0.42):
    body = [(L * x + L * rx * math.cos(a), W * ry * math.sin(a) * (1 + 0.08 * math.sin(5 * a)))
            for a in [i * 2 * math.pi / 40 for i in range(40)]]
    s.poly(body, hull, bevel=3)


def _bio_core(s, x, r, glow):
    s.glow_dot(x, 0, r, glow)
    s.glow_dot(x, 0, r * 0.45, (255, 255, 220, 255))


def _bio_prongs(s, p, hull, dark, L, W, glow):
    """Frontline: the classic three-pronged bioship (five prongs on the Array)."""
    _bio_body(s, hull, L, W)
    sides = [(1.0, 1.0)] + ([(0.75, 1.5)] if p.get("prongs", 3) >= 5 else [])
    for reach, spread in sides:
        for sgn in (1, -1):
            path = _curve((-L * 0.15, sgn * W * 0.25), (L * 0.05 * reach, sgn * W * 1.15 * spread),
                          (L * 0.85 * reach, sgn * W * 0.55 * spread))
            s.poly(_tapered(path, W * 0.32), shade(hull, 0.95), bevel=2.5)
            s.line(path[1:-3], dark, 0.35)
            s.tc_poly(_tapered(path[1:5], W * 0.22))
            s.glow_dot(*path[-2], 0.7, glow)
    spike = _curve((-L * 0.05, 0), (L * 0.5, 0), (L * 0.95, 0), n=8)
    s.poly(_tapered(spike, W * 0.3), shade(hull, 1.05), bevel=2.5)
    s.glow_dot(*spike[-2], 0.8, glow)
    for k in range(4):
        x = -L * 0.65 + k * L * 0.13
        s.line([(x, -W * 0.3), (x + 0.8, 0), (x, W * 0.3)], dark, 0.3)
    if p.get("crest"):  # the hero's ship: a raised dorsal crest
        s.poly(_tapered(_curve((-L * 0.55, 0), (-L * 0.2, W * 0.15), (L * 0.3, 0), n=8), W * 0.22),
               shade(hull, 1.15), bevel=2)
    _bio_core(s, -L * 0.1, p.get("core", 1.8), glow)


def _bio_scout(s, p, hull, dark, L, W, glow):
    """Scout: a sleek dart with long trailing tendrils and no forward claws."""
    for sgn in (1, -1):
        for k, off in enumerate((0.35, 0.6)):
            path = _curve((-L * 0.3, sgn * W * off * 0.4), (-L * 0.9, sgn * W * off * 1.4),
                          (-L * 1.5, sgn * W * off * 0.9), n=10)
            s.poly(_tapered(path, W * 0.18), shade(hull, 0.88 - 0.06 * k), bevel=1.5)
    s.poly(_tapered(_curve((L * 1.0, 0), (L * 0.2, 0), (-L * 0.8, 0), n=10)[::-1], W * 0.55)[::-1], hull, bevel=2.5)
    s.poly(Ship.ell(L * 0.1, 0, L * 0.5, W * 0.38), hull, bevel=2.5)
    s.tc_poly(Ship.ell(-L * 0.25, 0, L * 0.12, W * 0.3))
    s.line([(L * 0.8, 0), (-L * 0.5, 0)], dark, 0.3)
    _bio_core(s, L * 0.15, 1.2, glow)


def _bio_lancer(s, p, hull, dark, L, W, glow):
    """Lancer: a long single lance with small fins clustered at the back."""
    for sgn in (1, -1):
        fin = _curve((-L * 0.2, sgn * W * 0.2), (-L * 0.5, sgn * W * 1.1), (-L * 0.95, sgn * W * 0.9), n=8)
        s.poly(_tapered(fin, W * 0.35), shade(hull, 0.9), bevel=2)
        s.tc_poly(_tapered(fin[:4], W * 0.38))
    _bio_body(s, hull, L, W, x=-0.35, rx=0.4, ry=0.5)
    lance = _curve((-L * 0.3, 0), (L * 0.5, 0), (L * 1.35 * p.get("center", 1.0), 0), n=10)
    s.poly(_tapered(lance, W * 0.38), shade(hull, 1.08), bevel=2.5)
    for k in range(3):
        x = L * (0.05 + 0.3 * k)
        s.glow_dot(x, 0, 0.5, glow)
    s.glow_dot(*lance[-2], 1.0, glow)
    _bio_core(s, -L * 0.35, 1.6, glow)


def _bio_telepath(s, p, hull, dark, L, W, glow):
    """Telepath: a round, jellyfish-like dome trailing a ring of tendrils."""
    for k in range(6):
        a = math.pi * (0.62 + 0.152 * k)  # tendrils fan out behind
        y0 = W * 0.4 * math.sin(a)
        path = _curve((L * 0.45 * math.cos(a), y0), (-L * 0.9, y0 * 1.6 + W * 0.2 * math.sin(k)),
                      (-L * 1.3, y0 * 1.2), n=10)
        s.poly(_tapered(path, W * 0.14), shade(hull, 0.85), bevel=1.2)
    s.poly(Ship.ell(0, 0, L * 0.6, W * 0.62), hull, bevel=4)
    s.poly(Ship.ell(L * 0.08, 0, L * 0.38, W * 0.4), shade(hull, 1.12), bevel=3)
    for k in range(8):
        a = k * 2 * math.pi / 8
        s.line([(L * 0.15 * math.cos(a), W * 0.15 * math.sin(a)),
                (L * 0.55 * math.cos(a), W * 0.57 * math.sin(a))], dark, 0.3)
    s.tc_poly(Ship.ell(0, 0, L * 0.6, W * 0.62, a0=2.4, a1=3.9, n=10) + [(0, 0)])
    ring = Ship.ell(0, 0, L * 0.5, W * 0.52, n=24)
    s.glow_line(ring + [ring[0]], glow[:3] + (140,), 0.5)
    _bio_core(s, L * 0.05, p.get("core", 2.0), glow)


def _bio_pod(s, p, hull, dark, L, W, glow):
    """Spawning pod: a cluster of glowing egg sacs held in a membrane."""
    eggs = [(L * 0.25, 0, 0.42), (-L * 0.2, W * 0.42, 0.36), (-L * 0.2, -W * 0.42, 0.36), (-L * 0.6, 0, 0.32)]
    if p.get("big"):
        eggs += [(L * 0.15, W * 0.62, 0.26), (L * 0.15, -W * 0.62, 0.26)]
    s.poly(Ship.ell(-L * 0.1, 0, L * 0.75, W * 0.7), shade(hull, 0.75), bevel=2)  # membrane
    for x, y, r in eggs:
        s.poly(Ship.ell(x, y, L * r * 0.7, W * r * 0.75), hull, bevel=3)
        s.glow_dot(x, y, L * r * 0.28, glow[:3] + (150,))
    s.tc_poly(Ship.ell(-L * 0.6, 0, L * 0.12, W * 0.12))
    s.glow_dot(L * 0.25, 0, 0.9, (255, 255, 220, 255))


BIOSHIP_FORMS = {"prongs": _bio_prongs, "scout": _bio_scout, "lancer": _bio_lancer,
                 "telepath": _bio_telepath, "pod": _bio_pod}


def draw_bioship(p):
    """Species 8472 bioships: organic hulls with a glowing bio-energy core. Each ship line has its own form."""
    s = Ship(tilt=p.get("tilt", 16), scale=p.get("scale", 1.0), cx=p.get("cx", 36))
    hull = hexcol(p.get("hull", "#c4ae84"))
    BIOSHIP_FORMS[p.get("form", "prongs")](s, p, hull, shade(hull, 0.6), p.get("length", 13), p.get("width", 10),
                                           p.get("glow", (255, 200, 70, 245)))
    return s.render()


def draw_hologram(p):
    """The Emergency Medical Hologram: a photonic figure standing on a mobile-emitter disc."""
    s = Ship(tilt=0, scale=p.get("scale", 1.0), cx=36, cy=36)
    uniform = hexcol("#2e3d55")
    # emitter disc and light cone
    s.glow_poly([(-6, 15), (6, 15), (2.5, -14), (-2.5, -14)], (120, 200, 255, 50))
    s.poly(Ship.ell(0, 16, 8, 2.6), hexcol("#8a94a6"), bevel=1.5)
    s.tc_poly(Ship.ell(0, 16, 8, 2.6, a0=0.2, a1=math.pi - 0.2, n=16) + [(0, 16)])
    s.glow_dot(0, 15.6, 1.4, (150, 220, 255, 255))
    # legs, torso (Starfleet medical uniform with team-colour shoulders), arms, head
    s.poly(Ship.box(-3.2, 4, -0.6, 14.5), uniform, bevel=1.2)
    s.poly(Ship.box(0.6, 4, 3.2, 14.5), uniform, bevel=1.2)
    s.poly([(-5, -7), (5, -7), (4.2, 5), (-4.2, 5)], uniform, bevel=1.5)
    s.poly([(-5, -7), (5, -7), (4.6, -3.5), (-4.6, -3.5)], shade(uniform, 1.3), tc=True, bevel=1.2)
    s.poly([(-5, -6.5), (-7, 3), (-5.4, 3.3), (-3.8, -5)], uniform, bevel=1.2)
    s.poly([(5, -6.5), (7, 3), (5.4, 3.3), (3.8, -5)], uniform, bevel=1.2)
    s.poly(Ship.ell(-6.2, 3.8, 1.1, 1.1), hexcol("#d9b89c"), bevel=1)
    s.poly(Ship.ell(6.2, 3.8, 1.1, 1.1), hexcol("#d9b89c"), bevel=1)
    s.poly(Ship.box(-1.2, -9, 1.2, -7), hexcol("#d9b89c"), bevel=1)
    s.poly(Ship.ell(0, -11.5, 3.1, 3.5), hexcol("#d9b89c"), bevel=2)
    s.poly(Ship.ell(0, -13.3, 3.0, 1.6, a0=math.pi, a1=2 * math.pi, n=16), hexcol("#4a3a30"), bevel=1)
    s.glow_dot(4, -6, 0.7, (140, 220, 255, 255))  # mobile emitter on the arm
    img = s.render()
    # photonic shimmer: blue tint and scan lines, slightly translucent
    px = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = px[x, y]
            if a > 0:
                k = 0.82 if y % 3 == 0 else 1.0
                px[x, y] = (int(r * 0.8 * k), int(min(255, g * 0.9 + 12) * k), int(min(255, b + 40) * k),
                            int(a * 0.9))
    return img


BORG_FACE = [hexcol("#4a4f52"), hexcol("#34383b"), hexcol("#25282a")]
BORG_GLOW = (70, 255, 110, 255)


def _iso(s, x, y, z):
    """Isometric projection helper (final px offsets from centre)."""
    return (s.cx + (x - y) * 0.87) * SS, (s.cy + (x + y) * 0.5 - z) * SS


def draw_borg(p):
    kind = p["kind"]
    sc = p.get("scale", 1.0)
    s = Ship(tilt=0, scale=1.0, cy=p.get("cy", 40))
    rnd = random.Random(p.get("seed", 1))
    if kind in ("cube", "probe", "node"):
        if kind == "cube":
            dims = [(12 * sc, 12 * sc, 17 * sc, 0, 0)]
        elif kind == "probe":
            dims = [(14 * sc, 6 * sc, 7 * sc, 0, 0)]
        else:
            dims = [(6 * sc, 6 * sc, 9 * sc, -6 * sc, 3), (6 * sc, 6 * sc, 9 * sc, 6 * sc, -3)]
        for a, b, h, off, dz in dims:
            ox = off
            def P(x, y, z):
                return _iso(s, x + ox, y - ox * 0.2, z + dz - h * 0.4)
            top = [P(-a, -b, h), P(a, -b, h), P(a, b, h), P(-a, b, h)]
            left = [P(-a, b, h), P(a, b, h), P(a, b, 0), P(-a, b, 0)]
            right = [P(a, -b, h), P(a, b, h), P(a, b, 0), P(a, -b, 0)]
            for face, col in ((top, BORG_FACE[0]), (left, BORG_FACE[1]), (right, BORG_FACE[2])):
                s.dh.polygon(face, fill=col)
            # grid lines + random lit panels
            for face, (u, v) in ((top, (a, b)), (left, (a, h)), (right, (b, h))):
                (x0, y0), (x1, y1), (x2, y2), (x3, y3) = face
                nu = max(3, int(u / 2.2))
                nv = max(3, int(v / 2.2))
                for i in range(1, nu):
                    t = i / nu
                    s.dh.line([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), (x3 + (x2 - x3) * t, y3 + (y2 - y3) * t)],
                              fill=(20, 22, 24, 255), width=SS // 2)
                for j in range(1, nv):
                    t = j / nv
                    s.dh.line([(x0 + (x3 - x0) * t, y0 + (y3 - y0) * t), (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)],
                              fill=(20, 22, 24, 255), width=SS // 2)
                for _ in range(int(nu * nv * 0.18) + 1):
                    i, j = rnd.randrange(nu), rnd.randrange(nv)
                    t0, t1 = i / nu, (i + 1) / nu
                    w0, w1 = j / nv, (j + 1) / nv
                    def L(t, w):
                        ax = x0 + (x1 - x0) * t
                        ay = y0 + (y1 - y0) * t
                        bx = x3 + (x2 - x3) * t
                        by = y3 + (y2 - y3) * t
                        return ax + (bx - ax) * w, ay + (by - ay) * w
                    s.dg.polygon([L(t0, w0), L(t1, w0), L(t1, w1), L(t0, w1)],
                                 fill=(60, 230, 100, rnd.choice([90, 140, 200])))
            # TC panel on left face
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = left
            def LL(t, w):
                ax = x0 + (x1 - x0) * t
                ay = y0 + (y1 - y0) * t
                bx = x3 + (x2 - x3) * t
                by = y3 + (y2 - y3) * t
                return ax + (bx - ax) * w, ay + (by - ay) * w
            s.dt.polygon([LL(0.05, 0.08), LL(0.95, 0.08), LL(0.95, 0.2), LL(0.05, 0.2)], fill=255)
            s.dh.polygon([LL(0.05, 0.08), LL(0.95, 0.08), LL(0.95, 0.2), LL(0.05, 0.2)], fill=(150, 150, 150, 255))
            if p.get("siege"):  # Assault Cube: heavy armor bands and orange fusion-beam emitters
                for face in (top, left, right):
                    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = face
                    def F(t, w):
                        ax, ay = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                        bx, by = x3 + (x2 - x3) * t, y3 + (y2 - y3) * t
                        return ax + (bx - ax) * w, ay + (by - ay) * w
                    for t0, t1 in ((0.0, 0.14), (0.86, 1.0)):
                        s.dh.polygon([F(t0, 0), F(t1, 0), F(t1, 1), F(t0, 1)], fill=(34, 36, 38, 255))
                    for t in (0.07, 0.93):
                        for w in (0.25, 0.5, 0.75):
                            ex, ey = F(t, w)
                            q = 1.1 * SS
                            s.dg.ellipse([ex - q, ey - q, ex + q, ey + q], fill=(255, 130, 40, 230))
    elif kind == "sphere":
        r = 13 * sc
        cx, cy = s.cx * SS, s.cy * SS - 4 * SS
        R = r * SS
        s.dh.ellipse([cx - R, cy - R, cx + R, cy + R], fill=BORG_FACE[1])
        s.dh.ellipse([cx - R * 0.85, cy - R * 0.9, cx + R * 0.6, cy + R * 0.55], fill=BORG_FACE[0])
        for k in range(1, 7):
            yy = cy - R + 2 * R * k / 7
            hw = math.sqrt(max(0, R * R - (yy - cy) ** 2))
            s.dh.line([(cx - hw, yy), (cx + hw, yy)], fill=(20, 22, 24, 255), width=SS // 2)
        for k in range(1, 7):
            f = -1 + 2 * k / 7
            s.dh.arc([cx - R * abs(f), cy - R, cx + R * abs(f), cy + R], 90 if f < 0 else 270,
                     270 if f < 0 else 90, fill=(20, 22, 24, 255), width=SS // 2)
        for _ in range(16):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0, R * 0.85)
            px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
            q = rnd.uniform(1.0, 2.2) * SS
            s.dg.rectangle([px - q, py - q * 0.6, px + q, py + q * 0.6], fill=(60, 230, 100, rnd.choice([90, 150, 210])))
        s.dt.ellipse([cx - R * 0.35, cy + R * 0.55, cx + R * 0.35, cy + R * 0.8], fill=255)
        s.dh.ellipse([cx - R * 0.35, cy + R * 0.55, cx + R * 0.35, cy + R * 0.8], fill=(150, 150, 150, 255))
    elif kind in ("pyramid", "diamond"):
        h = 15 * sc
        b = 10 * sc
        def P(x, y, z):
            return _iso(s, x, y, z - h * 0.35)
        apex = P(0, 0, h)
        base = [P(-b, -b, 0), P(b, -b, 0), P(b, b, 0), P(-b, b, 0)]
        faces = [([apex, base[3], base[2]], BORG_FACE[1]), ([apex, base[1], base[2]], BORG_FACE[2])]
        if kind == "diamond":
            low = P(0, 0, -h)
            faces += [([low, base[3], base[2]], BORG_FACE[2]), ([low, base[1], base[2]], BORG_FACE[1])]
            # lift the whole thing a bit
        for face, col in faces:
            s.dh.polygon(face, fill=col)
            ax, ay = face[0]
            for k in range(1, 5):
                t = k / 5
                p1 = (ax + (face[1][0] - ax) * t, ay + (face[1][1] - ay) * t)
                p2 = (ax + (face[2][0] - ax) * t, ay + (face[2][1] - ay) * t)
                s.dh.line([p1, p2], fill=(20, 22, 24, 255), width=SS // 2)
                if rnd.random() < 0.6:
                    s.dg.line([p1, p2], fill=(60, 230, 100, 150), width=SS)
        s.dt.polygon([apex, P(-1.5, b, h * 0.75), P(1.5, b, h * 0.75)], fill=255)
        s.dh.polygon([apex, P(-1.5, b, h * 0.75), P(1.5, b, h * 0.75)], fill=(150, 150, 150, 255))
        s.dg.ellipse([apex[0] - 1.4 * SS, apex[1] - 1.4 * SS, apex[0] + 1.4 * SS, apex[1] + 1.4 * SS],
                     fill=BORG_GLOW)
    elif kind == "assimilated":
        img = draw_federation({"saucer": (6, 10, 9), "secondary": (-4, 6, 3),
                               "nacelles": [(-14, -4, 7, 2.2), (-13, -5, -7, 2.2)], "hull": "#8a9096",
                               "scale": p.get("scale", 0.9)})
        # Borg graft: green tendrils and dark plating
        d = ImageDraw.Draw(img)
        for _ in range(7):
            x, y = rnd.randint(20, 50), rnd.randint(22, 50)
            if img.getpixel((x, y))[3] > 200:
                d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=(40, 44, 46, 255))
                d.point((x, y), fill=(80, 255, 120, 255))
        for _ in range(3):
            x, y = rnd.randint(24, 48), rnd.randint(26, 48)
            d.line([(x, y), (x + rnd.randint(-6, 6), y + rnd.randint(-6, 6))], fill=(70, 220, 100, 255), width=1)
        return img
    out = s.render(light=False)
    return out


DRAWERS = {
    "federation": draw_federation,
    "vidiian": draw_vidiian,
    "bioship": draw_bioship,
    "hologram": draw_hologram,
    "borg": draw_borg,
}


SPRITE_SCALE = 1.22  # global size boost so ships fill the hex like mainline units


def draw_ship(style, params):
    params = dict(params)
    if style == "borg":
        params["scale"] = params.get("scale", 1.0) * 1.12
    elif style == "bioship":  # organic hulls are drawn compact; enlarge them to match the other fleets
        params["scale"] = params.get("scale", 1.0) * SPRITE_SCALE * 1.2
    else:
        params["scale"] = params.get("scale", 1.0) * SPRITE_SCALE
    return DRAWERS[style](params)


# ---------------------------------------------------------------------------
# Terrain
# ---------------------------------------------------------------------------

def hex_mask(size=SIZE):
    m = Image.new("L", (size, size), 0)
    px = m.load()
    poly = [(18, 0), (54, 0), (72, 36), (54, 72), (18, 72), (0, 36)]

    def inside(x, y):
        c = False
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                c = not c
            j = i
        return c

    for y in range(size):
        for x in range(size):
            if inside(x + 0.5, y + 0.5):
                px[x, y] = 255
    return m


MASK = hex_mask()


def noise_field(rnd, size, scale, octaves=3):
    """Cheap fractal noise: blurred random fields at several scales."""
    acc = Image.new("F", (size, size), 0)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cell = max(1, int(scale / (2 ** o)))
        small = Image.new("L", (size // cell + 3, size // cell + 3))
        small.putdata([rnd.randint(0, 255) for _ in range(small.size[0] * small.size[1])])
        big = small.resize((small.size[0] * cell, small.size[1] * cell), Image.BICUBIC).crop((0, 0, size, size))
        accp = acc.load()
        bp = big.load()
        for y in range(size):
            for x in range(size):
                accp[x, y] += bp[x, y] * amp
        total += amp
        amp *= 0.5
    accp = acc.load()
    out = Image.new("L", (size, size))
    op = out.load()
    for y in range(size):
        for x in range(size):
            op[x, y] = int(accp[x, y] / total)
    return out


# Star colours by temperature: mostly white/blue-white, some yellow, a few orange.
STAR_TEMPS = [((205, 218, 255), 0.25), ((240, 244, 255), 0.35), ((255, 244, 225), 0.22),
              ((255, 225, 180), 0.12), ((255, 200, 150), 0.06)]


def _star_colour(rnd):
    r = rnd.random()
    for col, w in STAR_TEMPS:
        if r < w:
            return col
        r -= w
    return STAR_TEMPS[0][0]


def starfield(rnd, size=SIZE):
    """Deep-space background: many faint stars, few bright ones, soft sub-pixel points."""
    img = Image.new("RGBA", (size, size), hexcol("#05070f"))
    # very faint, cool haze so the black is not perfectly flat
    n = noise_field(rnd, size, 24, 2).point(lambda v: max(0, v - 120) // 9)
    tint = Image.new("RGBA", (size, size), (35, 45, 95, 255))
    tint.putalpha(n)
    img = Image.alpha_composite(img, tint)
    S = size * SS
    stars = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(stars)
    bright = []
    for _ in range(rnd.randint(24, 34)):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        m = rnd.random() ** 3.4  # steep fall-off: most stars are faint
        col = _star_colour(rnd)
        a = int(28 + 165 * m)
        r = SS * (0.55 + 0.6 * m)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
        if m > 0.55:
            bright.append((x, y, col, m))
    out = Image.alpha_composite(img, stars.resize((size, size), Image.LANCZOS))
    if bright:  # a soft glow around the few bright stars instead of hard crosses
        glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for x, y, col, m in bright:
            x, y, r = x / SS, y / SS, 1.6 + 1.2 * m
            gd.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(60 * m),))
        out = Image.alpha_composite(out, glow.filter(ImageFilter.GaussianBlur(1.0)))
    return out


def finish_hex(img):
    out = img.copy()
    out.putalpha(ImageChops.multiply(img.split()[3], MASK))
    return out


def cloud_layer(rnd, col, density, scale=18, size=SIZE, edge=0.75):
    n = noise_field(rnd, size, scale, 3)
    cx = cy = size / 2
    a = Image.new("L", (size, size))
    ap, npx = a.load(), n.load()
    for y in range(size):
        for x in range(size):
            r = math.hypot(x - cx, y - cy) / (size / 2)
            fall = 1.0 - max(0.0, r - 0.55) * (1 - edge) / 0.45
            v = (npx[x, y] / 255.0 - (1 - density)) / density
            ap[x, y] = int(max(0.0, min(1.0, v)) * 255 * fall)
    layer = Image.new("RGBA", (size, size), col)
    layer.putalpha(a)
    return layer


def rock(d, rnd, cx, cy, r, base):
    pts = []
    k = rnd.randint(7, 10)
    for i in range(k):
        a = 2 * math.pi * i / k + rnd.uniform(-0.2, 0.2)
        rr = r * rnd.uniform(0.7, 1.15)
        pts.append((cx + rr * math.cos(a), cy + rr * 0.85 * math.sin(a)))
    d.polygon([(x + r * 0.25, y + r * 0.3) for x, y in pts], fill=(0, 0, 0, 120))
    d.polygon(pts, fill=base)
    hi = shade(base, 1.35)
    lo = shade(base, 0.6)
    d.polygon([(cx + (x - cx) * 0.6 - r * 0.2, cy + (y - cy) * 0.6 - r * 0.2) for x, y in pts], fill=hi)
    d.line(pts[k // 2:] + pts[:1], fill=lo, width=max(1, int(r / 3)))
    for _ in range(int(r / 2)):
        x, y = cx + rnd.uniform(-r * 0.5, r * 0.5), cy + rnd.uniform(-r * 0.4, r * 0.4)
        cr = rnd.uniform(0.6, r * 0.2)
        d.ellipse([x - cr, y - cr, x + cr, y + cr], fill=lo)


def terrain_tile(kind, variant):
    rnd = random.Random(zlib.crc32(f"{kind}-{variant}".encode()))
    big = SIZE * SS
    base = starfield(rnd)
    if kind == "space":
        return finish_hex(base)
    if kind in CLOUD_KINDS:
        return finish_hex(base)  # the cloud itself is the soft overlay from cloud_blob()
    if kind in ("asteroids", "dense"):
        return asteroid_tile(kind, variant, 0)
    if kind == "planet":
        return planet_tile(variant, 0)
    if kind in ("castle", "keep"):
        return shipyard_tile(kind, variant)
    if kind == "blackhole":
        return finish_hex(base)  # the black hole itself is the big animated overlay from blackhole_glow()
    if kind == "star":
        return finish_hex(base)  # the star itself is the soft overlay from star_glow()
    if kind == "wormhole":
        return wormhole_tile(0)
    if kind == "trail":
        return finish_hex(base)  # the trail itself is drawn by warp_segment() pieces toward its neighbours
    raise ValueError(kind)


# ---------------------------------------------------------------------------
# Warp trails: very faint blue streaks joining trail hexes, shipyards and planets (like Wesnoth's roads, the
# map engine adds one segment per connected neighbour, so the trail reads as a continuous line)
# ---------------------------------------------------------------------------

WARP_EDGES = {"n": (36, 0), "ne": (63, 18), "se": (63, 54), "s": (36, 72), "sw": (9, 54), "nw": (9, 18)}
WARP_COL = (130, 180, 255)


def warp_segment(direction, alpha=1.0):
    """Half a trail: from the hex centre to the middle of the edge facing `direction` (72x72, transparent)."""
    k = SS
    img = Image.new("RGBA", (SIZE * k, SIZE * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    (x0, y0), (x1, y1) = (36, 36), WARP_EDGES[direction]
    d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=WARP_COL + (int(34 * alpha),), width=int(5 * k))
    # a faint dashed core, like streaks left by passing warp fields
    steps = 6
    for i in range(steps):
        if i % 2:
            continue
        a, b = i / steps, (i + 1) / steps
        d.line([((x0 + (x1 - x0) * a) * k, (y0 + (y1 - y0) * a) * k),
                ((x0 + (x1 - x0) * b) * k, (y0 + (y1 - y0) * b) * k)],
               fill=(200, 225, 255, int(52 * alpha)), width=int(1.4 * k))
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    return img.filter(ImageFilter.GaussianBlur(0.6))


def trail_icon():
    """Help/editor icon: a straight trail through a hex, a little brighter than on the map so it reads."""
    img = starfield(random.Random(zlib.crc32(b"trail-icon")))
    for direction in ("n", "s"):
        seg = warp_segment(direction, alpha=2.2)
        img = Image.alpha_composite(img, seg)
    return finish_hex(img)


# ---------------------------------------------------------------------------
# Wormhole: a turning vortex of blue-violet light with a bright, white-hot throat
# ---------------------------------------------------------------------------

WORMHOLE_FRAMES = 32  # one full turn of the spiral pattern
WORMHOLE_FRAME_MS = 90


def wormhole_tile(frame):
    base = starfield(random.Random(zlib.crc32(b"wormhole-stars")))
    n = SIZE * SS
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / SS + 0.5 / SS
    dx, dy = xx - 36, (yy - 36) * 1.25  # seen slightly from the side, like the black hole's disk
    r = np.hypot(dx, dy) + 1e-3
    theta = np.arctan2(dy, dx)
    phase = 2 * np.pi * frame / WORMHOLE_FRAMES
    # three spiral arms winding in towards the throat, turning over the animation
    arms = 0.5 + 0.5 * np.cos(3 * theta + 7.0 * np.log(r / 4.0) - phase * 3)
    reach = np.clip(1 - (r - 6) / 22.0, 0, 1) ** 1.4  # fades out well inside the hex
    swirl = arms ** 2.2 * reach * np.clip(r / 5.0, 0, 1)
    t = np.clip(r / 24.0, 0, 1)
    col = (np.array([150, 200, 255], np.float32) * (1 - t)[..., None] +
           np.array([150, 70, 220], np.float32) * t[..., None])
    haze = reach * 0.35
    a = np.clip(swirl * 0.95 + haze, 0, 1)
    throat = np.exp(-(r / 4.5) ** 2)  # bright white-blue throat in the middle
    rgb = col * (1 - throat[..., None]) + np.array([235, 245, 255], np.float32) * throat[..., None]
    a = np.maximum(a, throat)
    pulse = 0.9 + 0.1 * np.sin(phase * 2)
    layer = np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255 * pulse, 0, 255)]).astype(np.uint8)
    vortex = Image.fromarray(layer, "RGBA").resize((SIZE, SIZE), Image.LANCZOS)
    img = add_light(base, vortex.filter(ImageFilter.GaussianBlur(1.6)), 0.6)
    img = Image.alpha_composite(img, vortex)
    return finish_hex(img)


# ---------------------------------------------------------------------------
# Planets: lit spheres with textures mapped onto the globe
# ---------------------------------------------------------------------------

PLANET_STYLES = ["earth", "desert", "ice", "gas", "lava", "ocean"]
PLANET_ATMO = {"earth": (110, 170, 255), "desert": (255, 190, 130), "ice": (190, 225, 255),
               "gas": (255, 215, 170), "lava": (255, 110, 50), "ocean": (120, 220, 210)}


def _lerp(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t


def _sample(tex, u, v):
    """Sample a square noise texture (0..1 floats) at u, v in 0..1 (u wraps)."""
    n = tex.shape[0]
    x = (u % 1.0) * (n - 1)
    y = np.clip(v, 0, 1) * (n - 1)
    return ndimage.map_coordinates(tex, [y, x], order=1, mode="wrap")


PLANET_FRAMES = 48  # one full rotation
_PLANET_TEX = {}


def planet_sprite(variant, phase=0.0, size=SIZE):
    """`phase` (0..1) turns the globe about its axis; the light source stays fixed."""
    style = PLANET_STYLES[variant % len(PLANET_STYLES)]
    rnd = random.Random(zlib.crc32(f"planet-{style}".encode()))
    S = size * SS
    R = (17 if style == "gas" else 15) * SS
    cx = cy = S / 2
    yy, xx = np.mgrid[0:S, 0:S] + 0.5
    nx, ny = (xx - cx) / R, (yy - cy) / R
    r2 = nx * nx + ny * ny
    inside = r2 <= 1.0
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    tilt = 0.35
    # rotate the globe a little so features are not aligned with the screen
    ny2 = ny * math.cos(tilt) + nz * math.sin(tilt)
    nz2 = -ny * math.sin(tilt) + nz * math.cos(tilt)
    lat = np.arcsin(np.clip(ny2, -1, 1))
    lon = np.arctan2(nx, nz2) + variant * 1.3 + phase * 2 * math.pi
    lon = (lon + math.pi) % (2 * math.pi) - math.pi
    u, v = lon / (2 * math.pi) + 0.5, lat / math.pi + 0.5
    # noise textures are generated once per style (same sequence every frame) and cached
    calls = iter(range(10))

    def tex(scale, oct=3):
        key = (style, next(calls))
        if key not in _PLANET_TEX:
            t = np.asarray(noise_field(rnd, 128, scale, oct), np.float32) / 255.0
            # make it wrap seamlessly around the globe: cross-fade with a half-width shifted copy
            n = t.shape[1]
            b = np.abs(np.arange(n) / n - 0.5) * 2
            _PLANET_TEX[key] = t * (1 - b) + np.roll(t, n // 2, axis=1) * b
        return _PLANET_TEX[key]
    n1 = _sample(tex(24), u, v)
    n2 = _sample(tex(10), u * 2, v)
    if style == "earth":
        col = _lerp((25, 70, 150), (40, 110, 190), n2)
        land = n1 > 0.53
        col = np.where(land[..., None], _lerp((70, 130, 60), (150, 130, 80), (n1 - 0.53) * 5), col)
        col = np.where((np.abs(lat) > 1.15)[..., None], np.array([235, 240, 250], np.float32), col)
        clouds = np.clip((_sample(tex(8), u * 2, v) - 0.55) * 4, 0, 0.85)
        col = col * (1 - clouds[..., None]) + 245 * clouds[..., None]
    elif style == "desert":
        col = _lerp((150, 95, 55), (225, 175, 110), n1 * 0.7 + n2 * 0.3)
        craters = np.clip((0.3 - _sample(tex(6), u * 3, v)) * 5, 0, 0.5)
        col = col * (1 - craters[..., None] * 0.5)
    elif style == "ice":
        col = _lerp((170, 200, 225), (245, 250, 255), n1)
        cracks = np.abs(_sample(tex(12), u * 2, v) - 0.5) < 0.025
        col = np.where(cracks[..., None], np.array([110, 150, 190], np.float32), col)
    elif style == "gas":
        swirl = _sample(tex(16), u, v) - 0.5
        band = np.sin(lat * 9 + swirl * 3.0)
        col = _lerp((150, 85, 45), (235, 205, 160), band * 0.5 + 0.5)
        col = _lerp(col, (200, 120, 70), np.clip(np.sin(lat * 4 + 1) * 0.3, 0, 1))
        spot = ((lon - 0.6) ** 2 / 0.08 + (lat + 0.35) ** 2 / 0.012) < 1
        col = np.where(spot[..., None], np.array([190, 90, 60], np.float32), col)
    elif style == "lava":
        col = _lerp((35, 20, 18), (75, 45, 35), n2)
        rid = np.abs(n1 - 0.5)
        glow = np.clip((0.06 - rid) / 0.06, 0, 1)
        col = col + glow[..., None] * np.array([255, 120, 30], np.float32)
    else:  # ocean world
        col = _lerp((25, 95, 105), (60, 150, 150), n2)
        islands = n1 > 0.64
        col = np.where(islands[..., None], np.array([180, 170, 110], np.float32), col)
        clouds = np.clip((_sample(tex(8), u * 2, v) - 0.6) * 4, 0, 0.8)
        col = col * (1 - clouds[..., None]) + 240 * clouds[..., None]
    # lighting: soft terminator plus a faint ambient on the night side
    L = np.array([-0.55, -0.55, 0.63])
    L /= np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    shade_k = 0.1 + 0.95 * np.clip(diff * 1.3, 0, 1) ** 0.8
    lit = col * shade_k[..., None]
    if style == "lava":  # lava glows on the night side too
        lit = np.maximum(lit, col * 0.45 * (col[..., 0:1] > 150))
    atmo = np.array(PLANET_ATMO[style], np.float32)
    rim = np.clip(1 - nz, 0, 1) ** 3 * np.clip(diff * 1.5 + 0.15, 0, 1)
    lit = lit + atmo * rim[..., None] * 0.9
    img = np.zeros((S, S, 4), np.float32)
    img[..., :3] = np.clip(lit, 0, 255)
    img[..., 3] = inside * 255
    planet = Image.fromarray(img.astype(np.uint8), "RGBA")
    # thin outer atmosphere halo
    halo_mask = Image.new("L", (S, S), 0)
    hr = R * 1.08
    ImageDraw.Draw(halo_mask).ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=110)
    halo = Image.new("RGBA", (S, S), tuple(int(c) for c in atmo) + (255,))
    halo.putalpha(halo_mask.filter(ImageFilter.GaussianBlur(R * 0.08)))
    out = Image.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 0)), halo)
    if style == "gas":
        ring_back = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ring_front = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        for k, (rr, a) in enumerate([(1.55, 170), (1.45, 120), (1.38, 200), (1.3, 90)]):
            box = [cx - R * rr, cy - R * rr * 0.28, cx + R * rr, cy + R * rr * 0.28]
            col = (225, 205, 165, a)
            ImageDraw.Draw(ring_back).arc(box, 180, 360, fill=col, width=int(SS * 1.2))
            ImageDraw.Draw(ring_front).arc(box, 0, 180, fill=col, width=int(SS * 1.2))
        rot = lambda im: im.rotate(-14, resample=Image.BICUBIC, center=(cx, cy))  # noqa: E731
        out = Image.alpha_composite(out, rot(ring_back))
        out = Image.alpha_composite(out, planet)
        # the planet's shadow falls across the front of the ring
        out = Image.alpha_composite(out, rot(ring_front))
    else:
        out = Image.alpha_composite(out, planet)
    return out.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Asteroid fields: each rock spins (or wobbles) and floats on a small loop
# ---------------------------------------------------------------------------

ASTEROID_FRAMES = 64
_FIELDS = {}


def _asteroid_field(kind, variant):
    """Rock layout for a tile: position, size, shape, craters and motion parameters."""
    key = (kind, variant)
    if key in _FIELDS:
        return _FIELDS[key]
    rnd = random.Random(zlib.crc32(f"{kind}-rocks-{variant}".encode()))
    cols = [hexcol("#7b6a58"), hexcol("#6c6c70"), hexcol("#8a7457"), hexcol("#5f5a55")]
    if kind == "asteroids":
        spots = [(rnd.uniform(16, 56), rnd.uniform(14, 58), rnd.uniform(2, 4.5)) for _ in range(9)]
        spots.append((36 + rnd.uniform(-6, 6), 36 + rnd.uniform(-6, 6), rnd.uniform(6, 8)))
    else:
        spots = [(rnd.uniform(14, 58), rnd.uniform(12, 60), rnd.uniform(3, 6)) for _ in range(10)]
        spots += [(36 + rnd.uniform(-10, 10), 36 + rnd.uniform(-10, 10), rnd.uniform(9, 13)) for _ in range(2)]
    rocks = []
    for x, y, r in spots:
        k = rnd.randint(8, 11)
        shape = [(2 * math.pi * i / k + rnd.uniform(-0.2, 0.2), rnd.uniform(0.72, 1.12)) for i in range(k)]
        craters = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 0.55), rnd.uniform(0.12, 0.25))
                   for _ in range(max(1, int(r / 2.5)))]
        big = r >= 6
        rocks.append(dict(
            x=x, y=y, r=r, col=rnd.choice(cols), shape=shape, craters=craters,
            angle0=rnd.uniform(0, 2 * math.pi),
            # small rocks tumble a full turn per loop (either way); big ones only rock gently
            spin=0 if big else rnd.choice([-1, 1]), wobble=rnd.uniform(0.15, 0.3) if big else 0,
            drift=rnd.uniform(0.6, 1.2) if big else rnd.uniform(1.0, 2.0),
            phase=rnd.uniform(0, 2 * math.pi), squash=rnd.uniform(0.75, 0.95)))
    rocks.sort(key=lambda q: q["y"])
    _FIELDS[key] = (rocks, starfield(random.Random(zlib.crc32(f"{kind}-bg-{variant}".encode()))))
    return _FIELDS[key]


def asteroid_tile(kind, variant, frame):
    rocks, base = _asteroid_field(kind, variant)
    t = frame / ASTEROID_FRAMES * 2 * math.pi
    S = SIZE * SS
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for q in rocks:
        ang = q["angle0"] + q["spin"] * t + q["wobble"] * math.sin(t + q["phase"])
        cx = (q["x"] + q["drift"] * math.cos(t + q["phase"])) * SS
        cy = (q["y"] + q["drift"] * 0.7 * math.sin(t + q["phase"])) * SS
        r = q["r"] * SS

        def pt(a, rr, scale=1.0, dx=0.0, dy=0.0):
            a += ang
            return (cx + dx + rr * r * scale * math.cos(a), cy + dy + rr * r * scale * q["squash"] * math.sin(a))

        outline = [pt(a, rr) for a, rr in q["shape"]]
        base_col = q["col"]
        d.polygon([(x + r * 0.25, y + r * 0.35) for x, y in outline], fill=(0, 0, 0, 110))  # shadow
        d.polygon(outline, fill=shade(base_col, 0.62))  # dark side
        # lit side: the same shape shrunk and nudged toward the light (top-left stays lit while spinning)
        d.polygon([pt(a, rr, 0.82, -r * 0.12, -r * 0.14) for a, rr in q["shape"]], fill=base_col)
        d.polygon([pt(a, rr, 0.45, -r * 0.3, -r * 0.32) for a, rr in q["shape"]], fill=shade(base_col, 1.3))
        for ca, cd, cs in q["craters"]:
            x, y = pt(ca, cd)
            cr = cs * r
            d.ellipse([x - cr, y - cr * 0.8, x + cr, y + cr * 0.8], fill=shade(base_col, 0.55))
            d.arc([x - cr, y - cr * 0.8, x + cr, y + cr * 0.8], 300, 120, fill=shade(base_col, 1.35),
                  width=max(1, int(cr * 0.35)))
    layer = layer.resize((SIZE, SIZE), Image.LANCZOS)
    return finish_hex(Image.alpha_composite(base, layer))


_PLANET_BASE = {}


def planet_tile(variant, frame):
    """One animation frame of a rotating planet over its own starfield."""
    if variant not in _PLANET_BASE:
        _PLANET_BASE[variant] = starfield(random.Random(zlib.crc32(f"planet-{variant}".encode())))
    sprite = planet_sprite(variant, frame / PLANET_FRAMES)
    return finish_hex(Image.alpha_composite(_PLANET_BASE[variant], sprite))


# ---------------------------------------------------------------------------
# Shipyard (castle) and Shipyard Command (keep)
# ---------------------------------------------------------------------------

SHIPYARD_FRAMES = 4
# Shipyard Command: the station turns a quarter turn per loop (it looks the same every 90 degrees),
# with beacons stepping every 2 frames so they blink at the same pace as the plain shipyard.
KEEP_FRAMES = 48
KEEP_FRAME_MS = 175
HEX_CORNERS = [(18, 0), (54, 0), (72, 36), (54, 72), (18, 72), (0, 36)]
_STATION = {}


def _beacons(frame, points, size=SIZE):
    """Navigation beacons: each blinks in a staggered sequence over the animation frames."""
    glow = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    for i, (x, y, col) in enumerate(points):
        on = (i + frame) % SHIPYARD_FRAMES
        bright = [1.0, 0.55, 0.25, 0.55][on]
        r = (1.1 + 0.6 * bright) * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=col[:3] + (int(255 * bright),))
    glow = glow.resize((size, size), Image.LANCZOS)
    return glow


def _station(angle=0.0):
    """A generic orbital station: segmented ring, spokes, hub and docking arms, turned by `angle` degrees.

    The light source stays fixed, so highlights stay top-left as the station turns."""
    key = round(angle, 3)
    if key in _STATION:
        return _STATION[key]
    s = Ship(tilt=angle, scale=1.0, cx=36, cy=36)
    hull = hexcol("#8d96a3")
    dark = shade(hull, 0.6)
    # docking arms, under everything else
    for k in range(4):
        a = math.radians(45 + k * 90)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * r - sa * w, sa * r + ca * w) for r, w in ((6, -1.3), (29, -1.0), (29, 1.0), (6, 1.3))]
        s.poly(pts, shade(hull, 0.85), bevel=1.2)
        s.poly(Ship.ell(ca * 29, sa * 29, 2.2, 2.2, n=16), shade(hull, 0.95), bevel=1.5)
    # habitat ring made of separate modules
    n = 8
    for k in range(n):
        a0 = 2 * math.pi * k / n + 0.02
        a1 = 2 * math.pi * (k + 1) / n - 0.02
        arc = [a0 + (a1 - a0) * t / 6 for t in range(7)]
        pts = [(20 * math.cos(a), 20 * math.sin(a)) for a in arc] + \
              [(14 * math.cos(a), 14 * math.sin(a)) for a in reversed(arc)]
        s.poly(pts, hull if k % 2 else shade(hull, 0.88), bevel=1.6)
    # spokes and hub
    for k in range(4):
        a = math.radians(k * 90)
        ca, sa = math.cos(a), math.sin(a)
        s.poly([(ca * r - sa * w, sa * r + ca * w) for r, w in ((4, -1.2), (14.5, -1.2), (14.5, 1.2), (4, 1.2))],
               shade(hull, 0.9), bevel=1.0)
    s.poly(Ship.ell(0, 0, 7, 7), hull, bevel=3.5)
    s.poly(Ship.ell(0, 0, 3.6, 3.6), shade(hull, 1.12), bevel=2.5)
    for k in range(6):
        a = k * math.pi / 3 + 0.5
        s.line([(4 * math.cos(a), 4 * math.sin(a)), (6.6 * math.cos(a), 6.6 * math.sin(a))], dark, 0.3)
    # windows along the ring
    for k in range(32):
        a = 2 * math.pi * k / 32 + 0.1
        if k % 8 not in (0, 1):
            s.glow_dot(17 * math.cos(a), 17 * math.sin(a), 0.32, (255, 230, 170, 210))
    s.glow_dot(0, 0, 1.1, (150, 210, 255, 230))
    _STATION[key] = s.render(shadow=True)
    return _STATION[key]


def shipyard_tile(kind, frame):
    rnd = random.Random(zlib.crc32(f"{kind}-yard".encode()))
    img = starfield(rnd)
    # faint construction-zone haze so the shipyard reads as a place, not empty space
    img = Image.alpha_composite(img, Image.new("RGBA", (SIZE, SIZE), (70, 110, 170, 22)))
    lights = []
    for i, (x, y) in enumerate(HEX_CORNERS):
        # inset from the corner so neighbouring shipyard hexes show a ring of beacons around each corner
        bx, by = 36 + (x - 36) * 0.8, 36 + (y - 36) * 0.8
        lights.append((bx, by, (255, 190, 90) if i % 2 else (120, 200, 255)))
    if kind == "castle":
        for k in range(6):  # small mid-edge marker lights
            (x0, y0), (x1, y1) = HEX_CORNERS[k], HEX_CORNERS[(k + 1) % 6]
            mx, my = 36 + ((x0 + x1) / 2 - 36) * 0.86, 36 + ((y0 + y1) / 2 - 36) * 0.86
            lights.append((mx, my, (190, 230, 255)))
        blink = frame
    else:
        turn = 90.0 * frame / KEEP_FRAMES
        img = Image.alpha_composite(img, _station(turn))
        for k in range(4):  # docking-arm tip lights turn with the station
            a = math.radians(45 + k * 90 + turn)
            lights.append((36 + 29 * math.cos(a), 36 + 29 * math.sin(a), (255, 80, 60)))
        blink = frame // 2
    b = _beacons(blink, lights)
    img = add_light(img, b.filter(ImageFilter.GaussianBlur(1.6)), 1.0)
    img = add_light(img, b, 0.8)
    return finish_hex(img)


# Even base haze under each cloud terrain, so neighbouring cloud hexes join up.
HAZE = {"nebula": (120, 60, 170, 120), "ion": (26, 60, 84, 160), "plasma": (150, 60, 20, 120),
        "dust": (95, 82, 68, 140)}


def haze(col, size=SIZE):
    return Image.new("RGBA", (size, size), col)


CLOUD_KINDS = ("nebula", "ion", "plasma", "dust")
BLOB = 144  # blob image size: one hex plus a margin that spills into the neighbours
NEBULA_TINTS = [(150, 70, 200, 255), (200, 80, 160, 255), (110, 90, 220, 255)]


def _hex_sdf(size, reach_px=0.0):
    """Signed distance (px) to the edge of a hex centred in a size x size image; negative inside."""
    yy, xx = np.mgrid[0:size, 0:size] + 0.5
    x, y = np.abs(xx - size / 2), np.abs(yy - size / 2)
    return np.maximum(y - 36, x * 0.894 + y * 0.447 - 32.2)


def _ion_storm(rnd):
    """Ion storm: a dark, turbulent storm. Wind-stretched bands swirl across the hex in steel blue and teal,
    threaded with thin glowing cyan filaments of charge (the lightning is animated separately)."""
    n = BLOB
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    # bands: noise stretched 3x along the wind, then swirled by a slow sine warp
    stretched = noise_field(rnd, n, 12, 3).resize((n * 3, n), Image.BICUBIC)
    st = np.asarray(stretched, np.float32) / 255.0
    warp = 7 * np.sin(xx / 17.0 + rnd.uniform(0, 6)) + 4 * np.sin(yy / 11.0 + rnd.uniform(0, 6))
    sx = np.clip((xx * 1.0 + n).astype(int), 0, n * 3 - 1)
    sy = np.clip((yy + warp).astype(int), 0, n - 1)
    bands = st[sy, sx]
    turb = np.asarray(noise_field(rnd, n, 20, 3), np.float32) / 255.0
    body = np.clip((turb - 0.3) / 0.5, 0, 1)
    dark = np.array([26, 58, 82], np.float32)
    steel = np.array([64, 128, 168], np.float32)
    teal = np.array([50, 165, 175], np.float32)
    b = np.clip((bands - 0.42) / 0.3, 0, 1)[..., None]
    rgb = dark * (1 - b) + steel * b
    rgb = rgb * (1 - 0.35 * body[..., None]) + teal * 0.35 * body[..., None] * b
    # charged filaments: thin lines along the band contours
    fil = np.clip(1 - np.abs(bands - 0.55) / 0.018, 0, 1) * (turb > 0.45)
    fil_img = Image.fromarray((fil * 255).astype(np.uint8), "L")
    halo = np.asarray(fil_img.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255.0
    rgb = rgb + np.array([60, 200, 230], np.float32) * halo[..., None] * 0.9
    rgb = rgb * (1 - fil[..., None]) + np.array([185, 250, 255], np.float32) * fil[..., None]
    alpha = np.clip(0.72 + 0.38 * b[..., 0] + 0.3 * body, 0, 1) * 240
    alpha = np.maximum(alpha, fil * 255)
    out = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _nebula_stars(img, rnd, count=7):
    """Young stars glowing inside the nebula gas."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    core = ImageDraw.Draw(img)
    for _ in range(count):
        x, y = rnd.uniform(40, BLOB - 40), rnd.uniform(40, BLOB - 40)
        r = rnd.uniform(2.5, 5)
        gd.ellipse([x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2], fill=(255, 190, 245, 110))
        core.ellipse([x - 0.9, y - 0.9, x + 0.9, y + 0.9], fill=(255, 245, 255, 255))
    return add_light(img, glow.filter(ImageFilter.GaussianBlur(3)), 1.0)


def cloud_blob(kind, variant, reach=18.0):
    """A soft cloud centred on a hex: dense inside, ~75% at the hex edge, gone `reach` px beyond it."""
    rnd = random.Random(zlib.crc32(f"{kind}-blob-{variant}".encode()))
    img = Image.new("RGBA", (BLOB, BLOB), HAZE[kind])
    layers = []
    if kind == "nebula":
        # luminous, soft and wispy: violet gas with bright pink-white wisps
        layers = [(NEBULA_TINTS[variant % 3], 0.85, 24), ((235, 140, 230, 255), 0.5, 14),
                  ((255, 215, 250, 255), 0.22, 8)]
    elif kind == "ion":
        img = Image.alpha_composite(img, _ion_storm(rnd))
    elif kind == "plasma":
        layers = [((220, 90, 30, 255), 0.8, 18), ((255, 200, 80, 255), 0.4, 9)]
    else:  # dust: thick, matte, brownish-grey
        tints = [(122, 104, 84, 255), (110, 100, 92, 255), (130, 108, 80, 255)]
        layers = [(tints[variant % 3], 0.9, 20), ((165, 145, 120, 255), 0.5, 10), ((60, 50, 42, 255), 0.4, 14)]
    for col, density, scale in layers:
        img = Image.alpha_composite(img, cloud_layer(rnd, col, density, scale, size=BLOB, edge=1.0))
    if kind == "nebula":
        img = _nebula_stars(img, rnd)
    if kind == "dust":
        # fine grit catching the starlight
        d = ImageDraw.Draw(img)
        for _ in range(260):
            x, y = rnd.uniform(0, BLOB), rnd.uniform(0, BLOB)
            v = rnd.randint(150, 225) if rnd.random() < 0.6 else rnd.randint(35, 60)
            d.point((x, y), fill=(v, int(v * 0.9), int(v * 0.78), 255))
    arr = np.asarray(img).astype(np.float32)
    arr[..., 3] *= _blob_fade(rnd, reach)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def _blob_fade(rnd, reach=18.0):
    """Alpha mask: dense inside the hex, fading out past its (noise-wobbled) border."""
    wobble = np.asarray(noise_field(rnd, BLOB, 16, 2), np.float32) / 255.0 - 0.5
    sdf = _hex_sdf(BLOB) + wobble * 22
    inside = np.clip(0.75 + (-sdf) / 40.0, 0.75, 1.0)
    outside = 0.75 * np.clip(1 - sdf / reach, 0, 1) ** 1.6
    return np.where(sdf <= 0, inside, outside)


# ---- star: smooth disc plus a corona that fades out over the neighbouring hexes ----

def star_glow(disc_r=14.0):
    c = BLOB / 2
    yy, xx = np.mgrid[0:BLOB, 0:BLOB] + 0.5
    r = np.hypot(xx - c, yy - c)
    # corona: bright near the disc, ~30% at the hex edge, gone well before the image border
    corona = np.clip(1.15 * np.exp(-np.clip(r - disc_r, 0, None) / 16.0), 0, 1)
    corona *= np.clip((68 - r) / 16.0, 0, 1)
    t = np.clip((r - disc_r) / 40.0, 0, 1)[..., None]
    corona_col = np.array([255, 242, 205], np.float32) * (1 - t) + np.array([255, 170, 80], np.float32) * t
    # disc: limb darkening, fine granulation, anti-aliased edge
    nz = np.sqrt(np.clip(1 - (r / disc_r) ** 2, 0, 1))
    gran = periodic_noise(77, BLOB, 3) - 0.5
    disc_col = np.array([255, 248, 222], np.float32) * (0.72 + 0.28 * nz)[..., None]
    disc_col = disc_col * (1 + gran[..., None] * 0.12) - np.array([0, 25, 70], np.float32) * (1 - nz)[..., None]
    disc_a = np.clip(disc_r + 0.5 - r, 0, 1)
    rgb = corona_col * (1 - disc_a[..., None]) + disc_col * disc_a[..., None]
    alpha = np.maximum(corona, disc_a)
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255])
    return Image.fromarray(out.astype(np.uint8), "RGBA")


# ---- black hole: a large animated overlay spilling well over the neighbouring hexes ----

BH_SIZE = 216  # reaches across the neighbouring hexes and into the next ring
BH_FRAMES = 36  # one full turn of the accretion disk
BH_FRAME_MS = 110
_BH_TEX = {}


def blackhole_glow(frame):
    """Accretion disk (tilted, turning, brighter on its approaching side), the far side of the disk lensed into
    an arc over and under the hole, a thin photon ring, and a black event horizon with the near side of the
    disk passing in front of it."""
    k = 2  # supersampling
    n = BH_SIZE * k
    c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx, dy = (xx - c) / k, (yy - c) / k
    if "tex" not in _BH_TEX:
        _BH_TEX["tex"] = periodic_noise(359, 256, 5)
    tex = _BH_TEX["tex"]
    # disk, seen nearly edge-on
    ey = dy / 0.36
    rd = np.hypot(dx, ey)
    ang = np.arctan2(ey, dx)
    r_in, r_out = 22.0, 104.0
    t = np.clip((rd - r_in) / (r_out - r_in), 0, 1)
    inside = (rd > r_in) & (rd < r_out)
    u = ((ang / (2 * np.pi) + frame / BH_FRAMES) * 256).astype(int) % 256
    v = (np.log(np.maximum(rd, 1)) * 46).astype(int) % 256
    streaks = 0.45 + 0.55 * tex[v, u]
    doppler = 1.0 - 0.35 * np.cos(ang)  # the side turning towards us is brighter
    disk_i = np.clip(1.7 * (1 - t) ** 1.1 * np.clip((rd - r_in) / 3.0, 0, 1) * streaks * doppler, 0, 1) * inside
    hot, warm, cool = (np.array(c_, np.float32) for c_ in ((255, 246, 222), (255, 150, 55), (150, 40, 22)))
    tc = t[..., None]
    disk_rgb = np.where(tc < 0.35, hot + (warm - hot) * (tc / 0.35), warm + (cool - warm) * ((tc - 0.35) / 0.65))
    # far side of the disk bent over the hole by gravity, and the photon ring
    rl = np.hypot(dx, dy)
    pole = np.abs(np.sin(np.arctan2(dy, dx)))
    arc = np.exp(-((rl - 24) / 6.5) ** 2) * (0.45 + 0.55 * pole)
    arc *= 0.8 + 0.2 * tex[(rl * 6).astype(int) % 256, ((np.arctan2(dy, dx) / (2 * np.pi) + frame / BH_FRAMES) * 256).astype(int) % 256]
    ring = np.exp(-((rl - 17.2) / 1.0) ** 2)
    horizon = np.clip(16.2 - rl, 0, 1)
    glow = np.exp(-np.maximum(rl - 17, 0) / 34.0) * 0.3  # faint warm haze around it all
    out_rgb = np.zeros((n, n, 3), np.float32)
    out_a = np.zeros((n, n), np.float32)

    def over(rgb, a):
        nonlocal out_rgb, out_a
        a = np.clip(a, 0, 1)
        out_rgb = rgb * a[..., None] + out_rgb * (1 - a[..., None])
        out_a = a + out_a * (1 - a)

    back = disk_i * (dy < 0)
    front = disk_i * (dy >= 0)
    over(np.broadcast_to(np.array([255, 120, 60], np.float32), (n, n, 3)), glow)
    over(disk_rgb, back)
    over(np.broadcast_to(hot, (n, n, 3)) * 0.6 + warm * 0.4, arc)
    over(np.broadcast_to(np.array([255, 250, 235], np.float32), (n, n, 3)), ring)
    over(np.zeros((n, n, 3), np.float32), horizon)
    over(disk_rgb, front)
    img = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_a * 255]).astype(np.uint8), "RGBA")
    return img.resize((BH_SIZE, BH_SIZE), Image.LANCZOS)


def blackhole_icon():
    """Help/editor icon: the whole black hole, shrunk to fit one hex."""
    img = starfield(random.Random(zlib.crc32(b"blackhole-icon")))
    glow = blackhole_glow(0).resize((SIZE, SIZE), Image.LANCZOS)
    return finish_hex(Image.alpha_composite(img, glow))


def star_icon():
    img = starfield(random.Random(zlib.crc32(b"star-icon")))
    o = (BLOB - SIZE) // 2
    return finish_hex(Image.alpha_composite(img, star_glow().crop((o, o, o + SIZE, o + SIZE))))


# ---- animated plasma: gas layers drifting past each other on seamless noise ----

PLASMA_FRAMES = 32
_PLASMA = {}


def periodic_noise(seed, size, scale):
    """Smooth noise that tiles seamlessly (made in frequency space, so it wraps by construction)."""
    rs = np.random.RandomState(seed)
    white = rs.rand(size, size)
    f = np.fft.fftfreq(size)
    fx, fy = np.meshgrid(f, f)
    lowpass = np.exp(-(fx ** 2 + fy ** 2) * (scale ** 2) * 2.5)
    n = np.real(np.fft.ifft2(np.fft.fft2(white) * lowpass))
    n2 = np.real(np.fft.ifft2(np.fft.fft2(rs.rand(size, size)) * np.exp(-(fx ** 2 + fy ** 2) * (scale / 2.2) ** 2 * 2.5)))
    n = n / n.std() + 0.5 * n2 / n2.std()
    return (n - n.min()) / (n.max() - n.min())


def plasma_blob(variant, frame):
    if variant not in _PLASMA:
        rnd = random.Random(zlib.crc32(f"plasma-blob-{variant}".encode()))
        _PLASMA[variant] = (periodic_noise(100 + variant, BLOB, 18), periodic_noise(200 + variant, BLOB, 10),
                            periodic_noise(300 + variant, BLOB, 6), _blob_fade(rnd))
    n1, n2, n3, fade = _PLASMA[variant]
    t = frame / PLASMA_FRAMES * 2 * math.pi
    # each layer swirls around its own small circle (a few px per loop), in different
    # directions and phases, so the gas churns gently and the loop is seamless
    a = ndimage.shift(n1, (5 * math.sin(t), 5 * math.cos(t)), mode="wrap", order=1)
    b = ndimage.shift(n2, (4 * math.cos(t + 1.0), -4 * math.sin(t + 1.0)), mode="wrap", order=1)
    c = ndimage.shift(n3, (3 * math.sin(2 * t + 2.0), 3 * math.cos(2 * t + 2.0)), mode="wrap", order=1)
    out = np.zeros((BLOB, BLOB, 4), np.float32)
    out[..., :3] = HAZE["plasma"][:3]
    alpha = np.full((BLOB, BLOB), HAZE["plasma"][3] / 255.0, np.float32)

    def over(col, amount):
        nonlocal alpha
        amount = np.clip(amount, 0, 1)
        out[..., :3] = out[..., :3] * (1 - amount[..., None]) + np.array(col, np.float32) * amount[..., None]
        alpha = alpha + amount * (1 - alpha)

    over((220, 90, 30), (a - 0.2) / 0.8)
    over((255, 200, 80), (b - 0.6) / 0.4)
    over((255, 240, 170), ((c - 0.72) / 0.28) * 0.8)  # bright filaments
    out[..., 3] = alpha * fade * 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# ---- animated lightning in ion storms ----

ION_FRAMES = 40
# per variant: frames where a strike begins
ION_STRIKES = [[3], [9, 27], [18, 21]]


def _bolt_path(rnd):
    x, y = rnd.uniform(24, 48), rnd.uniform(12, 24)
    pts = [(x, y)]
    for _ in range(rnd.randint(5, 7)):
        x += rnd.uniform(-5, 5)
        y += rnd.uniform(3, 6)
        pts.append((x, y))
    branch = None
    if rnd.random() < 0.7:
        i = rnd.randrange(1, len(pts) - 2)
        bx, by = pts[i]
        branch = [(bx, by)]
        for _ in range(3):
            bx += rnd.uniform(2, 6) * rnd.choice([-1, 1])
            by += rnd.uniform(2, 4)
            branch.append((bx, by))
    return pts, branch


def ion_bolt_frame(variant, frame):
    """Transparent overlay: mostly empty, with a strike that flashes and fades over a few frames."""
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for k, start in enumerate(ION_STRIKES[variant % len(ION_STRIKES)]):
        age = (frame - start) % ION_FRAMES
        if age > 3:
            continue
        strength = [1.0, 0.55, 0.85, 0.3][age]  # strike, dim, re-strike flicker, fade
        rnd = random.Random(zlib.crc32(f"ion-strike-{variant}-{k}".encode()))
        pts, branch = _bolt_path(rnd)
        # the flash lights up the surrounding cloud
        flash = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        ImageDraw.Draw(flash).ellipse([mx - 20, my - 20, mx + 20, my + 20], fill=(110, 220, 255, int(90 * strength)))
        img = Image.alpha_composite(img, flash.filter(ImageFilter.GaussianBlur(8)))
        glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for path in [pts] + ([branch] if branch else []):
            gd.line(path, fill=(120, 225, 255, int(230 * strength)), width=3)
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(1.4)))
        d = ImageDraw.Draw(img)
        d.line(pts, fill=(235, 245, 255, int(255 * strength)), width=1)
        if branch:
            d.line(branch, fill=(210, 230, 255, int(200 * strength)), width=1)
    return finish_hex(img)


def cloud_icon(kind):
    """Help/editor icon: the cloud over a starfield, cut to one hex."""
    img = starfield(random.Random(zlib.crc32(f"{kind}-icon".encode())))
    o = (BLOB - SIZE) // 2
    img = Image.alpha_composite(img, cloud_blob(kind, 0).crop((o, o, o + SIZE, o + SIZE)))
    return finish_hex(img)


def ion_bolts(variant):
    """Lightning drawn above the ion storm cloud."""
    rnd = random.Random(zlib.crc32(f"ion-bolt-{variant}".encode()))
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for _ in range(2):
        x, y = rnd.uniform(20, 52), rnd.uniform(14, 30)
        pts = [(x, y)]
        for _ in range(5):
            x += rnd.uniform(-5, 5)
            y += rnd.uniform(3, 6)
            pts.append((x, y))
        glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        ImageDraw.Draw(glow).line(pts, fill=(120, 180, 255, 200), width=3)
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(1.5)))
        ImageDraw.Draw(img).line(pts, fill=(225, 240, 255, 255), width=1)
    return finish_hex(img)


def terrain_type_icon(kind, size):
    """Small icon for the Help movement tables (icons/terrain/terrain_type_<id>.png)."""
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, r = S / 2, S * 0.36
    if kind == "planet":
        d.ellipse([c - r, c - r, c + r, c + r], fill=(70, 130, 210, 255))
        d.ellipse([c - r * 0.5, c - r * 0.6, c + r * 0.3, c + r * 0.1], fill=(90, 170, 90, 255))
        d.ellipse([c - r * 1.1, c - r * 0.25, c + r * 1.1, c + r * 0.25], outline=(230, 220, 180, 255),
                  width=max(1, S // 16))
    else:  # shipyard: a ring of beacons
        for k in range(6):
            a = k * math.pi / 3
            x, y = c + r * math.cos(a), c + r * math.sin(a)
            q = S * 0.09
            d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 200, 100, 255) if k % 2 else (130, 200, 255, 255))
        q = S * 0.14
        d.ellipse([c - q, c - q, c + q, c + q], outline=(200, 210, 225, 255), width=max(1, S // 14))
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Projectiles, halos, icons, time-of-day
# ---------------------------------------------------------------------------

def projectile_ball(col, r=4, size=24):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S / 2
    for k in range(10, 0, -1):
        rr = r * SS * (0.4 + k * 0.16)
        a = int(255 * (1 - k / 11) ** 1.2)
        d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=col[:3] + (a,))
    rr = r * SS * 0.45
    d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=(255, 255, 255, 255))
    return img.resize((size, size), Image.LANCZOS)


def projectile_bolt(col, length=26, width=3, diagonal=False, size=40):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S / 2
    L = length * SS / 2
    # 'n' version points up; 'ne' version diagonal.
    if diagonal:
        dx, dy = L * 0.707, -L * 0.707
    else:
        dx, dy = 0, -L
    d.line([(c - dx, c - dy), (c + dx, c + dy)], fill=col[:3] + (150,), width=int(width * SS * 2))
    d.line([(c - dx, c - dy), (c + dx, c + dy)], fill=col[:3] + (255,), width=int(width * SS))
    d.line([(c - dx * 0.8, c - dy * 0.8), (c + dx, c + dy)], fill=(255, 255, 255, 255), width=max(1, int(width * SS * 0.4)))
    img = img.resize((size, size), Image.LANCZOS)
    return img.filter(ImageFilter.GaussianBlur(0.4))


def halo_flash(col, r=14, size=48):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2
    for k in range(12, 0, -1):
        rr = r * k / 12
        a = int(220 * (1 - k / 13))
        d.ellipse([c - rr, c - rr, c + rr, c + rr], fill=col[:3] + (a,))
    return img.filter(ImageFilter.GaussianBlur(1.0))


def explosion_frames(n=6, size=72):
    frames = []
    rnd = random.Random(7)
    puffs = [(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(5, 10)) for _ in range(10)]
    for f in range(n):
        t = (f + 1) / n
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for px, py, pr in puffs:
            r = pr * (0.4 + t * 1.3)
            x, y = 36 + px * (0.5 + t), 36 + py * (0.5 + t)
            fade = int(255 * (1 - t) ** 0.8)
            heat = 1 - t
            col = (255, int(120 + 120 * heat), int(30 + 150 * heat ** 2), fade)
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
            if t < 0.5:
                d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=(255, 255, 230, fade))
        for k in range(12):
            a = k * math.pi / 6 + f * 0.1
            r0, r1 = 8 + t * 20, 12 + t * 26
            d.line([(36 + r0 * math.cos(a), 36 + r0 * math.sin(a)), (36 + r1 * math.cos(a), 36 + r1 * math.sin(a))],
                   fill=(255, 220, 160, int(200 * (1 - t))), width=1)
        frames.append(img.filter(ImageFilter.GaussianBlur(0.8)))
    return frames


ICON_BG = hexcol("#101626")


def attack_icon(kind, col):
    size = 60
    S = size * SS
    img = Image.new("RGBA", (S, S), ICON_BG)
    d = ImageDraw.Draw(img)
    rnd = random.Random(zlib.crc32(kind.encode()))
    for _ in range(30):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        d.ellipse([x - SS / 2, y - SS / 2, x + SS / 2, y + SS / 2], fill=(200, 210, 255, rnd.randint(60, 200)))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    c = col[:3]
    if kind == "beam":
        g.line([(6 * SS, 54 * SS), (54 * SS, 6 * SS)], fill=c + (255,), width=6 * SS)
        g.line([(6 * SS, 54 * SS), (54 * SS, 6 * SS)], fill=(255, 255, 255, 255), width=2 * SS)
    elif kind == "bolt":
        for k in range(3):
            o = (k - 1) * 12 * SS
            g.line([(12 * SS + o, 48 * SS), (30 * SS + o, 30 * SS)], fill=c + (255,), width=5 * SS)
            g.line([(12 * SS + o, 48 * SS), (30 * SS + o, 30 * SS)], fill=(255, 255, 255, 255), width=2 * SS)
    elif kind in ("ball", "torpedo"):
        g.ellipse([22 * SS, 14 * SS, 46 * SS, 38 * SS], fill=c + (255,))
        g.ellipse([29 * SS, 21 * SS, 39 * SS, 31 * SS], fill=(255, 255, 255, 255))
        g.line([(8 * SS, 52 * SS), (28 * SS, 32 * SS)], fill=c + (140,), width=5 * SS)
    elif kind == "tractor":
        for k in range(4):
            r = (6 + k * 6) * SS
            g.arc([30 * SS - r, 30 * SS - r, 30 * SS + r, 30 * SS + r], 200, 340, fill=c + (255 - k * 40,), width=3 * SS)
        g.polygon([(20 * SS, 52 * SS), (40 * SS, 52 * SS), (30 * SS, 28 * SS)], fill=c + (120,))
    elif kind == "ram":
        g.polygon([(10 * SS, 50 * SS), (40 * SS, 20 * SS), (50 * SS, 10 * SS), (44 * SS, 30 * SS)], fill=(200, 200, 210, 255))
        for k in range(6):
            a = k * math.pi / 3
            g.line([(46 * SS, 14 * SS), ((46 + 10 * math.cos(a)) * SS, (14 + 10 * math.sin(a)) * SS)],
                   fill=c + (255,), width=2 * SS)
    elif kind == "boarding":
        # crossed blades
        for sgn in (1, -1):
            x0, x1 = (12, 48) if sgn > 0 else (48, 12)
            g.line([(x0 * SS, 50 * SS), (x1 * SS, 12 * SS)], fill=(220, 220, 230, 255), width=4 * SS)
            g.arc([(x1 - 10) * SS, 6 * SS, (x1 + 10) * SS, 26 * SS], 0, 360, fill=c + (255,), width=2 * SS)
    elif kind == "assimilate":
        for k in range(6):
            x = 12 + k * 7
            g.line([(x * SS, 52 * SS), ((x + rnd.randint(-6, 6)) * SS, 12 * SS)], fill=c + (255,), width=2 * SS)
        g.rectangle([22 * SS, 22 * SS, 38 * SS, 38 * SS], outline=c + (255,), width=2 * SS)
    elif kind == "pulse":
        for k in range(3):
            r = (8 + k * 8) * SS
            g.ellipse([30 * SS - r, 30 * SS - r, 30 * SS + r, 30 * SS + r], outline=c + (255 - k * 60,), width=3 * SS)
    glow = glow.resize((size, size), Image.LANCZOS)
    img = img.resize((size, size), Image.LANCZOS)
    img = add_light(img, glow.filter(ImageFilter.GaussianBlur(2)), 0.9)
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size - 1, size - 1], outline=(120, 140, 180, 255))
    return img


TOD_W = 110  # fits the LCARS theme's time-of-day box


def tod_image(sky, sun, label_glow, flare=0.0):
    w, h = TOD_W, 39
    img = Image.new("RGBA", (w, h), hexcol(sky[0]))
    d = ImageDraw.Draw(img)
    top, bot = hexcol(sky[0]), hexcol(sky[1])
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    rnd = random.Random(zlib.crc32("".join(sky).encode()))
    for _ in range(40):
        d.point((rnd.uniform(0, w), rnd.uniform(0, h)), fill=(255, 255, 255, rnd.randint(60, 220)))
    if sun:
        x, y, r, col = sun
        x = x * w / 125  # positions were laid out on the original 125px-wide image
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        g = ImageDraw.Draw(glow)
        for k in range(10, 0, -1):
            rr = r * (1 + k * 0.35 * (1 + flare))
            g.ellipse([x - rr, y - rr, x + rr, y + rr], fill=hexcol(col)[:3] + (int(200 * (1 - k / 11)),))
        img = add_light(img, glow.filter(ImageFilter.GaussianBlur(1.5)), 1.0)
        d = ImageDraw.Draw(img)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 230, 255))
    if label_glow:
        n = cloud_layer(rnd, hexcol(label_glow), 0.5, 10, size=125).crop((0, 0, w, h))
        img = Image.alpha_composite(img, n)
    d = ImageDraw.Draw(img)
    # planet horizon
    d.ellipse([-30, 30, w + 30, 120], fill=(12, 16, 28, 255), outline=(90, 140, 220, 255))
    return img
