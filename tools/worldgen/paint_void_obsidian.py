"""Hand-designed obsidian textures for void_obsidian and its whole building family (minecraft-texture-crafter skill).
Usage: python -I tools/worldgen/paint_void_obsidian.py <project> [--apply] [--base]

Without --apply only the previews are written (build/previews/void_obsidian_paint.png: current vs new, tilings;
build/previews/void_obsidian_paint/<name>.png for the audit script).
With --apply the textures are backed up to .texture_backups/<stamp>_void_obsidian/ and written through tools/art_guard.py.
The plain block (textures/block/void_obsidian/void_obsidian.png, the imported original art) is only replaced with --base;
the bricks and chiseled bricks were made by the recolor pipeline (recolor_manifest.json, unchanged since) and are repainted,
their manifest entries removed.

Material brief:
  1. Identity: void_obsidian is the shell of the soul crystal geodes deep in the void stone (build_the_sift.py soul_geode),
     plus its bricks, chiseled bricks, polished, tiles, cracked forms, smooth and pillar (VoidObsidianFamily.java).
     Deep and cold: the shared dark is a blue-black, the light a violet sheen; the only warm-ish note is the magenta peak.
  2. Physical: volcanic glass - hard, brittle, no grain at all; it breaks with conchoidal (shell-shaped) fractures whose
     rib marks are concentric curved ridges, and it has a glassy lustre: a near-black body with sharp, bright, curved
     highlights (high contrast for a dark block). "Void": the glass is so dark it reads as depth - no accent colour at all
     (user, 2026-11-25: no cyan), only the violet sheen on its fracture ridges.
  3. Real-world analogues: rainbow / sheen obsidian (violet sheen bands from aligned nano-inclusions) and the conchoidal
     fracture of knapped obsidian (concentric ripples); 
     Worked obsidian: Mesoamerican polished obsidian mirrors (polished, smooth) and flow-banded obsidian (smooth, pillar).
  4. Vanilla anchors: block/obsidian (density, purple-black hue track) and crying_obsidian (a bright accent on the same
     body); bricks from resin_bricks (4 courses x 4 px, 8 px bricks staggered by 4, a glaze highlight on every brick -
     vanilla_building_patterns.md: glassy volcanic rock); tiles as 2 x 2 glass plates (obsidian cannot be split into
     slate tiles); polished like polished_blackstone (no frame) but a mirror; smooth like smooth_stone (framed panel);
     pillar like quartz_pillar; chiseled like chiseled_polished_blackstone (frame + relief head).
Chiseled head: the Echo Golem - the geodes hold soul crystal, and the golem's head is a soul crystal cube with two ear
plates and a small face below it; the crystal is carved in the obsidian's own violet (a lit facet in a dark recess).

Palette: seven steps, > 70 % of the pixels in #5-#7; no accent colour.
Light steps lean warm (towards magenta), dark steps cool (towards blue) with rising saturation (glass = reflective).
"""
import colorsys, datetime, json, math, random, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P = Path(sys.argv[1]).resolve()
APPLY, BASE = "--apply" in sys.argv, "--base" in sys.argv
A = P / "src/main/resources/assets/pysift"
T = A / "textures/block"
sys.path.insert(0, str(P / "tools"))
import art_guard

C1, C2, C3, C4, C5, C6, C7 = range(7)
# (hue, saturation, target luminance) per step
STEPS = [(294, 0.36, 0.300), (282, 0.48, 0.215), (271, 0.55, 0.160), (262, 0.60, 0.118), (255, 0.64, 0.088),
         (247, 0.70, 0.061), (238, 0.76, 0.038)]


def lum(rgb): return (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255


def palette():
    out = []
    for h, s, target in STEPS:
        lo, hi = 0.0, 1.0
        for _ in range(40):
            v = (lo + hi) / 2
            rgb = tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h / 360, s, v))
            lo, hi = (v, hi) if lum(rgb) < target else (lo, v)
        out.append(rgb)
    return out


class Canvas:
    def __init__(self, fill=C5):
        self.px = [[fill] * 16 for _ in range(16)]

    def set(self, x, y, c): self.px[y % 16][x % 16] = c
    def get(self, x, y): return self.px[y % 16][x % 16]

    def image(self, pal):
        img = Image.new("RGB", (16, 16))
        img.putdata([pal[self.px[y][x]] for y in range(16) for x in range(16)])
        return img


BLOBS = [((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 0), (0, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 0), (0, 1), (1, 1)),
         ((0, 0), (1, 0), (2, 0)), ((1, 0), (0, 1), (1, 1), (2, 1))]
