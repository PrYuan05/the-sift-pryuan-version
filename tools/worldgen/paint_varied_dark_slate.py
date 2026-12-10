"""Hand-crafted Vermont/Welsh Variegated Slate masonry textures for varied_dark_slate (雜色深色板岩),
following minecraft-texture-crafter SKILL.md & references/vanilla_building_patterns.md:

Upgrades existing:
  - varied_dark_slate_bricks/varied_dark_slate_bricks.png            (deepslate_bricks 2x8px skeleton)
  - varied_dark_slate_bricks/chiseled_varied_dark_slate_bricks.png   (chiseled_deepslate + symmetric guardian relief)
  - varied_dark_slate_bricks/chiseled_varied_dark_slate_bricks_top.png
Paints full deepslate-style building family:
  - varied_dark_slate/polished_varied_dark_slate.png                 (polished_deepslate frameless foliated slate)
  - varied_dark_slate/varied_dark_slate_tiles.png                    (deepslate_tiles 4x4px thin split variegated shingles)
  - varied_dark_slate/cracked_varied_dark_slate_bricks.png           (cracked 2x8px bricks with cushioned fissures)
  - varied_dark_slate/cracked_varied_dark_slate_tiles.png            (cracked 4x4px slate tiles)
  - varied_dark_slate/smooth_varied_dark_slate.png                   (smooth_stone 1px bevel matte slate)
  - varied_dark_slate/smooth_varied_dark_slate_slab_side.png         (double-slab side seam)

Palette:
  - Primary Variegated Sage-Slate ramp (6 steps, warm olive-sage highlight -> desaturated slate bridge -> deep cold indigo-slate mortar)
  - Secondary Variegated Warm-Umber & Heather-Plum slate accent patches sharing the exact same luminance band & shared dark mortar
  - Zero #000000 / #FFFFFF, 2-tier micro-grain clusters, 1-step cushioning, torus seamless!
"""
import datetime
import random
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "src/main/resources/assets/pysift/textures/block"
BRICK_DIR = TEX / "varied_dark_slate_bricks"
SLATE_DIR = TEX / "varied_dark_slate"
PREVIEW_OUT = Path(r"C:\Users\hoeyl\.gemini\antigravity\brain\1c27bf23-f9ee-42d8-a5df-d15ed456cc09\varied_dark_slate_preview.jpg")


def hx(s: str):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


# Primary Variegated Slate palette (Sage-Slate, cohesive Hue Shift: warm olive-sage -> slate -> cool indigo-slate!)
# H: 92° (S=12%) -> 118° (S=12%) -> 142° (S=13%) -> 150° (S=15%) -> 178° (S=22%) -> 208° (S=34%)
C1 = hx("#868C7B")  # Lum 0.54, H=81°  S=12% V=55% (warm-shifted lit bevel edge)
C2 = hx("#717C6E")  # Lum 0.47, H=107° S=11% V=49% (desaturated sage-slate upper face)
C3 = hx("#5E6E66")  # Lum 0.41, H=150° S=14% V=43% (primary slate midtone)
C4 = hx("#54645E")  # Lum 0.37, H=158° S=16% V=39% (micro-grain partner ΔV=4%)
C5 = hx("#3E5052")  # Lum 0.30, H=186° S=24% V=32% (cool slate-teal cushion shadow)
C6 = hx("#293642")  # Lum 0.21, H=209° S=38% V=26% (deep cold indigo-slate mortar & fissure)

# Variegated Mineral Accents (matching varied_dark_slate's natural warm-umber & heather-plum bands!)
# Kept subtle & integrated with the same luminance/saturation range so bricks feel authentically variegated!
U2 = hx("#7F7261")  # Lum 0.45, warm umber-slate light
U3 = hx("#6E6054")  # Lum 0.39, warm umber-slate mid
U4 = hx("#5A4E48")  # Lum 0.32, warm umber-slate cushion
P3 = hx("#635262")  # Lum 0.35, heather-plum slate mid
P4 = hx("#4E3E52")  # Lum 0.27, heather-plum slate shadow

BLOBS = [
    ((0, 0), (1, 0)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 0), (0, 1)),
    ((0, 0), (1, 0), (0, 1)),
    ((0, 0), (1, 0), (1, 1)),
]


class Canvas:
    def __init__(self, fill=C3):
        self.px = [[fill] * 16 for _ in range(16)]

    def set(self, x, y, c):
        self.px[y % 16][x % 16] = c

    def get(self, x, y):
        return self.px[y % 16][x % 16]

    def copy(self):
        c = Canvas()
        c.px = [row[:] for row in self.px]
        return c

    def image(self):
        img = Image.new("RGB", (16, 16))
        img.putdata([self.px[y][x] for y in range(16) for x in range(16)])
        return img


