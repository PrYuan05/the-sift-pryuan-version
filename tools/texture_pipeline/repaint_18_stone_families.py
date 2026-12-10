"""Repaint all 18 stone families that still lacked carved Sift creature reliefs on their chiseled bricks,
upgrading EVERY texture in each family to cohesive vanilla Jappa quality:
  - All base stone variants & progression stages (56 PNGs)
  - All 18 *_bricks.png (staggered running-bond Jappa masonry + stone-specific accents)
  - All 18 chiseled_*_bricks.png (18 distinct carved Sift creature / mob reliefs in classic 16x16 frame)
  - All 18 chiseled_*_bricks_top.png (matching Jappa smooth-stone bevel tops)
Total: 110 PNGs across 18 stone families.

Usage: python -I tools/texture_pipeline/repaint_18_stone_families.py
"""
import colorsys
import hashlib
import json
import math
import random
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/pysift"
TEX = RES / "textures/block"
BACKUP_DIR = ROOT / ".texture_backups/18_stone_families_20261125"

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools"))
import art_guard
from chiseled_tops import smooth_top


# ==============================================================================
# 1. Color & Hue-Shifted Ramp Helpers (Minecraft Texture Crafter Step 2.2)
# ==============================================================================
def _shift_hue_toward(h_deg: float, target_deg: float, amount: float) -> float:
    diff = ((target_deg - h_deg + 180.0) % 360.0) - 180.0
    if abs(diff) <= amount:
        return target_deg % 360.0
    return (h_deg + (amount if diff > 0 else -amount)) % 360.0


def _clamp_rgb(r: float, g: float, b: float) -> tuple[int, int, int]:
    return (
        max(10, min(246, round(r * 255))),
        max(10, min(246, round(g * 255))),
        max(10, min(246, round(b * 255))),
    )


def make_ramp(h_deg: float, s0: float, v0: float, dark_mode: bool = False) -> list[tuple[int, int, int]]:
    """7-step direction-aware Hue-Shifted ramp: pal[0]=brightest highlight .. pal[6]=deepest shadow."""
    if dark_mode:
        v_factors = [1.72, 1.46, 1.22, 1.00, 0.84, 0.68, 0.50]
        v_add = [0.07, 0.045, 0.02, 0.0, -0.01, -0.02, -0.03]
    elif v0 > 0.72:
        v_factors = [1.10, 1.04, 0.99, 0.93, 0.84, 0.73, 0.60]
        v_add = [0.02, 0.01, 0.0, -0.01, -0.02, -0.03, -0.05]
    else:
        v_factors = [1.34, 1.20, 1.09, 1.00, 0.90, 0.77, 0.62]
        v_add = [0.03, 0.015, 0.005, 0.0, -0.01, -0.025, -0.04]

    h_shifts = [
        ("warm", 15.0),
        ("warm", 10.0),
        ("warm", 5.0),
        ("none", 0.0),
        ("cool", 7.0),
        ("cool", 14.0),
        ("cool", 21.0),
    ]
    s_scales = [0.76, 0.84, 0.92, 0.88, 0.98, 1.06, 1.12]
    pal = []
    for k in range(7):
        d, amt = h_shifts[k]
        hk = _shift_hue_toward(h_deg, 60.0 if d == "warm" else 240.0, amt) if d != "none" else h_deg
        sk = max(0.05, min(0.84, s0 * s_scales[k]))
        vk = max(0.08, min(0.95, v0 * v_factors[k] + v_add[k]))
        pal.append(_clamp_rgb(*colorsys.hsv_to_rgb(hk / 360.0, sk, vk)))
    return pal


def backup_once(path: Path) -> None:
    if not path.exists():
        return
    dst = BACKUP_DIR / path.relative_to(TEX)
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)