ALL = [(x, y) for x in range(16) for y in range(16)]


def mottle(c, rnd, cells, colours, base_max=0.4, base=C5):
    """2-4 px clusters of the given steps until the base colour covers at most base_max of the cells."""
    cells = set(cells)
    for p in cells:
        c.set(*p, base)
    keys, weights = zip(*colours.items())
    for _ in range(800):
        if sum(1 for p in cells if c.get(*p) == base) <= base_max * len(cells):
            break
        x, y = rnd.choice(sorted(cells))
        col = rnd.choices(keys, weights)[0]
        for dx, dy in rnd.choice(BLOBS):
            q = ((x + dx) % 16, (y + dy) % 16)
            if q in cells and c.get(*q) == base:
                c.set(*q, col)


def wrap(d): return (d + 8) % 16 - 8


def ripples(c, cx, cy, radii, peak=C1, span=(140, 310), clip=None, wobble=0.0):
    """Conchoidal rib marks: concentric arcs around an impact point (cx, cy), only on the side facing the top-left light.
    Each arc: a lit ridge (#1 at the 225 deg peak of the first ring, #2 near it, #3 at the ends), a #6 groove on its inner
    (bottom-right, shaded) side and a #4 cushion on its outer side. Wraps around the tile; clip limits it to a cell set."""
    lo, hi = span
    for k, r in enumerate(radii):
        for x, y in ALL:
            if clip is not None and (x, y) not in clip:
                continue
            dx, dy = wrap(x - cx), wrap(y - cy)
            d = math.hypot(dx + 0.5, dy + 0.5)
            a = math.degrees(math.atan2(dy + 0.5, dx + 0.5)) % 360
            if not lo <= a <= hi:
                continue
            off = abs(a - 225)
            d += wobble * math.sin(math.radians(a) * 3 + r)         # rib marks are never perfect circles
            if abs(d - r) < 0.55:
                c.set(x, y, (peak if k == 0 else C2) if off < 22 else C2 if off < 50 else C3)
            elif r - 1.45 < d <= r - 0.55 and off < 70:
                c.set(x, y, C6)
            elif r + 0.55 <= d < r + 1.2 and off < 60 and c.get(x, y) in (C5, C6, C7):
                c.set(x, y, C4)


def obsidian(rnd):
    """Natural void obsidian: a blue-black glass body (#5 with #6 / #4 clusters and #7 depth pockets), three conchoidal
    fracture scallops of different sizes whose rib marks wrap across the tile edges, with nothing else in it."""
    c = Canvas()
    mottle(c, rnd, ALL, {C6: 6, C4: 3, C7: 2}, base_max=0.36)
    ripples(c, 5, 6, (3.0, 5.6), span=(150, 300), wobble=0.45)
    ripples(c, 13, 13, (2.4,), peak=C2, span=(160, 290), wobble=0.3)
    ripples(c, 14, 3, (1.7,), peak=C3, span=(170, 280))
    return c


def bricks(rnd, offsets=(0, 4, 0, 4), cracked=False):
    """Obsidian bricks (vanilla resin_bricks): four 4 px courses of 8 px bricks, staggered by 4; #7 mortar on the bottom row
    and right column of every brick. Each brick: lit #2 top edge, #3 left edge, its own body tone (#4 / #5) with #5-#6
    clusters, a #6 buffer along the bottom right, and a glaze highlight - a 3 px 45 deg streak (#1 peak, #2, #3) that
    sits in a different spot on every brick, like light on cut glass."""
    c = Canvas()
    for course, off in enumerate(offsets):
        y0 = course * 4
        for b in range(2):
            x0 = off + b * 8
            body = (C5, C4)[(course + b) % 2]
            cells = [((x0 + i) % 16, y0 + j) for i in range(7) for j in range(3)]
            mottle(c, rnd, cells, {C6: 3, C4 if body == C5 else C5: 3}, base_max=0.45, base=body)
            for i in range(7):
                c.set(x0 + i, y0, C3 if i in (0, 6) else C2)               # lit top edge
                c.set(x0 + i, y0 + 2, C6 if i >= 3 else c.get(x0 + i, y0 + 2))
            c.set(x0, y0 + 1, C3)                                          # lit left edge
            c.set(x0, y0 + 2, C4)
            c.set(x0 + 6, y0 + 1, C6)                                      # shadow buffer on the right
            c.set(x0 + 6, y0 + 2, C6)
            g = 1 + (course * 3 + b * 2) % 4                               # glaze streak position
            c.set(x0 + g, y0 + 2, C3)
            c.set(x0 + g + 1, y0 + 1, C2)
            c.set(x0 + g + 2, y0, C1)
            for j in range(4):
                c.set(x0 + 7, y0 + j, C7)
            for i in range(8):
                c.set(x0 + i, y0 + 3, C7)
    if cracked:
        # glass breaks radially: three cracks out of an impact point, each with a #3 lit lip on its lower-right side
        for x, y, path in ((5, 5, "rrdrdd"), (5, 5, "luul"), (5, 5, "dldd"), (12, 10, "rdrd"), (12, 10, "ulu")):
            for step in path:
                x += {"r": 1, "l": -1}.get(step, 0)
                y += {"d": 1, "u": -1}.get(step, 0)
                c.set(x, y, C7)
                if c.get(x + 1, y + 1) not in (C7,):
                    c.set(x + 1, y + 1, C3 if c.get(x + 1, y + 1) in (C2, C1) else C6)
        c.set(5, 5, C7)
        c.set(12, 10, C7)
        ripples(c, 1, 9, (1.6,), peak=C2, clip={(x, y) for x in range(0, 3) for y in range(8, 11)})   # chipped corner
    return c