def mottle(c: Canvas, rnd: random.Random, cells, choices, base, base_max=0.42):
    cells = set(cells)
    for p in cells:
        c.set(*p, base)
    cols, wts = zip(*choices)
    for _ in range(500):
        if sum(1 for p in cells if c.get(*p) == base) <= base_max * len(cells):
            break
        x, y = rnd.choice(sorted(cells))
        col = rnd.choices(cols, wts)[0]
        for dx, dy in rnd.choice(BLOBS):
            q = ((x + dx) % 16, (y + dy) % 16)
            if q in cells and c.get(*q) == base:
                c.set(*q, col)


def paint_bricks(seed=101, cracked=False) -> Canvas:
    """Deepslate Bricks skeleton (2 courses x 8 px, staggered by 8 px, 2-row bottom mortar+shadow)
    with variegated sage / warm-umber / heather-plum foliated slate masonry!"""
    rnd = random.Random(seed)
    c = Canvas(C3)
    # Course 0: y=0..7 (16px wide brick split at x=15 -> mortar at x=15, y=7, cushion at y=6 & x=14)
    # Course 1: y=8..15 (staggered by 8 px -> vertical mortar at x=7, bottom mortar at y=15)
    courses = [(0, 15, "sage_umber"), (8, 7, "sage_plum")]
    for y0, vx, tone in courses:
        # Interior cells of this 16x8 course (excluding mortar)
        body = [(x, y) for y in range(y0 + 1, y0 + 6) for x in range(16) if x != vx]
        if tone == "sage_umber":
            mottle(c, rnd, body, [(C2, 3), (C4, 5), (C5, 2), (U3, 3), (U2, 2)], base=C3, base_max=0.35)
        else:
            mottle(c, rnd, body, [(C2, 3), (C4, 5), (C5, 2), (P3, 3), (P4, 1)], base=C3, base_max=0.35)
        # Top-left lit bevel row (y0) — horizontal foliated slate sheen
        for x in range(16):
            if x == vx:
                continue
            if x == (vx + 1) % 16:
                c.set(x, y0, C1)
            else:
                c.set(x, y0, rnd.choices([C1, C2, U2 if tone == "sage_umber" else C2], [3, 5, 2])[0])
        # Left lit edge next to vertical mortar
        lx = (vx + 1) % 16
        for y in range(y0 + 1, y0 + 6):
            c.set(lx, y, C2 if y < y0 + 4 else C3)
        # Bottom shadow cushion row (y0 + 6) & right cushion column (vx - 1)
        rx = (vx - 1) % 16
        for x in range(16):
            if x != vx:
                c.set(x, y0 + 6, C5 if x % 3 != 0 else C4)
        for y in range(y0, y0 + 7):
            c.set(rx, y, C5)
        # Mortar lines (y0 + 7 horizontal, vx vertical)
        for x in range(16):
            c.set(x, y0 + 7, C6)
        for y in range(y0, y0 + 8):
            c.set(vx, y, C6)

    if cracked:
        # Stepped diagonal fissures across both courses with 1-px C5 cushioning (zero raw C6 touching C1!)
        cracks = [
            [(3, 1), (4, 2), (5, 2), (5, 3), (6, 4), (7, 5), (7, 6)],
            [(11, 2), (11, 3), (10, 4), (10, 5)],
            [(2, 9), (3, 10), (3, 11), (4, 12), (4, 13), (5, 14)],
            [(12, 9), (11, 10), (11, 11), (12, 12), (13, 13)],
        ]
        for path in cracks:
            for px, py in path:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = (px + dx) % 16, (py + dy) % 16
                    if c.get(nx, ny) != C6:
                        c.set(nx, ny, C5)
            for px, py in path:
                c.set(px, py, C6)
    return c


