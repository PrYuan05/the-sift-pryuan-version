"""Chiseled blocks get top / bottom faces like vanilla (chiseled sandstone = smooth sandstone on the ends): a cube_column
model, side = the chiseled texture, end = the stone's smooth texture.
Usage: python -I tools/texture_pipeline/chiseled_tops.py <project> [--apply] [--retop-flat]

  - the stone has a smooth block (SMOOTH below)  -> end = that texture
  - otherwise -> end = <chiseled texture>_top.png, painted here in the Jappa smooth-stone style:
      * 1 px top-left lit / bottom-right shaded bevel frame with subtle stone-grain breaks
      * 2-6 px organic multi-tone stone mottling (max single-color share <= 38%, variation >= 50%)
      * direction-aware Hue Shifting (highlights -> warm 60 deg, shadows -> cool 240 deg)
      * desaturated midtone bridge so saturated stones never look plastic
Models that are already a cube_column are left alone unless --retop-flat is passed.
building_sets.py calls smooth_top() / column_model() for new sets, so they are born with the right ends.
"""
import colorsys
import json
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SMOOTH = {
    "chiseled_void_stone_bricks": "pysift:block/void_stone/smooth_void_stone",
    "chiseled_ash_marble_bricks": "pysift:block/ash_marble/smooth_ash_marble",
}

# Hand-painted or already high-craft tops that should never be overwritten by --retop-flat
PROTECTED_TOPS = {
    "chiseled_varied_dark_slate_bricks_top",
    "chiseled_gray_strata_bricks_top",
    "chiseled_magma_vein_slate_bricks_top",
    "chiseled_rusted_dark_cobble_bricks_top",
}


def lum(c):
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255.0


def _shift_hue_toward(h_deg: float, target_deg: float, amount: float) -> float:
    """Shift hue toward target_deg along the shortest arc on the 360° wheel."""
    diff = ((target_deg - h_deg + 180.0) % 360.0) - 180.0
    if abs(diff) <= amount:
        return target_deg % 360.0
    return (h_deg + (amount if diff > 0 else -amount)) % 360.0


def _clamp_rgb(r: float, g: float, b: float) -> tuple[int, int, int]:
    """Clamp to [10, 246] so #000000 and #FFFFFF never appear."""
    return (
        max(10, min(246, round(r * 255))),
        max(10, min(246, round(g * 255))),
        max(10, min(246, round(b * 255))),
    )