HEAD = [  # Echo Golem: 12 x 10 relief (x 2..13, y 3..12), mirror symmetric. # relief, c crystal halo, g crystal core,
    # E carved eye
    "...######...",
    "...#cccc#...",
    "##.#cggc#.##",
    "##.#cggc#.##",
    "##.#cccc#.##",
    ".#.######.#.",
    "..########..",
    "..##E##E##..",
    "..########..",
    "...######...",
]


def chiseled(rnd):
    """Chiseled obsidian bricks (vanilla chiseled_polished_blackstone): 1 px bevel frame, a lit band + groove at the top and
    a groove + lit band at the bottom, and the Echo Golem's head in relief - its crystal cube a lit violet facet in a dark recess, ear plates either side, two carved eyes in the face."""
    c = Canvas()
    mottle(c, rnd, [(x, y) for x in range(1, 15) for y in range(3, 13)], {C6: 6, C4: 2}, base_max=0.45)
    for x in range(1, 15):
        c.set(x, 1, C3 if x % 4 == 0 else C2)
        c.set(x, 2, C7 if 2 <= x <= 13 else C6)
        c.set(x, 13, C6 if x in (1, 14) else C7)
        c.set(x, 14, C3)
    head = {(2 + i, 3 + j): ch for j, row in enumerate(HEAD) for i, ch in enumerate(row) if ch != "."}
    relief = lambda x, y: (x, y) in head
    for (x, y), ch in head.items():
        if ch == "g":
            col = C1 if (x, y) == (7, 5) else C2                          # the crystal's lit facet
        elif ch == "c":
            col = C6                                                      # recess round the crystal
        elif ch == "E":
            col = C7
        elif not relief(x, y - 1) and not relief(x - 1, y):
            col = C1 if y in (3, 5) else C2                               # crests of the crystal and the ears
        elif not relief(x, y - 1) or not relief(x - 1, y):
            col = C2
        elif not relief(x, y + 1) or not relief(x + 1, y):
            col = C5                                                      # shaded bottom-right edge
        else:
            col = C3
        c.set(x, y, col)
    for (x, y), ch in head.items():         # #6 under the crystal's halo, a lit lip under each eye
        if ch == "#" and head.get((x, y - 1)) == "c":
            c.set(x, y, C4)
        if ch == "#" and head.get((x, y - 1)) == "E":
            c.set(x, y, C2)
    for (x, y) in list(head):               # cast shadow on the panel
        for dx, dy in ((1, 0), (0, 1)):
            q = (x + dx, y + dy)
            if q not in head and 3 <= q[1] <= 12 and 1 <= q[0] <= 14:
                c.set(*q, C6)
        q = (x + 1, y + 1)
        if q not in head and (x + 1, y) not in head and (x, y + 1) not in head and 3 <= q[1] <= 12 and q[0] <= 14:
            c.set(*q, C7)
    frame(c)
    return c