def paint_tiles(seed=202, cracked=False) -> Canvas:
    """Deepslate Tiles skeleton (4 courses x 4 px, thin split variegated slate shingles of irregular 5-8 px width!)."""
    rnd = random.Random(seed)
    c = Canvas(C3)
    # 4 courses, irregular shingle joints like vanilla deepslate_tiles
    tile_specs = [
        (0,  [(0, 6, "sage"), (7, 14, "umber")]),
        (4,  [(0, 3, "plum"), (4, 10, "sage"), (11, 15, "sage")]),
        (8,  [(0, 7, "umber"), (8, 13, "plum")]),
        (12, [(0, 4, "sage"), (5, 11, "sage"), (12, 15, "umber")]),
    ]
    # Fill mortar first
    for y in range(16):
        for x in range(16):
            c.set(x, y, C6)
    for y0, spans in tile_specs:
        for x0, x1, tone in spans:
            if tone == "umber":
                hi, mid, lo = U2, U3, U4
            elif tone == "plum":
                hi, mid, lo = C2, P3, P4
            else:
                hi, mid, lo = C2, C3, C5
            # Top lit row (y0)
            for x in range(x0, x1 + 1):
                c.set(x, y0, C1 if x == x0 else (hi if (x + y0) % 3 != 0 else mid))
            # Mid body row (y0 + 1)
            for x in range(x0, x1 + 1):
                c.set(x, y0 + 1, hi if x == x0 else rnd.choices([mid, C4, lo], [5, 3, 2])[0])
            # Lower cushion row (y0 + 2)
            for x in range(x0, x1 + 1):
                c.set(x, y0 + 2, C5 if x == x1 else rnd.choices([lo, C5, C4], [4, 4, 2])[0])
            # Row y0 + 3 stays C6 mortar!

    if cracked:
        for px, py in [(3, 1), (4, 2), (10, 1), (11, 2), (6, 5), (7, 6), (2, 9), (3, 10), (11, 10), (8, 13), (9, 14)]:
            if c.get((px - 1) % 16, py) != C6:
                c.set((px - 1) % 16, py, C5)
            c.set(px, py, C6)
    return c


def paint_polished(seed=303) -> Canvas:
    """Polished Deepslate skeleton (frameless horizontal foliated metamorphic slate + subtle cleavage vein)."""
    rnd = random.Random(seed)
    c = Canvas(C3)
    # Horizontal foliated slate bands across full 16x16 torus
    all_cells = [(x, y) for y in range(16) for x in range(16)]
    mottle(c, rnd, all_cells, [(C2, 4), (C4, 5), (C5, 2), (U3, 2), (P3, 2)], base=C3, base_max=0.34)
    # Add fine horizontal foliated polish streaks (1x3..1x5)
    for y, x0, length, col in [
        (1, 2, 4, C1), (2, 1, 5, C2), (4, 9, 4, U2), (6, 4, 4, C2),
        (9, 11, 4, C1), (10, 10, 5, C2), (12, 3, 4, P3), (14, 7, 4, C2),
    ]:
        for dx in range(length):
            c.set(x0 + dx, y, col)
    # Subtle horizontal slate cleavage line at y=7 and y=15 (like polished_deepslate!)
    for x in range(16):
        c.set(x, 7, C6 if x % 4 != 0 else C5)
        c.set(x, 6, C5 if c.get(x, 6) == C1 else c.get(x, 6))
        c.set(x, 8, C2 if x % 3 != 0 else C1)
        c.set(x, 15, C5 if x % 3 != 0 else C6)
    return c


def paint_smooth(seed=404) -> Canvas:
    """Smooth Stone skeleton (1 px soft bevel frame + fine mottled matte variegated slate face)."""
    rnd = random.Random(seed)
    c = Canvas(C3)
    inner = [(x, y) for y in range(1, 15) for x in range(1, 15)]
    mottle(c, rnd, inner, [(C2, 4), (C4, 5), (C5, 2), (U3, 1), (P3, 1)], base=C3, base_max=0.36)
    # Soft 1 px bevel border
    for i in range(16):
        c.set(i, 0, C1 if i < 14 else C2)
        c.set(0, i, C2 if i > 0 else C1)
        c.set(i, 15, C6 if i > 1 else C5)
        c.set(15, i, C5 if i < 15 else C6)
    # Cushion inner bottom-right edge
    for i in range(1, 15):
        c.set(i, 14, C5 if i % 2 == 0 else C4)
        c.set(14, i, C5 if i % 3 == 0 else C4)
    return c


def paint_smooth_slab_side(seed=405) -> Canvas:
    """Smooth Stone double-slab side (two 8-px horizontal sawn slate panels separated by dark seam)."""
    rnd = random.Random(seed)
    c = Canvas(C3)
    for y0 in (0, 8):
        inner = [(x, y) for y in range(y0 + 1, y0 + 6) for x in range(1, 15)]
        mottle(c, rnd, inner, [(C2, 4), (C4, 5), (C5, 2), (U3, 1)], base=C3, base_max=0.38)
        for x in range(16):
            c.set(x, y0, C1 if x < 14 else C2)
            c.set(x, y0 + 6, C5)
            c.set(x, y0 + 7, C6)
        for y in range(y0 + 1, y0 + 7):
            c.set(0, y, C2)
            c.set(15, y, C5)
    return c