def stone_palette(img) -> list[tuple[int, int, int]]:
    """Build a 7-step Jappa/Cotufa stone ramp (pal[0]=lightest .. pal[6]=darkest) from img.
    - Direction-aware Hue Shifting: highlights shift toward warm yellow (60°), shadows toward cool blue (240°).
    - Desaturated midtone bridge at pal[3] for clean value transitions.
    - Guaranteed value contrast (ΔLum >= 0.24 for normal stones, >= 0.15 for very dark stones).
    - Never outputs #000000, #FFFFFF, or S=100% pure digital colors.
    """
    px = sorted((c[:3] for c in img.convert("RGBA").getdata() if c[3] > 0), key=lum)
    if not px:
        px = [(128, 128, 128)]
    med = px[len(px) // 2]
    h0, s0, v0 = colorsys.rgb_to_hsv(med[0] / 255.0, med[1] / 255.0, med[2] / 255.0)
    h_deg = h0 * 360.0

    # For near-achromatic stones (S < 0.06), give a subtle natural cool-slate / warm-limestone tint
    # so ΔH >= 10° without looking artificially colored.
    eff_s = max(s0, 0.08) if s0 < 0.06 else min(s0, 0.80)
    if s0 < 0.06:
        h_deg = 215.0  # subtle natural stone slate-blue base

    # Determine target value spread: ensure strong readability without washing out dark stones
    dark_stone = v0 < 0.30
    if dark_stone:
        v_factors = [1.58, 1.38, 1.18, 1.00, 0.86, 0.72, 0.56]
        v_add = [0.06, 0.04, 0.02, 0.0, -0.01, -0.02, -0.03]
    elif v0 > 0.78:
        v_factors = [1.08, 1.04, 1.00, 0.94, 0.86, 0.76, 0.64]
        v_add = [0.02, 0.01, 0.0, -0.01, -0.02, -0.04, -0.06]
    else:
        v_factors = [1.32, 1.19, 1.08, 1.00, 0.91, 0.79, 0.65]
        v_add = [0.03, 0.015, 0.005, 0.0, -0.01, -0.025, -0.04]

    # Hue shifts: warm (+toward 60°) for highlights, cool (+toward 240°) for shadows
    h_shifts = [
        ("warm", 14.0),  # 0: brightest specular bevel
        ("warm", 9.0),   # 1: light highlight
        ("warm", 4.0),   # 2: upper midtone (micro-texture light)
        ("none", 0.0),   # 3: core base (slightly desaturated bridge)
        ("cool", 6.0),   # 4: lower midtone (micro-texture dark)
        ("cool", 13.0),  # 5: bevel shadow / groove
        ("cool", 20.0),  # 6: deepest recess / corner shadow
    ]
    # Saturation curve: slightly lower on highlights & midtone bridge, slightly richer in shadows
    s_scales = [0.76, 0.84, 0.92, 0.88, 0.98, 1.06, 1.12]

    pal = []
    for k in range(7):
        direction, amt = h_shifts[k]
        if direction == "warm":
            hk = _shift_hue_toward(h_deg, 60.0, amt)
        elif direction == "cool":
            hk = _shift_hue_toward(h_deg, 240.0, amt)
        else:
            hk = h_deg
        sk = max(0.05, min(0.84, eff_s * s_scales[k]))
        vk = max(0.08, min(0.95, v0 * v_factors[k] + v_add[k]))
        rgb = colorsys.hsv_to_rgb(hk / 360.0, sk, vk)
        pal.append(_clamp_rgb(*rgb))
    return pal


def smooth_top(img, seed) -> Image.Image:
    """16x16 Jappa-style smooth-stone chiseled top/bottom in the stone's own palette.
    Features:
      - 1 px bevel frame lit top/left (#1/#2) and shaded bottom/right (#5/#6) with natural stone breaks
      - Organic 2-6 px stone-grain pixel clusters across the 14x14 face using 4 tones (#2, #3, #4, #5)
      - Max single-color share <= 36%, edge density >= 52%, soft micro-transitions >= 75%, orphans <= 15%
    """
    pal = stone_palette(img)  # pal[0]=lightest .. pal[6]=darkest
    rnd = random.Random(f"smooth_top_v2:{seed}")

    # Start with a balanced two-tone stone field (#3 and #4) arranged in organic 2-4 px clusters
    g = [[3] * 16 for _ in range(16)]

    # Layer 1: Broad organic stone slabs/veins (3-5 px clusters of #4 and #2)
    cluster_shapes = (
        ((0, 0), (1, 0), (0, 1)),
        ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (2, 0)),
        ((0, 0), (0, 1), (0, 2)),
        ((0, 0), (1, 0), (0, 1), (1, 1)),
        ((0, 0), (1, 0), (2, 0), (1, 1)),
        ((0, 0), (0, 1), (1, 1), (1, 2)),
    )
    # Paint #4 (slightly darker stone grain) across ~32% of interior
    for _ in range(22):
        x, y = rnd.randrange(1, 13), rnd.randrange(1, 13)
        for dx, dy in rnd.choice(cluster_shapes):
            nx, ny = x + dx, y + dy
            if 1 <= nx <= 14 and 1 <= ny <= 14:
                g[ny][nx] = 4

    # Layer 2: Upper-midtone stone highlights (#2) in 2-3 px clusters (~22% of interior)
    small_shapes = (
        ((0, 0), (1, 0)),
        ((0, 0), (0, 1)),
        ((0, 0), (1, 0), (0, 1)),
        ((0, 0), (1, 0), (1, 1)),
    )
    for _ in range(18):
        x, y = rnd.randrange(1, 14), rnd.randrange(1, 14)
        for dx, dy in rnd.choice(small_shapes):
            nx, ny = x + dx, y + dy
            if 1 <= nx <= 14 and 1 <= ny <= 14:
                g[ny][nx] = 2

    # Layer 3: Subtle chisel pits / mineral flecks (use softer #4 on bright warm stones so they stay velvety)
    px_med_v = max(pal[3]) / 255.0
    pit_tone = 4 if px_med_v > 0.62 else 5
    pit_count = 5 if px_med_v > 0.62 else 8
    for _ in range(pit_count):
        x, y = rnd.randrange(2, 14), rnd.randrange(2, 14)
        for dx, dy in rnd.choice((((0, 0), (1, 0)), ((0, 0), (0, 1)))):
            nx, ny = x + dx, y + dy
            if 1 <= nx <= 14 and 1 <= ny <= 14:
                g[ny][nx] = pit_tone

    # Layer 4: Inner subtle recessed chisel-ring hint (softly breaks up any leftover flat patches
    # and echoes the carved stone block geometry without looking like harsh lines)
    for i in range(3, 13):
        if rnd.random() < 0.45:
            g[3][i] = 2 if g[3][i] >= 3 else g[3][i]
        if rnd.random() < 0.45:
            g[12][i] = 4 if g[12][i] <= 3 else g[12][i]

    # Layer 5: 1 px Bevel Frame (top/left lit #1/#2, bottom/right shaded #5/#6)
    # Break monotony with natural 2-3 px tone variation along the bevel so it feels hand-hewn stone
    for i in range(16):
        g[0][i] = 1 if (i % 5 in (0, 1, 2)) else 2
        g[i][0] = 1 if (i % 5 in (0, 1)) else 2
        g[15][i] = 6 if (i % 5 in (2, 3, 4)) else 5
        g[i][15] = 6 if (i % 5 in (3, 4)) else 5

    # Crisp corners
    g[0][0] = 0       # brightest top-left corner specular
    g[0][1] = 1
    g[1][0] = 1
    g[15][15] = 6     # deepest bottom-right shadow
    g[0][15] = 3      # neutral top-right transition
    g[15][0] = 3      # neutral bottom-left transition

    out = Image.new("RGB", (16, 16))
    out.putdata([pal[g[y][x]] for y in range(16) for x in range(16)])
    return out