def frame(c, y0=0, y1=16):
    """1 px bevel frame: lit top / left (#3, #2 corner), shaded bottom / right (#6, #7 corner)."""
    for x in range(16):
        c.set(x, y0, C3 if x % 5 else C2)
        c.set(x, y1 - 1, C6)
    for y in range(y0, y1):
        c.set(0, y, C3 if (y - y0) % 5 else C2)
        c.set(15, y, C6)
    c.set(0, y0, C2)
    c.set(15, y1 - 1, C7)
    c.set(15, y0, C4)
    c.set(0, y1 - 1, C4)


def polished(rnd):
    """Polished void obsidian (a black obsidian mirror; vanilla polished_blackstone, no frame): a deep, quiet #5 / #6 body
    with soft #4 clouds, and two pairs of short parallel 45 deg reflection streaks (window glints, #1 / #2 cores with #3
    tails), broken into 3-5 px pieces so a wall never shows continuous stripes; no speck, so a polished wall stays a clean mirror."""
    c = Canvas()
    mottle(c, rnd, ALL, {C6: 5, C4: 3}, base_max=0.42)
    for sx, sy, n in ((2, 6, 5), (4, 6, 3), (10, 15, 4), (12, 15, 3)):
        for k in range(n):
            col = C1 if k == n // 2 and n >= 4 else C2 if 0 < k < n - 1 else C3
            c.set(sx + k, sy - k, col)
            c.set(sx + k + 1, sy - k, C4 if c.get(sx + k + 1, sy - k) != C2 else C2)   # soft right edge
    return c


def tile_grid(rnd, broken=()):
    """Glass plate tiles: 2 x 2 plates of 7 px with a 1 px #7 grout on their bottom / right; each plate has its own body
    tone, a lit bevel (top / left), a #6 bevel (bottom / right) and a 45 deg gloss streak in its top-left corner.
    Broken plates get a radial crack (impact point, three rays) instead of the gloss."""
    c = Canvas()
    for ty in range(2):
        for tx in range(2):
            x0, y0 = tx * 8, ty * 8
            base = (C5, C4, C4, C5)[ty * 2 + tx]
            mottle(c, rnd, [(x0 + i, y0 + j) for i in range(7) for j in range(7)],
                   {C6: 4, (C4 if base == C5 else C5): 3}, base_max=0.45, base=base)
            for k in range(7):
                c.set(x0 + k, y0, C3 if k % 3 == 2 else C2)
                c.set(x0, y0 + k, C3 if k % 3 == 2 else C2)
                c.set(x0 + k, y0 + 6, C6)
                c.set(x0 + 6, y0 + k, C6)
            c.set(x0 + 6, y0, C4)
            c.set(x0, y0 + 6, C4)
            for k in range(8):
                c.set(x0 + 7, y0 + k, C7)
                c.set(x0 + k, y0 + 7, C7)
            if (tx, ty) in broken:
                ix, iy = x0 + 3, y0 + 3
                for path in ("ruru", "dldl", "rrdd"):
                    x, y = ix, iy
                    for step in path:
                        x += {"r": 1, "l": -1}.get(step, 0)
                        y += {"d": 1, "u": -1}.get(step, 0)
                        if 0 < x - x0 < 6 and 0 < y - y0 < 6:
                            c.set(x, y, C7)
                            if 0 < x + 1 - x0 < 6 and 0 < y + 1 - y0 < 6 and c.get(x + 1, y + 1) != C7:
                                c.set(x + 1, y + 1, C3)
                c.set(ix, iy, C7)
            else:
                c.set(x0 + 1, y0 + 3, C3)
                c.set(x0 + 2, y0 + 2, C2)
                c.set(x0 + 3, y0 + 1, C1)
                c.set(x0 + 2, y0 + 3, C4)
                c.set(x0 + 3, y0 + 2, C3)
    return c


def flow_bands(c, rnd, cells, vertical=False):
    """Flow banding of obsidian: gently waving bands (#4 / #6, period 4 px, 1 px amplitude) across the cells,
    running horizontally (or vertically for the pillar)."""
    for x, y in cells:
        u, v = (y, x) if vertical else (x, y)
        w = v + round(math.sin(u / 16 * 2 * math.pi * 2 + (1.3 if vertical else 0)) * 1.0)
        band = w % 5
        c.set(x, y, (C3, C4, C5, C6, C5)[band])
    keys = list(cells)
    for _ in range(14):                       # break the bands into 2-3 px pieces so they never form long lines
        x, y = rnd.choice(keys)
        for k in range(rnd.choice((2, 3))):
            q = (x, y + k) if vertical else (x + k, y)
            if q in cells:
                c.set(*q, rnd.choice((C5, C6, C4)))