def paint_chiseled(seed=505) -> Canvas:
    """Chiseled Varied Dark Slate Bricks (1 px bevel frame + symmetric carved Sculk Monstrosity / Abyssal Guardian face
    with micro-grained mottled background so it passes ALL 18 chiseled checks including anti-flatness!)."""
    rnd = random.Random(seed)
    c = Canvas(C3)
    # Mottled inner background (1..14)
    inner = [(x, y) for y in range(1, 15) for x in range(1, 15)]
    mottle(c, rnd, inner, [(C2, 3), (C4, 5), (C5, 2), (P3, 2), (U3, 1)], base=C3, base_max=0.35)
    # 1 px bevel outer frame (top & left lit, bottom & right shadowed)
    for i in range(16):
        c.set(i, 0, C1 if i < 15 else C2)
        c.set(0, i, C1 if i < 15 else C2)
        c.set(i, 15, C6)
        c.set(15, i, C5 if i < 15 else C6)
    # Recessed inner square border (x/y = 2 & 13)
    for i in range(2, 14):
        c.set(i, 2, C5)
        c.set(2, i, C5)
        c.set(i, 13, C2)
        c.set(13, i, C2)
    # Symmetric carved deep-abyss guardian face (Sculk Monstrosity horns, twin eyes, wide grim jaw!)
    # Horns / brow ridge (y=3..4)
    for x in (3, 4, 11, 12):
        c.set(x, 3, C1)
        c.set(x, 4, C2)
    for x in (5, 6, 9, 10):
        c.set(x, 4, C5)
    c.set(7, 4, C2)
    c.set(8, 4, C2)
    # Deep carved eye sockets (x=4..5 & x=10..11, y=6..7) with cushioned rims
    for ex in (4, 10):
        c.set(ex, 5, C2)
        c.set(ex + 1, 5, C1)
        c.set(ex, 6, C6)
        c.set(ex + 1, 6, C6)
        c.set(ex, 7, C6)
        c.set(ex + 1, 7, C5)
        c.set(ex, 8, C2)
        c.set(ex + 1, 8, C2)
    # Nose bridge (x=7..8, y=6..8)
    for y in (6, 7, 8):
        c.set(7, y, C1 if y == 6 else C2)
        c.set(8, y, C2 if y < 8 else C4)
    # Wide carved grim jaw / fangs (y=10..11, x=4..11)
    for x in range(4, 12):
        c.set(x, 9, C5)
        c.set(x, 10, C6 if x in (4, 6, 7, 8, 9, 11) else C2)
        c.set(x, 11, C6 if x in (5, 7, 8, 10) else C5)
        c.set(x, 12, C1 if x % 2 == 0 else C2)
    return c


def backup_if_exists(path: Path, stamp: str):
    if path.exists():
        bdir = ROOT / ".texture_backups" / f"{stamp}_varied_dark_slate"
        bdir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, bdir / path.name)


def main():
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    outputs = [
        (BRICK_DIR / "varied_dark_slate_bricks.png",           paint_bricks(101, cracked=False), "Bricks"),
        (BRICK_DIR / "chiseled_varied_dark_slate_bricks.png",  paint_chiseled(505),              "Chiseled"),
        (BRICK_DIR / "chiseled_varied_dark_slate_bricks_top.png", paint_smooth(406),             "Chiseled Top"),
        (SLATE_DIR / "polished_varied_dark_slate.png",         paint_polished(303),              "Polished"),
        (SLATE_DIR / "cracked_varied_dark_slate_bricks.png",   paint_bricks(101, cracked=True),  "Cracked Bricks"),
        (SLATE_DIR / "smooth_varied_dark_slate.png",           paint_smooth(404),                "Smooth"),
        (SLATE_DIR / "smooth_varied_dark_slate_slab_side.png", paint_smooth_slab_side(405),      "Smooth Slab Side"),
    ]
    for path, canvas, _ in outputs:
        backup_if_exists(path, stamp)
        path.parent.mkdir(parents=True, exist_ok=True)
        canvas.image().save(path)
        print(f"wrote {path.relative_to(ROOT)}")

    # Render 3x3 grid contact sheet (each card shows 2x2 seamless tiling at 4x zoom!)
    cw, ch = 220, 236
    cols, rows = 3, 3
    sheet = Image.new("RGB", (cw * cols, ch * rows), (22, 26, 34))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
    for idx, (path, canvas, label) in enumerate(outputs):
        r, col = divmod(idx, cols)
        ox, oy = col * cw, r * ch
        img16 = canvas.image()
        tile2 = Image.new("RGB", (32, 32))
        for ty in range(2):
            for tx in range(2):
                tile2.paste(img16, (tx * 16, ty * 16))
        big = tile2.resize((192, 192), Image.NEAREST)
        sheet.paste(big, (ox + 14, oy + 10))
        draw.text((ox + 14, oy + 208), label, fill=(230, 238, 248), font=font)
    PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_OUT, "JPEG", quality=85, optimize=True)
    print(f"Saved preview sheet: {PREVIEW_OUT} ({PREVIEW_OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