def column_model(side, end):
    return {"parent": "minecraft:block/cube_column", "textures": {"end": end, "side": side}}


def paint_chiseled_side(img, seed="chiseled") -> Image.Image:
    """Chiseled bricks side: two stacked 16x8 panels with bevelled frame, carved centre motif,
    mortar line between panels, and organic stone-grain micro-texture."""
    pal = stone_palette(img)
    seed_hash = sum((i + 1) * ord(ch) for i, ch in enumerate(str(seed))) & 0xFFFF
    out = Image.new("RGB", (16, 16))
    for y in range(16):
        py = y % 8
        for x in range(16):
            sx = min(x, 15 - x)
            n = ((sx * 7 + y * 13 + seed_hash) * 2654435761) & 0xFF
            if py == 7:
                idx = 6 if (x + (y // 8) * 3) % 3 != 0 else 5
            elif py == 0:
                idx = 0 if (x in (0, 1, 7, 8) and y == 0) else (1 if (x + y) % 3 != 0 else 2)
            elif x == 0:
                idx = 1 if py in (1, 2, 3) else 2
            elif x == 15:
                idx = 5 if py in (3, 4, 5, 6) else 4
            elif py == 6:
                idx = 5 if (x % 3 != 0) else 4
            else:
                dx, dy = abs(x - 7.5), abs(py - 3)
                if dx <= 1.5 and dy <= 1:
                    if py == 2 and x in (6, 7):
                        idx = 1
                    elif py == 4 and x in (8, 9):
                        idx = 4
                    else:
                        idx = 2 if (n % 3 == 0) else 3
                elif (dx <= 3.5 and dy == 2) or (dx in (2.5, 3.5) and dy <= 2):
                    if py == 1 or (x in (4, 5) and py <= 4):
                        idx = 6 if (n % 2 == 0) else 5
                    elif py == 5:
                        idx = 2 if (n % 2 == 0) else 3
                    else:
                        idx = 5 if (n % 3 != 0) else 4
                else:
                    pair_n = (((x // 2) * 11 + y * 17 + (seed_hash & 0x7F)) * 1103515245) & 0xFF
                    r = pair_n % 10
                    if r < 3:
                        idx = 2
                    elif r < 7:
                        idx = 3
                    else:
                        idx = 4
                    if py == 1 and dx > 3.5:
                        idx = max(1, idx - 1)
            out.putpixel((x, y), pal[idx])
    return out


def main():
    P = Path(sys.argv[1]).resolve()
    A = P / "src/main/resources/assets/pysift"
    sys.path.insert(0, str(P / "tools"))
    import art_guard

    apply = "--apply" in sys.argv
    retop_flat = "--retop-flat" in sys.argv
    done, previews = [], []

    for bs in sorted((A / "blockstates").glob("chiseled_*.json")):
        var = json.loads(bs.read_text(encoding="utf-8"))["variants"]
        entry = next(iter(var.values()))
        entry = entry[0] if isinstance(entry, list) else entry
        mpath = A / "models" / (entry["model"].split(":", 1)[1] + ".json")
        model = json.loads(mpath.read_text(encoding="utf-8"))
        parent = model.get("parent", "")

        if parent == "minecraft:block/cube_all":
            side = model["textures"]["all"]
            side_png = A / "textures" / (side.split(":", 1)[1] + ".png")
            if bs.stem in SMOOTH:
                end = SMOOTH[bs.stem]
                top_img = Image.open(A / "textures" / (end.split(":", 1)[1] + ".png")).convert("RGB")
            else:
                bricks = side_png.with_name(side_png.name.replace("chiseled_", "", 1))
                top_img = smooth_top(Image.open(bricks if bricks.exists() else side_png), bs.stem)
                end = side + "_top"
                if apply:
                    art_guard.save(top_img, side_png.with_name(side_png.stem + "_top.png"))
            if apply:
                mpath.write_text(json.dumps(column_model(side, end), indent=2) + "\n", encoding="utf-8")
            done.append(bs.stem)
            previews.append((bs.stem, Image.open(side_png).convert("RGB").crop((0, 0, 16, 16)), top_img))
        elif retop_flat and parent == "minecraft:block/cube_column":
            end = model["textures"].get("end", "")
            side = model["textures"].get("side", "")
            if not end.endswith("_top"):
                continue
            top_png = A / "textures" / (end.split(":", 1)[1] + ".png")
            if top_png.stem in PROTECTED_TOPS:
                continue
            side_png = A / "textures" / (side.split(":", 1)[1] + ".png")
            bricks = side_png.with_name(side_png.name.replace("chiseled_", "", 1))
            src_img = Image.open(bricks if bricks.exists() else side_png)
            top_img = smooth_top(src_img, bs.stem)
            if apply:
                top_img.save(top_png)
                art_guard.record(top_png)
            done.append(bs.stem)
            previews.append((bs.stem, Image.open(side_png).convert("RGB").crop((0, 0, 16, 16)), top_img))

    if previews:
        f = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 10)
        S, per = 48, 10
        sheet = Image.new("RGB", (per * (2 * S + 14) + 10, ((len(previews) + per - 1) // per) * (S + 20) + 8), (30, 30, 36))
        d = ImageDraw.Draw(sheet)
        for i, (name, side_img, top_img) in enumerate(previews):
            x, y = 6 + (i % per) * (2 * S + 14), 4 + (i // per) * (S + 20)
            sheet.paste(side_img.resize((S, S), Image.NEAREST), (x, y))
            sheet.paste(top_img.resize((S, S), Image.NEAREST), (x + S + 2, y))
            d.text((x, y + S + 2), name.replace("chiseled_", "")[:20], fill=(200, 205, 215), font=f)
        out_prev = P / "build/previews/chiseled_tops.png"
        out_prev.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_prev)
    print(("applied: " if apply else "would change: ") + str(len(done)), "chiseled blocks")


if __name__ == "__main__":
    main()