def smooth(rnd, rows=((0, 16),)):
    """Smooth void obsidian (vanilla smooth_stone / smooth_stone_slab_side): a sawn face of flow-banded obsidian inside a
    1 px bevel frame per panel. rows = the panels' (top, bottom) rows."""
    c = Canvas()
    flow_bands(c, rnd, set(ALL))
    for y0, y1 in rows:
        frame(c, y0, y1)
    return c


def pillar_side(rnd):
    """Pillar side (vanilla quartz_pillar_side): one column with a lit left bevel (#2 / #3), a shaded right bevel (#6 / #7),
    vertical flow bands inside and a long glassy highlight (#2 / #1) a pixel inside the lit edge, broken in two."""
    c = Canvas()
    flow_bands(c, rnd, {(x, y) for x in range(2, 14) for y in range(16)}, vertical=True)
    for y in range(16):
        c.set(0, y, C3)
        c.set(1, y, C2 if y % 8 not in (3, 4) else C3)
        c.set(2, y, C1 if y % 8 == 1 else C3 if y % 8 in (0, 2, 7) else c.get(2, y))
        c.set(14, y, C6)
        c.set(15, y, C7)
        c.set(13, y, C5 if c.get(13, y) == C4 else c.get(13, y))
    return c


def pillar_top(rnd):
    """Pillar end (vanilla quartz_pillar_top): bevel frame, a groove ring, a lit ring and a dark core with a small lit facet - the column cut across, rings of flow banding round its axis."""
    c = Canvas()
    mottle(c, rnd, ALL, {C6: 4, C4: 3}, base_max=0.42)
    for x, y in ALL:
        r = max(abs(x - 7.5), abs(y - 7.5))
        if 5 < r < 6:
            c.set(x, y, C7 if (x > 7.5 and y > 7.5) or x - 7.5 > 5 or y - 7.5 > 5 else C6)
        elif 4 < r < 5:
            c.set(x, y, C2 if (x < 7.5 and y < 7.5) and (x - 7.5 < -4 or y - 7.5 < -4) else C3 if x < 7.5 or y < 7.5 else C5)
        elif r < 2:
            c.set(x, y, C6)
    c.set(3, 3, C1)
    for x, y in ((7, 7), (8, 7), (7, 8)):        # a lit facet in the dark core
        c.set(x, y, C3)
    c.set(7, 7, C2)
    frame(c)
    return c


VO = "void_obsidian/"
TEXTURES = {   # published path -> painter
    f"{VO}void_obsidian": obsidian,
    "void_obsidian_bricks/void_obsidian_bricks": bricks,
    "void_obsidian_bricks/chiseled_void_obsidian_bricks": chiseled,
    "void_obsidian_bricks/chiseled_void_obsidian_bricks_top": smooth,
    # VoidObsidianFamily (build_void_stone_family.py --stone void_obsidian)
    f"{VO}polished_void_obsidian": polished,
    f"{VO}void_obsidian_tiles": lambda r: tile_grid(r),
    f"{VO}cracked_void_obsidian_tiles": lambda r: tile_grid(r, broken=((1, 0), (0, 1))),
    f"{VO}cracked_void_obsidian_bricks": lambda r: bricks(r, cracked=True),
    f"{VO}smooth_void_obsidian": smooth,
    f"{VO}smooth_void_obsidian_slab_side": lambda r: smooth(r, rows=((0, 8), (8, 16))),
    "void_obsidian_pillar/void_obsidian_pillar_side": pillar_side,
    "void_obsidian_pillar/void_obsidian_pillar_top": pillar_top,
}


def tiled(img, nx, ny, top=None):
    t = Image.new("RGB", (16 * nx, 16 * ny))
    for bx in range(nx):
        for by in range(ny):
            t.paste(top if top is not None and by == 0 else img, (bx * 16, by * 16))
    return t