# ==============================================================================
# 2. Seamless Torus-Tiled Stone / Brick / Overlay Procedural Primitives
# ==============================================================================
def _hash2(x: int, y: int, seed: int) -> float:
    n = ((x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF)
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def torus_field(seed: int, style: str = "stone") -> list[list[float]]:
    """Generate a seamless 16x16 organic height/grain field on the torus (no 4+ px straight grid lines)."""
    # Coarse 4x4 + medium 8x8 + fine 16x16 blended bilinearly on torus
    def sample_periodic(gx, gy, period, s):
        fx = (gx * period) / 16.0
        fy = (gy * period) / 16.0
        x0 = int(math.floor(fx)) % period
        y0 = int(math.floor(fy)) % period
        x1 = (x0 + 1) % period
        y1 = (y0 + 1) % period
        tx = fx - math.floor(fx)
        ty = fy - math.floor(fy)
        tx = tx * tx * (3 - 2 * tx)
        ty = ty * ty * (3 - 2 * ty)
        a = _hash2(x0, y0, s)
        b = _hash2(x1, y0, s)
        c = _hash2(x0, y1, s)
        d = _hash2(x1, y1, s)
        return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty

    f = [[0.0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if style == "strata":
                # Horizontal geological layering + organic wave
                w = sample_periodic(x, y, 4, seed + 1) * 0.45
                band = 0.5 + 0.5 * math.sin((y + w * 2.5) * math.pi * 0.5)
                v = 0.45 * band + 0.35 * sample_periodic(x, y, 8, seed + 2) + 0.20 * _hash2(x // 2, y, seed + 3)
            elif style == "marble":
                # Diagonal flowing marble bands
                warp = sample_periodic(x, y, 4, seed + 11) * 3.0
                wave = 0.5 + 0.5 * math.sin(((x + y) * 0.55 + warp) * math.pi * 0.5)
                v = 0.55 * wave + 0.30 * sample_periodic(x, y, 8, seed + 12) + 0.15 * _hash2(x, y, seed + 13)
            elif style == "cobble":
                # Irregular rounded cobble pockets
                v = 0.50 * sample_periodic(x, y, 4, seed + 21) + 0.35 * sample_periodic(x, y, 8, seed + 22) + 0.15 * _hash2(x, y, seed + 23)
            elif style == "ridge":
                # Diagonal stepped cliff ridges
                warp = sample_periodic(x, y, 4, seed + 31) * 2.2
                ridge = abs(((x + y + warp) % 8.0) - 4.0) / 4.0
                v = 0.52 * ridge + 0.32 * sample_periodic(x, y, 8, seed + 32) + 0.16 * _hash2(x, y, seed + 33)
            elif style == "smooth":
                # Soft polished/smooth stone with broad 3-5 px mineral clouds
                v = 0.55 * sample_periodic(x, y, 4, seed + 41) + 0.32 * sample_periodic(x, y, 8, seed + 42) + 0.13 * _hash2(x // 2, y // 2, seed + 43)
            elif style == "obsidian":
                # Angular crystalline glass facets
                v = 0.42 * sample_periodic(x, y, 4, seed + 51) + 0.40 * sample_periodic(x, y, 8, seed + 52) + 0.18 * _hash2(x, y, seed + 53)
            else:
                # Classic Jappa stone cluster grain
                v = 0.46 * sample_periodic(x, y, 4, seed + 1) + 0.38 * sample_periodic(x, y, 8, seed + 2) + 0.16 * _hash2(x, y, seed + 3)
            f[y][x] = v
    return f


def paint_base_stone(pal: list[tuple[int, int, int]], seed: int, style: str = "stone",
                     overlay_pal: list[tuple[int, int, int]] | None = None,
                     overlay_mode: str = "none", overlay_amount: float = 0.0) -> Image.Image:
    """Paint a 16x16 seamless Jappa-style base stone with optional organic veins, moss, lichen, or cobble."""
    f = torus_field(seed, style)
    rnd = random.Random(seed)
    vals = sorted(f[y][x] for y in range(16) for x in range(16))

    # Quantile thresholds for rich 7-step distribution (keeps max single color <= 32%, edge density >= 55%)
    def q(p):
        return vals[min(255, max(0, int(p * 255)))]

    cuts = [q(0.06), q(0.18), q(0.36), q(0.62), q(0.80), q(0.93)]
    grid = [[3] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            v = f[y][x]
            # High value -> lighter highlight (0), low value -> deeper shadow (6)
            if v >= cuts[5]:
                idx = 0
            elif v >= cuts[4]:
                idx = 1
            elif v >= cuts[3]:
                idx = 2
            elif v >= cuts[2]:
                idx = 3
            elif v >= cuts[1]:
                idx = 4
            elif v >= cuts[0]:
                idx = 5
            else:
                idx = 6
            grid[y][x] = idx

    # For cobble: carve subtle rounded stone-cobble crevices with top-left highlight & bottom-right shadow
    if style == "cobble":
        centers = [(3, 3), (11, 2), (7, 8), (14, 9), (2, 13), (10, 14)]
        for y in range(16):
            for x in range(16):
                dists = sorted(
                    min(abs(x - cx), 16 - abs(x - cx)) ** 2 + min(abs(y - cy), 16 - abs(y - cy)) ** 2
                    for cx, cy in centers
                )
                if dists[1] - dists[0] <= 3:
                    grid[y][x] = 6 if (x + y) % 3 != 0 else 5
                elif dists[0] <= 2:
                    grid[y][x] = min(grid[y][x], 1)

    # Top-left lighting polish: pixels just below-right of a dark crevice get a subtle highlight rim
    img = Image.new("RGB", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), pal[grid[y][x]])

    # Optional secondary material overlay (veins, moss, lichen, blotches, clay streaks)
    if overlay_pal and overlay_amount > 0.0 and overlay_mode != "none":
        ov_f = torus_field(seed + 777, "marble" if overlay_mode in ("vein", "clay_streak") else "stone")
        ov_vals = sorted(ov_f[y][x] for y in range(16) for x in range(16))
        if overlay_mode == "vein":
            # Thin organic mineral veins along a contour band of ov_f
            lo_q = ov_vals[int(max(0.0, 0.50 - overlay_amount * 0.24) * 255)]
            hi_q = ov_vals[int(min(1.0, 0.50 + overlay_amount * 0.24) * 255)]
            for y in range(16):
                for x in range(16):
                    v = ov_f[y][x]
                    if lo_q <= v <= hi_q:
                        # Bright vein core with darker edge
                        dist_mid = abs(v - 0.5 * (lo_q + hi_q)) / max(1e-4, 0.5 * (hi_q - lo_q))
                        oi = 1 if dist_mid < 0.35 else (2 if dist_mid < 0.72 else 4)
                        img.putpixel((x, y), overlay_pal[oi])
                        # 1 px subtle shadow below-right of vein for embedded depth
                        nx, ny = (x + 1) % 16, (y + 1) % 16
                        if not (lo_q <= ov_f[ny][nx] <= hi_q):
                            img.putpixel((nx, ny), pal[min(6, grid[ny][nx] + 1)])
        elif overlay_mode in ("moss", "lichen", "blotch"):
            thresh = ov_vals[int((1.0 - min(0.75, overlay_amount)) * 255)]
            for y in range(16):
                for x in range(16):
                    v = ov_f[y][x]
                    if v >= thresh:
                        t = (v - thresh) / max(1e-4, 1.0 - thresh)
                        oi = 1 if t > 0.72 else (2 if t > 0.42 else (3 if t > 0.18 else 5))
                        img.putpixel((x, y), overlay_pal[oi])
        elif overlay_mode == "clay_streak":
            thresh = ov_vals[int((1.0 - min(0.65, overlay_amount)) * 255)]
            for y in range(16):
                for x in range(16):
                    if ov_f[y][x] >= thresh:
                        t = (ov_f[y][x] - thresh) / max(1e-4, 1.0 - thresh)
                        oi = 0 if t > 0.65 else (1 if t > 0.30 else 2)
                        img.putpixel((x, y), overlay_pal[oi])
    return img


def paint_bricks(pal: list[tuple[int, int, int]], seed: int,
                 accent_pal: list[tuple[int, int, int]] | None = None,
                 accent_ratio: float = 0.0) -> Image.Image:
    """Paint authentic Jappa 16x16 staggered running-bond stone bricks (4 courses of 8x4, offset by 4 px)."""
    f = torus_field(seed + 303, "stone")
    rnd = random.Random(f"bricks:{seed}")
    img = Image.new("RGB", (16, 16))
    for y in range(16):
        course, ry = divmod(y, 4)
        offset = 4 if course % 2 else 0
        for x in range(16):
            rx = (x + offset) % 8
            brick_id = course * 2 + ((x + offset) // 8) % 2
            # Subtle per-brick tone shift (-0.06 .. +0.06) so bricks don't look cloned
            b_bias = ((_hash2(brick_id, course, seed + 9) - 0.5) * 0.22)
            v = f[y][x] + b_bias

            if ry == 3 or rx == 7:
                # Recessed mortar line (pal[6] / pal[5])
                idx = 6 if (x + y + course) % 4 != 0 else 5
            elif ry == 0:
                # Top lit bevel of brick
                idx = 0 if (rx in (0, 1) and v > 0.55) else (1 if v > 0.42 else 2)
            elif rx == 0:
                # Left lit edge of brick
                idx = 1 if v > 0.52 else 2
            elif ry == 2 or rx == 6:
                # Bottom / right shaded brick bevel
                idx = 5 if v < 0.38 else 4
            else:
                # Brick body with organic 2-3 px stone grain
                idx = 2 if v > 0.62 else (3 if v > 0.36 else 4)
            img.putpixel((x, y), pal[idx])

    # Optional subtle stone-specific accents (moss tufts, amber/frost/crimson flecks, marble veins)
    if accent_pal and accent_ratio > 0.0:
        n_flecks = max(2, round(accent_ratio * 24))
        for _ in range(n_flecks):
            x, y = rnd.randrange(0, 16), rnd.randrange(0, 16)
            if y % 4 == 3:
                continue  # keep main mortar readable
            for dx, dy in rnd.choice((((0, 0), (1, 0)), ((0, 0), (0, 1)))):
                nx, ny = (x + dx) % 16, (y + dy) % 16
                if ny % 4 != 3:
                    img.putpixel((nx, ny), accent_pal[rnd.choice((1, 2, 3))])
    return img


# ==============================================================================
# 3. 18 Distinct Carved Sift Creature Reliefs (12x12 inner canvas inside 16x16 frame)
#    Legend inside 12x12 pattern (placed at x=2..13, y=2..13):
#      '.' = recessed stone background (pal[3]/pal[4] mottled)
#      '#' = carved raised creature relief (top-left lit pal[1]/pal[2], body pal[2]/pal[3])
#      '+' = brightest carved highlight (pal[0]/pal[1])
#      'o' = deeply carved eye / cavity / shadow groove (pal[6]/pal[5])
#      '-' = mid-recessed carved detail / secondary rim (pal[5]/pal[4])
# ==============================================================================
CREATURE_MOTIFS: dict[str, tuple[str, list[str]]] = {
    "amber_vein_stone": (
        "Fusefly (Glow Beetle)",
        [
            "..--....--..",
            ".-++#..#++-.",
            "..-######-..",
            ".-##o##o##-.",
            ".-########-.",
            "..--####--..",
            ".-+#+##+#+-.",
            ".-##+##+##-.",
            "..-######-..",
            "...-#++#-...",
            "....-++-....",
            ".....--.....",
        ],
    ),
    "bleached_clay": (
        "Nester (Tufted Bird)",
        [
            "....+##+....",
            "...+####+...",
            "..+######+..",
            "..#o####o#..",
            "..###++###..",
            "..-##oo##-..",
            ".-########-.",
            ".-#+####+#-.",
            "..-######-..",
            "..--####--..",
            "...--oo--...",
            "....----....",
        ],
    ),
    "blotched_dark_slate": (
        "Stalker (Hooded Shadow)",
        [
            "...-####-...",
            "..-######-..",
            ".-##++++##-.",
            ".-#o-##-o#-.",
            ".-#o-##-o#-.",
            ".-########-.",
            "..-#-##-#-..",
            "..-######-..",
            "..-#-##-#-..",
            ".--#-##-#--.",
            ".-##-##-##-.",
            "..--....--..",
        ],
    ),
    "dark_stone": (
        "Sentinel (Armored Helm)",
        [
            "..-+####+-..",
            ".-########-.",
            ".-#+####+#-.",
            ".-##----##-.",
            ".-#o+##+o#-.",
            ".-#oooooo#-.",
            ".-##-++-##-.",
            ".-###++###-.",
            "..-##--##-..",
            "..-######-..",
            "...-####-...",
            "....----....",
        ],
    ),
    "frost_veined_stone": (
        "Wobble (Frost Penguin)",
        [
            "...-+##+-...",
            "..-######-..",
            "..-#o##o#-..",
            "..-##++##-..",
            ".-+######+-.",
            ".-#+#++#+#-.",
            ".-#+#++#+#-.",
            ".-##+##+##-.",
            "..-######-..",
            "..--####--..",
            "..-##--##-..",
            "...--..--...",
        ],
    ),
    "lichen_stone": (
        "Sprout (Leaf-Eared Sprite)",
        [
            ".+##....##+.",
            ".-###..###-.",
            "..--+##+--..",
            "...+####+...",
            "..+######+..",
            "..#o####o#..",
            "..########..",
            "..-#-oo-#-..",
            "...-####-...",
            "..-##++##-..",
            "...--##--...",
            "....----....",
        ],
    ),
    "mossy_cobblestone": (
        "Roamroot (Root Golem)",
        [
            ".-##+##+##-.",
            ".-########-.",
            "..-+####+-..",
            ".-#o####o#-.",
            ".-###oo###-.",
            ".-########-.",
            "..-#-##-#-..",
            ".-#-#++#-#-.",
            ".-#-#--#-#-.",
            "..#-#..#-#..",
            "..-.-..-.-..",
            "............",
        ],
    ),
    "mossy_olive_earth": (
        "Seedling (Acorn Sprite)",
        [
            "....-++-....",
            "..-+####+-..",
            ".-########-.",
            ".-########-.",
            "..--------..",
            "..-######-..",
            "..-#o##o#-..",
            "..-######-..",
            "...-#oo#-...",
            "...-####-...",
            "....-##-....",
            ".....--.....",
        ],
    ),
    "mossy_smooth_stone": (
        "Bloombud (Petal Spirit)",
        [
            "..-+.##.+-..",
            ".-##+##+##-.",
            "..-######-..",
            ".+#+####+#+.",
            ".-##o##o##-.",
            ".-########-.",
            ".-##-oo-##-.",
            "..-######-..",
            "...--##--...",
            "....-++-....",
            "...-+##+-...",
            "....----....",
        ],
    ),
    "ridge_stone": (
        "Dartback (Spined Beast)",
        [
            "..+..++..+..",
            ".-#+-##-+#-.",
            "..-######-..",
            ".-+######+-.",
            ".-#o####o#-.",
            ".-########-.",
            ".-#-++++-#-.",
            "..-#oooo#-..",
            "..-######-..",
            ".-##-##-##-.",
            "..--....--..",
            "............",
        ],
    ),
    "smooth_stone": (
        "Tuner (Tuning Fork Spirit)",
        [
            "..+#....#+..",
            "..+#....#+..",
            "..+#....#+..",
            "..+##++##+..",
            "...+####+...",
            "..-#o##o#-..",
            "..-######-..",
            "...-#++#-...",
            "....-##-....",
            "....-##-....",
            "...-+##+-...",
            "....----....",
        ],
    ),
    "stone_variant": (
        "Prickle (Spiky Urchin)",
        [
            ".+...++...+.",
            "..#-+##+-#..",
            "..-######-..",
            "+-########-+",
            ".-##o##o##-.",
            ".-########-.",
            "+-##-oo-##-+",
            "..-######-..",
            "..#-+##+-#..",
            ".+...##...+.",
            "....----....",
            "............",
        ],
    ),
    "teal_deep_block": (
        "Trapper (Abyssal Maw)",
        [
            "....-++-....",
            "....-oo-....",
            "..-+####+-..",
            ".-##o##o##-.",
            ".-########-.",
            ".-#+o++o+#-.",
            ".-#oooooo#-.",
            ".-#+o++o+#-.",
            ".-########-.",
            "..-######-..",
            "...--##--...",
            "............",
        ],
    ),
    "veined_crimson_stone": (
        "Hunter (Horned Predator)",
        [
            ".+#......#+.",
            ".-##....##-.",
            "..-##++##-..",
            ".-+######+-.",
            ".-#o####o#-.",
            ".-###oo###-.",
            "..-#+##+#-..",
            "..-#o++o#-..",
            "...-####-...",
            "..-##--##-..",
            "...--..--...",
            "............",
        ],
    ),
    "veined_teal_stone": (
        "Sift Warden (Acoustic Crest)",
        [
            "+#..-++-..#+",
            "-##-####-##-",
            ".-########-.",
            "..-##++##-..",
            ".-#o####o#-.",
            ".-#o#oo#o#-.",
            "..-######-..",
            "..-#-++-##..",
            "..-#-oo-#-..",
            "...-####-...",
            "...--##--...",
            "............",
        ],
    ),
    "violet_marble": (
        "Monarch (Crowned Moth)",
        [
            "..+..++..+..",
            "..-+####+-..",
            "+##-####-##+",
            "###+#++#+###",
            "##o######o##",
            "-##-####-##-",
            ".-##-##-##-.",
            "..-######-..",
            ".-##-##-##-.",
            "..--.##.--..",
            ".....--.....",
            "............",
        ],
    ),
    "violet_solid_block": (
        "Mourner (Weeping Mask)",
        [
            "...-+##+-...",
            "..-######-..",
            ".-########-.",
            ".-#o####o#-.",
            ".-#o####o#-.",
            ".-#-####-#-.",
            ".-#-####-#-.",
            "..-##oo##-..",
            "..-######-..",
            "...-####-...",
            "....-##-....",
            ".....--.....",
        ],
    ),
    "void_obsidian": (
        "Sculk Monstrosity (Void Beast)",
        [
            "+#..-+.-..#+",
            "-##-####-##-",
            "..-######-..",
            ".-#o####o#-.",
            ".-########-.",
            ".-#+o++o+#-.",
            ".-#oooooo#-.",
            ".-#o+##+o#-.",
            "..-######-..",
            "..-##--##-..",
            "...--..--...",
            "............",
        ],
    ),
}


def paint_mob_chiseled(pal: list[tuple[int, int, int]], motif_rows: list[str], seed: int,
                       accent_pal: list[tuple[int, int, int]] | None = None) -> Image.Image:
    """Paint a 16x16 vanilla/Sift-style carved creature chiseled block matching existing_mob_chiseled.png."""
    f = torus_field(seed + 505, "stone")
    img = Image.new("RGB", (16, 16))

    # 1. Outer classic chiseled frame (top band y=0..1, bottom band y=14..15, side walls x=0 / x=15)
    for y in range(16):
        for x in range(16):
            v = f[y][x]
            if y == 0:
                idx = 0 if (x % 4 == 0) else (1 if v > 0.45 else 2)
            elif y == 1:
                idx = 5 if (x in (0, 15)) else (6 if (x % 3 != 0) else 5)
            elif y == 14:
                idx = 1 if (x in (0, 15)) else (2 if v > 0.45 else 3)
            elif y == 15:
                idx = 6 if (x % 4 != 0) else 5
            elif x == 0:
                idx = 1 if v > 0.42 else 2
            elif x == 15:
                idx = 5 if v < 0.55 else 4
            elif x == 1 or x == 14:
                # Inner recessed gutter framing the 12x12 carved medallion
                idx = 5 if (x == 1 and y < 13) else (4 if v > 0.48 else 5)
            else:
                # Inner 12x12 creature relief
                ch = motif_rows[y - 2][x - 2]
                if ch == ".":
                    idx = 3 if v > 0.58 else (4 if v > 0.28 else 5)
                elif ch == "#":
                    # Top-left lit relief check: if pixel above or left is background/groove, brighten!
                    up_bg = (y == 2) or motif_rows[y - 3][x - 2] in (".", "-", "o")
                    lt_bg = (x == 2) or motif_rows[y - 2][x - 3] in (".", "-", "o")
                    dn_bg = (y == 13) or motif_rows[y - 1][x - 2] in (".", "-", "o")
                    if up_bg or lt_bg:
                        idx = 1 if v > 0.40 else 2
                    elif dn_bg:
                        idx = 3 if v > 0.45 else 4
                    else:
                        idx = 2 if v > 0.48 else 3
                elif ch == "+":
                    idx = 0 if v > 0.35 else 1
                elif ch == "o":
                    idx = 6
                else:  # '-' carved groove
                    idx = 5 if v > 0.40 else 6
            img.putpixel((x, y), pal[idx])

    # Crisp corners on outer frame
    img.putpixel((0, 0), pal[0])
    img.putpixel((15, 15), pal[6])
    img.putpixel((0, 15), pal[3])
    img.putpixel((15, 0), pal[3])

    # Subtle accent flecks on the outer side bands (optional, very restrained so motif stays clean)
    if accent_pal:
        rnd = random.Random(f"ch_acc:{seed}")
        for _ in range(3):
            x = rnd.choice((0, 1, 14, 15))
            y = rnd.randrange(2, 14)
            img.putpixel((x, y), accent_pal[2])
    return img


# ==============================================================================
# 4. Definitions of All 18 Stone Families (Cohesive Palettes + Stage Progression)
# ==============================================================================
# Each entry: (base_hsv, dark_mode, base_style, accent_hsv_or_None, brick_accent_ratio, base_files_spec)
# base_files_spec: list of (filename, style_override, overlay_mode, overlay_amount, hsv_shift_or_None)
FAMILIES = {
    "amber_vein_stone": (
        (265.0, 0.22, 0.38), False, "stone", (36.0, 0.68, 0.68), 0.14,
        [
            ("amber_vein_stone_amber_spread0.png", "stone", "vein", 0.08, None),
            ("amber_vein_stone_amber_spread1.png", "stone", "vein", 0.24, None),
            ("amber_vein_stone_amber_spread2.png", "stone", "vein", 0.42, None),
            ("amber_vein_stone_amber_spread3.png", "stone", "vein", 0.62, None),
        ],
    ),
    "bleached_clay": (
        (16.0, 0.46, 0.64), False, "strata", (34.0, 0.24, 0.84), 0.12,
        [
            ("bleached_clay_bleach0.png", "strata", "clay_streak", 0.16, None),
            ("bleached_clay_bleach1.png", "strata", "clay_streak", 0.36, (20.0, 0.34, 0.72)),
            ("bleached_clay_bleach2.png", "strata", "clay_streak", 0.54, (26.0, 0.22, 0.80)),
        ],
    ),
    "blotched_dark_slate": (
        (18.0, 0.20, 0.40), False, "strata", (175.0, 0.34, 0.50), 0.14,
        [
            ("dark_slate_e.png", "strata", "blotch", 0.30, None),
        ],
    ),
    "dark_stone": (
        (215.0, 0.09, 0.41), False, "stone", None, 0.0,
        [
            ("dark_stone.png", "stone", "none", 0.0, None),
        ],
    ),
    "frost_veined_stone": (
        (198.0, 0.20, 0.58), False, "stone", (192.0, 0.36, 0.82), 0.14,
        [
            ("frost_veined_stone_tintnone_veins0_a.png", "stone", "vein", 0.16, None),
            ("frost_veined_stone_tintnone_veins0_b.png", "stone", "vein", 0.20, None),
            ("frost_veined_stone_tintcrimson_veins1.png", "stone", "vein", 0.30, ("ov", 352.0, 0.52, 0.58)),
            ("frost_veined_stone_tintcrimson_veins2_a.png", "stone", "vein", 0.48, ("ov", 352.0, 0.56, 0.60)),
            ("frost_veined_stone_tintcrimson_veins2_b.png", "stone", "vein", 0.52, ("ov", 352.0, 0.56, 0.60)),
            ("frost_veined_stone_tintcrimson_veins2_c.png", "stone", "vein", 0.56, ("ov", 352.0, 0.56, 0.60)),
            ("frost_veined_stone_tintviolet_veins1.png", "stone", "vein", 0.30, ("ov", 272.0, 0.44, 0.62)),
            ("frost_veined_stone_tintviolet_veins2_a.png", "stone", "vein", 0.48, ("ov", 272.0, 0.48, 0.64)),
            ("frost_veined_stone_tintviolet_veins2_b.png", "stone", "vein", 0.54, ("ov", 272.0, 0.48, 0.64)),
        ],
    ),
    "lichen_stone": (
        (210.0, 0.08, 0.58), False, "stone", (112.0, 0.30, 0.64), 0.16,
        [
            ("lichen_stone_lichen0.png", "stone", "lichen", 0.0, None),
            ("lichen_stone_lichen1_a.png", "stone", "lichen", 0.16, None),
            ("lichen_stone_lichen1_b.png", "stone", "lichen", 0.18, None),
            ("lichen_stone_lichen2_a.png", "stone", "lichen", 0.32, None),
            ("lichen_stone_lichen2_b.png", "stone", "lichen", 0.34, None),
            ("lichen_stone_lichen2_c.png", "stone", "lichen", 0.36, None),
            ("lichen_stone_lichen3.png", "stone", "lichen", 0.50, None),
            ("lichen_stone_lichen4.png", "stone", "lichen", 0.66, None),
        ],
    ),
    "mossy_cobblestone": (
        (210.0, 0.08, 0.50), False, "cobble", (98.0, 0.42, 0.46), 0.18,
        [
            ("mossy_cobblestone_moss0.png", "cobble", "moss", 0.12, None),
            ("mossy_cobblestone_moss1.png", "cobble", "moss", 0.32, None),
            ("mossy_cobblestone_moss2.png", "cobble", "moss", 0.54, None),
        ],
    ),
    "mossy_olive_earth": (
        (54.0, 0.36, 0.44), False, "strata", (88.0, 0.46, 0.44), 0.16,
        [
            ("mossy_olive_earth_moss0.png", "strata", "moss", 0.0, None),
            ("mossy_olive_earth_moss1.png", "strata", "moss", 0.22, None),
            ("mossy_olive_earth_moss2.png", "strata", "moss", 0.42, None),
            ("mossy_olive_earth_moss3.png", "strata", "moss", 0.62, None),
        ],
    ),
    "mossy_smooth_stone": (
        (205.0, 0.09, 0.52), False, "smooth", (102.0, 0.40, 0.48), 0.16,
        [
            ("mossy_smooth_stone_moss0.png", "smooth", "moss", 0.16, None),
            ("mossy_smooth_stone_moss1.png", "smooth", "moss", 0.42, None),
        ],
    ),
    "ridge_stone": (
        (218.0, 0.10, 0.47), False, "ridge", None, 0.0,
        [
            ("ridge_stone_a.png", "ridge", "none", 0.0, None),
            ("ridge_stone_b.png", "ridge", "none", 0.0, None),
            ("ridge_stone_c.png", "ridge", "none", 0.0, None),
            ("ridge_stone_d.png", "ridge", "none", 0.0, None),
        ],
    ),
    "smooth_stone": (
        (200.0, 0.08, 0.56), False, "smooth", None, 0.0,
        [
            ("smooth_stone_a.png", "smooth", "none", 0.0, None),
            ("smooth_stone_b.png", "smooth", "none", 0.0, None),
            ("smooth_stone_c.png", "smooth", "none", 0.0, None),
            ("smooth_stone_d.png", "smooth", "none", 0.0, None),
            ("smooth_stone_e.png", "smooth", "none", 0.0, None),
        ],
    ),
    "stone_variant": (
        (212.0, 0.09, 0.48), False, "stone", None, 0.0,
        [
            ("stone_variant.png", "stone", "none", 0.0, None),
        ],
    ),
    "teal_deep_block": (
        (190.0, 0.46, 0.46), False, "strata", (178.0, 0.54, 0.62), 0.12,
        [
            ("teal_deep_block_depth0.png", "strata", "none", 0.0, (188.0, 0.42, 0.52)),
            ("teal_deep_block_depth1.png", "strata", "none", 0.0, (192.0, 0.48, 0.43)),
            ("teal_deep_block_depth2.png", "strata", "none", 0.0, (196.0, 0.54, 0.34)),
        ],
    ),
    "veined_crimson_stone": (
        (350.0, 0.54, 0.52), False, "stone", (162.0, 0.42, 0.42), 0.14,
        [
            ("veined_crimson_stone_a.png", "stone", "vein", 0.34, None),
            ("veined_crimson_stone_b.png", "stone", "vein", 0.40, None),
        ],
    ),
    "veined_teal_stone": (
        (164.0, 0.56, 0.44), False, "stone", (32.0, 0.42, 0.46), 0.14,
        [
            ("veined_teal_stone_a.png", "stone", "vein", 0.34, None),
            ("veined_teal_stone_b.png", "stone", "vein", 0.40, None),
        ],
    ),
    "violet_marble": (
        (268.0, 0.22, 0.44), False, "marble", (36.0, 0.14, 0.80), 0.20,
        [
            ("violet_marble_a.png", "marble", "clay_streak", 0.34, None),
            ("violet_marble_b.png", "marble", "clay_streak", 0.38, None),
        ],
    ),
    "violet_solid_block": (
        (262.0, 0.32, 0.46), False, "smooth", None, 0.0,
        [
            ("violet_solid_block.png", "smooth", "none", 0.0, None),
        ],
    ),
    "void_obsidian": (
        (266.0, 0.52, 0.22), True, "obsidian", (284.0, 0.58, 0.42), 0.14,
        [
            ("void_obsidian.png", "obsidian", "vein", 0.20, None),
        ],
    ),
}


def main():
    modified_paths: list[Path] = []
    preview_rows: list[tuple[str, str, Image.Image, Image.Image, Image.Image, Image.Image]] = []

    for idx, (stone, (base_hsv, dark_mode, base_style, acc_hsv, br_acc_ratio, base_specs)) in enumerate(FAMILIES.items()):
        seed_base = 1000 + idx * 97
        pal = make_ramp(*base_hsv, dark_mode=dark_mode)
        acc_pal = make_ramp(*acc_hsv, dark_mode=False) if acc_hsv else None

        # 1. Repaint all base variants / stages
        first_base_img = None
        for v_i, (fname, st_ovr, ov_mode, ov_amt, shift) in enumerate(base_specs):
            p = TEX / stone / fname
            backup_once(p)
            use_pal = pal
            use_ov_pal = acc_pal
            if shift is not None:
                if shift[0] == "ov":
                    use_ov_pal = make_ramp(shift[1], shift[2], shift[3], dark_mode=False)
                else:
                    use_pal = make_ramp(*shift, dark_mode=dark_mode)
            img = paint_base_stone(
                use_pal,
                seed=seed_base + v_i * 31,
                style=st_ovr or base_style,
                overlay_pal=use_ov_pal,
                overlay_mode=ov_mode,
                overlay_amount=ov_amt,
            )
            p.parent.mkdir(parents=True, exist_ok=True)
            img.save(p)
            modified_paths.append(p)
            if first_base_img is None:
                first_base_img = img

        # 2. Repaint *_bricks.png
        br_path = TEX / f"{stone}_bricks" / f"{stone}_bricks.png"
        backup_once(br_path)
        br_img = paint_bricks(pal, seed=seed_base + 500, accent_pal=acc_pal, accent_ratio=br_acc_ratio)
        br_path.parent.mkdir(parents=True, exist_ok=True)
        br_img.save(br_path)
        modified_paths.append(br_path)

        # 3. Repaint chiseled_*_bricks.png with carved Sift creature relief
        motif_name, motif_rows = CREATURE_MOTIFS[stone]
        ch_path = TEX / f"{stone}_bricks" / f"chiseled_{stone}_bricks.png"
        backup_once(ch_path)
        ch_img = paint_mob_chiseled(pal, motif_rows, seed=seed_base + 700, accent_pal=acc_pal)
        ch_img.save(ch_path)
        modified_paths.append(ch_path)

        # 4. Repaint chiseled_*_bricks_top.png to match the new upgraded palette
        top_path = TEX / f"{stone}_bricks" / f"chiseled_{stone}_bricks_top.png"
        backup_once(top_path)
        top_img = smooth_top(br_img, f"chiseled_{stone}_bricks_top")
        top_img.save(top_path)
        modified_paths.append(top_path)

        preview_rows.append((stone, motif_name.split(" (")[0], first_base_img, br_img, ch_img, top_img))

    # 5. Record in art_guard & sync recolor_manifest.json
    art_guard.record(*modified_paths)
    manifest_path = Path(__file__).resolve().parent / "recolor_manifest.json"
    if manifest_path.exists():
        mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
        mod_rel = {p.relative_to(RES).as_posix(): p for p in modified_paths}
        synced = 0
        for entry in mdata.get("entries", []):
            if entry["file"] in mod_rel:
                h = hashlib.sha1(mod_rel[entry["file"]].read_bytes()).hexdigest()
                if entry.get("sha1_after") != h:
                    entry["sha1_after"] = h
                    synced += 1
        if synced:
            manifest_path.write_text(json.dumps(mdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"Synced {synced} entries in recolor_manifest.json")

    # 6. Render comprehensive preview sheet (Base | Bricks | Mob Chiseled | Top)
    S = 56
    cols = 3
    rows = (len(preview_rows) + cols - 1) // cols
    cell_w = 4 * S + 26
    cell_h = S + 24
    W = cols * cell_w + 16
    H = rows * cell_h + 36
    sheet = Image.new("RGB", (W, H), (24, 26, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 11)
        tfont = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 14)
    except Exception:
        font = ImageFont.load_default()
        tfont = font

    draw.text(
        (10, 8),
        f"18 Stone Families Repainted ({len(modified_paths)} PNGs) — Base | Bricks | Carved Creature Chiseled | Top",
        fill=(235, 240, 248),
        font=tfont,
    )
    for i, (stone, mob, b_im, br_im, ch_im, top_im) in enumerate(preview_rows):
        r, c = divmod(i, cols)
        x = 10 + c * cell_w
        y = 34 + r * cell_h
        for j, im in enumerate((b_im, br_im, ch_im, top_im)):
            sheet.paste(im.resize((S, S), Image.Resampling.NEAREST), (x + j * (S + 3), y))
        draw.text((x, y + S + 3), f"{stone}  [{mob}]", fill=(205, 212, 224), font=font)

    out_jpg = ROOT / "build/previews/18_stone_families_upgraded.jpg"
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    if sheet.width > 1280:
        nh = round(sheet.height * (1280 / sheet.width))
        sheet = sheet.resize((1280, nh), Image.Resampling.LANCZOS)
    sheet.save(out_jpg, quality=85, optimize=True)
    print(f"Repainted {len(modified_paths)} PNGs across {len(FAMILIES)} stone families!")
    print(f"Saved preview: {out_jpg} ({out_jpg.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