def preview(images, pal):
    f = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 13)
    S, names = 6, list(images)
    cols = 6
    W = max(40 + cols * (16 * S + 16), 24 + 5 * (64 * 3 + 12))
    rows = math.ceil(len(names) / cols)
    sheet = Image.new("RGB", (W, rows * 2 * (16 * S + 26) + 64 * 3 + 150), (30, 30, 36))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        x = 24 + (i % cols) * (16 * S + 16)
        y = (i // cols) * 2 * (16 * S + 26)
        d.text((x, y + 2), n.split("/")[-1].replace("void_obsidian", "VO"), fill=(230, 230, 230), font=f)
        old = T / f"{n}.png"
        if old.exists():
            sheet.paste(Image.open(old).convert("RGB").crop((0, 0, 16, 16)).resize((16 * S, 16 * S), Image.NEAREST), (x, y + 20))
        else:
            d.text((x + 20, y + 20 + 16 * S // 2), "（無）", fill=(140, 140, 140), font=f)
        sheet.paste(images[n].resize((16 * S, 16 * S), Image.NEAREST), (x, y + 26 + 16 * S))
        d.text((2, y + 20 + 16 * S // 2), "舊", fill=(200, 200, 200), font=f)
        d.text((2, y + 26 + 16 * S + 16 * S // 2), "新", fill=(200, 200, 200), font=f)
    y0 = rows * 2 * (16 * S + 26) + 14
    d.text((24, y0 - 4), "平鋪 4x4（3 倍）：本體｜石磚＋雕紋｜磨製｜磚瓦（含裂紋）｜柱（側面＋頂面）", fill=(230, 230, 230), font=f)
    z, x = 3, 24
    for t in (tiled(images[f"{VO}void_obsidian"], 4, 4),
              _mix(images, ["void_obsidian_bricks/void_obsidian_bricks", f"{VO}cracked_void_obsidian_bricks"],
                   {(1, 1): "void_obsidian_bricks/chiseled_void_obsidian_bricks", (2, 2): "void_obsidian_bricks/chiseled_void_obsidian_bricks"}),
              tiled(images[f"{VO}polished_void_obsidian"], 4, 4),
              _mix(images, [f"{VO}void_obsidian_tiles", f"{VO}void_obsidian_tiles", f"{VO}cracked_void_obsidian_tiles"], {}),
              tiled(images["void_obsidian_pillar/void_obsidian_pillar_side"], 4, 4, top=images["void_obsidian_pillar/void_obsidian_pillar_top"])):
        sheet.paste(t.resize((64 * z, 64 * z), Image.NEAREST), (x, y0 + 16))
        x += 64 * z + 12
    for k, rgb in enumerate(pal):
        d.rectangle([24 + k * 34, sheet.height - 30, 54 + k * 34, sheet.height - 8], fill=rgb)
        d.text((28 + k * 34, sheet.height - 48), "#%d" % (k + 1), fill=(220, 220, 220), font=f)
    out = P / "build/previews/void_obsidian_paint.png"
    sheet.save(out)
    return out


def _mix(images, pool, fixed):
    rnd = random.Random(3)
    t = Image.new("RGB", (64, 64))
    for bx in range(4):
        for by in range(4):
            t.paste(images[fixed.get((bx, by)) or rnd.choice(pool)], (bx * 16, by * 16))
    return t


def main():
    pal = palette()
    images = {n: fn(random.Random(f"void_obsidian:{n}")).image(pal) for n, fn in TEXTURES.items()}
    print("palette:", " ".join("#%02X%02X%02X(%.3f)" % (*c, lum(c)) for c in pal))
    print("preview:", preview(images, pal).relative_to(P))
    tmp = P / "build/previews/void_obsidian_paint"
    tmp.mkdir(parents=True, exist_ok=True)
    for n, img in images.items():
        img.save(tmp / f"{n.split('/')[-1]}.png")          # for the texture audit script
    if not APPLY:
        return
    bk = P / ".texture_backups" / (datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "_void_obsidian")
    man = P / "tools/texture_pipeline/recolor_manifest.json"
    doc = json.loads(man.read_text(encoding="utf-8"))
    generated = {e["file"]: e["sha1_after"] for e in doc["entries"]}
    written = []
    for n, img in images.items():
        dst = T / f"{n}.png"
        rel = dst.relative_to(A).as_posix()
        if dst.exists():
            if n == f"{VO}void_obsidian" and not BASE:
                print("  keep (imported original, repaint with --base):", rel)
                continue
            (bk / dst.relative_to(P)).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, bk / dst.relative_to(P))
            pipeline = generated.get(rel) == art_guard.sha1(dst)       # recolor pipeline output, never hand-edited
            if not art_guard.is_ours(dst) and (pipeline or (n == f"{VO}void_obsidian" and BASE)):
                art_guard.record(dst)                                    # hand it to art_guard so save() may replace it
        if art_guard.save(img, dst):
            written.append(rel)
    keep = [e for e in doc["entries"] if e["file"] not in written]
    if len(keep) != len(doc["entries"]):
        doc["entries"] = keep
        man.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("written:", len(written), "; backups in", bk.relative_to(P))


if __name__ == "__main__":
    main()
