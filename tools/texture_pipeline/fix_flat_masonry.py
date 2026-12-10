"""Batch-fix overly smooth chiseled tops, flat procedural chiseled sides, chiseled_soulshale cube_column,
and flat standalone chiseled/brick/smooth stone textures, with automatic backups and before/after preview.

Usage: python -I tools/texture_pipeline/fix_flat_masonry.py
"""
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/pysift"
TEX = RES / "textures/block"
BACKUP_DIR = ROOT / ".texture_backups/flat_masonry_20261125"

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools"))
import art_guard
from chiseled_tops import PROTECTED_TOPS, column_model, lum, paint_chiseled_side, smooth_top, stone_palette

# 18 flat procedural chiseled_*_bricks.png sides from old building_sets.py
FLAT_PROCEDURAL_CHISELED_SIDES = [
    "amber_vein_stone_bricks/chiseled_amber_vein_stone_bricks.png",
    "bleached_clay_bricks/chiseled_bleached_clay_bricks.png",
    "blotched_dark_slate_bricks/chiseled_blotched_dark_slate_bricks.png",
    "dark_stone_bricks/chiseled_dark_stone_bricks.png",
    "frost_veined_stone_bricks/chiseled_frost_veined_stone_bricks.png",
    "lichen_stone_bricks/chiseled_lichen_stone_bricks.png",
    "mossy_cobblestone_bricks/chiseled_mossy_cobblestone_bricks.png",
    "mossy_olive_earth_bricks/chiseled_mossy_olive_earth_bricks.png",
    "mossy_smooth_stone_bricks/chiseled_mossy_smooth_stone_bricks.png",
    "ridge_stone_bricks/chiseled_ridge_stone_bricks.png",
    "smooth_stone_bricks/chiseled_smooth_stone_bricks.png",
    "stone_variant_bricks/chiseled_stone_variant_bricks.png",
    "teal_deep_block_bricks/chiseled_teal_deep_block_bricks.png",
    "veined_crimson_stone_bricks/chiseled_veined_crimson_stone_bricks.png",
    "veined_teal_stone_bricks/chiseled_veined_teal_stone_bricks.png",
    "violet_marble_bricks/chiseled_violet_marble_bricks.png",
    "violet_solid_block_bricks/chiseled_violet_solid_block_bricks.png",
    "void_obsidian_bricks/chiseled_void_obsidian_bricks.png",
]

# Standalone flat textures whose original motif/silhouette must be preserved while adding Jappa micro-grain & contrast
FLAT_MOTIF_TEXTURES = [
    "chiseled_stone_frame/chiseled_stone_frame.png",
    "meander_stone_bricks/meander_stone_bricks.png",
    "stone_bricks/stone_bricks_d.png",
    "stone_bricks/stone_bricks_e.png",
    "smooth_stone/smooth_stone_a.png",
    "smooth_stone/smooth_stone_b.png",
    "smooth_stone/smooth_stone_c.png",
    "smooth_stone/smooth_stone_d.png",
    "smooth_stone/smooth_stone_e.png",
    "mossy_smooth_stone/mossy_smooth_stone_moss0.png",
    "void_stone/smooth_void_stone.png",
    "void_stone/smooth_void_stone_slab_side.png",
]


def backup_once(path: Path) -> Path:
    """Copy original texture to BACKUP_DIR once so re-runs always read true pre-fix originals."""
    rel = path.relative_to(TEX)
    dst = BACKUP_DIR / rel
    if not dst.exists() and path.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)
    return dst if dst.exists() else path


def enhance_motif_texture(orig_img: Image.Image, seed: str) -> Image.Image:
    """Preserve the original carved/brick/smooth silhouette while upgrading palette contrast,
    direction-aware Hue Shifting, and 2-3 px organic stone-grain micro-texture on flat zones."""
    src = orig_img.convert("RGB")
    w, h = src.size
    pal = stone_palette(src)  # pal[0]=lightest .. pal[6]=darkest

    # Compute original luminance rank per pixel so original light/dark features stay 100% faithful
    lums = [lum(src.getpixel((x, y))) for y in range(h) for x in range(w)]
    lo, hi = min(lums), max(lums)
    span = max(1e-4, hi - lo)

    # Map original relative luminance to palette index 0..6 (0=brightest, 6=darkest)
    # For very low-contrast smooth stones (span < 0.12), map into the middle 2..4 range so
    # organic 2-3 px stone-grain clusters add subtle Jappa relief without over-contrasting streaks.
    grid = [[3] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            t = (lum(src.getpixel((x, y))) - lo) / span  # 0=darkest .. 1=brightest
            if span < 0.12:
                idx = round((1.0 - t) * 2.4 + 1.8)  # 2..4
            else:
                idx = round((1.0 - t) * 5.0 + 0.5)  # 1..5, extremes 0/6
            grid[y][x] = max(0, min(6, idx))

    # Detect flat patches and break them up with organic 2-3 px stone-grain clusters (±1 step)
    rnd = random.Random(f"motif_v3:{seed}")
    out_grid = [row[:] for row in grid]
    shapes = (
        ((0, 0), (1, 0)),
        ((0, 0), (0, 1)),
        ((0, 0), (1, 0), (0, 1)),
        ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (2, 0)),
    )
    passes = 72 if span < 0.12 else 58
    for _ in range(passes):
        x, y = rnd.randrange(0, w), rnd.randrange(0, h)
        base_idx = grid[y][x]
        if base_idx in (0, 6) and span >= 0.12:
            continue
        delta = rnd.choice((-1, 1))
        new_idx = max(1, min(5, base_idx + delta))
        for dx, dy in rnd.choice(shapes):
            nx, ny = (x + dx) % w, (y + dy) % h
            if grid[ny][nx] == base_idx:
                out_grid[ny][nx] = new_idx

    # For very flat smooth stones, also add subtle 1 px bevel accents on top-left (#1) & bottom-right (#5)
    if span < 0.12:
        out_grid[0][0] = 0
        out_grid[h - 1][w - 1] = 6
        for i in range(1, w - 1):
            if i % 3 != 0:
                out_grid[0][i] = min(out_grid[0][i], 1)
                out_grid[h - 1][i] = max(out_grid[h - 1][i], 5)

    # Ensure top-left specular accent on brightest original pixel(s) and deep shadow on darkest
    out = Image.new("RGB", (w, h))
    for y in range(h):
        for x in range(w):
            out.putpixel((x, y), pal[out_grid[y][x]])
    return out


def main():
    before_after: list[tuple[str, Image.Image, Image.Image]] = []

    # 1. Fix all 29 flat chiseled*_top.png (preserving the 4 PROTECTED_TOPS and chiseled_soulshale_top)
    top_count = 0
    for top_png in sorted(TEX.rglob("chiseled*_top.png")):
        if top_png.stem in PROTECTED_TOPS or top_png.stem == "chiseled_soulshale_top":
            continue
        orig_path = backup_once(top_png)
        orig_img = Image.open(orig_path).convert("RGB")
        # Source color from matching bricks texture (or side chiseled texture if no bricks)
        side_png = top_png.with_name(top_png.name.replace("_top.png", ".png"))
        bricks_png = side_png.with_name(side_png.name.replace("chiseled_", "", 1))
        color_src_path = bricks_png if bricks_png.exists() else side_png
        # Use backup of color source if available so palette matches original stone
        b_src = BACKUP_DIR / color_src_path.relative_to(TEX)
        color_src = Image.open(b_src if b_src.exists() else color_src_path).convert("RGBA")

        new_img = smooth_top(color_src, top_png.stem)
        new_img.save(top_png)
        art_guard.record(top_png)
        top_count += 1
        before_after.append((top_png.stem, orig_img, new_img))

    # 2. Convert chiseled_soulshale from cube_all to cube_column + paint chiseled_soulshale_top.png
    soul_side = TEX / "soulshale/chiseled_soulshale.png"
    soul_top = TEX / "soulshale/chiseled_soulshale_top.png"
    soul_model = RES / "models/block/chiseled_soulshale/chiseled_soulshale.json"
    if soul_side.exists() and soul_model.exists():
        m = json.loads(soul_model.read_text(encoding="utf-8"))
        side_ref = m.get("textures", {}).get("all") or m.get("textures", {}).get("side")
        if side_ref:
            soul_top_img = smooth_top(Image.open(soul_side).convert("RGBA"), "chiseled_soulshale_top")
            soul_top_img.save(soul_top)
            art_guard.record(soul_top)
            soul_model.write_text(
                json.dumps(column_model(side_ref, side_ref + "_top"), indent=2) + "\n",
                encoding="utf-8",
            )
            before_after.append(("chiseled_soulshale_top (NEW)", Image.open(soul_side).convert("RGB"), soul_top_img))
            print("Converted chiseled_soulshale to cube_column + painted chiseled_soulshale_top.png")

    # 3. Fix all 18 flat procedural chiseled_*_bricks.png sides
    side_count = 0
    for rel in FLAT_PROCEDURAL_CHISELED_SIDES:
        p = TEX / rel
        if not p.exists():
            continue
        orig_path = backup_once(p)
        orig_img = Image.open(orig_path).convert("RGB")
        # Derive palette from the matching bricks texture (or original side)
        bricks_p = p.with_name(p.name.replace("chiseled_", "", 1))
        color_src = Image.open(bricks_p if bricks_p.exists() else orig_path).convert("RGBA")
        new_img = paint_chiseled_side(color_src, seed=p.stem)
        new_img.save(p)
        art_guard.record(p)
        side_count += 1
        before_after.append((p.stem, orig_img, new_img))

    # 4. Fix standalone flat motif textures (preserving original carved/brick/smooth geometry)
    motif_count = 0
    for rel in FLAT_MOTIF_TEXTURES:
        p = TEX / rel
        if not p.exists():
            continue
        orig_path = backup_once(p)
        orig_img = Image.open(orig_path).convert("RGB")
        new_img = enhance_motif_texture(orig_img, seed=p.stem)
        new_img.save(p)
        art_guard.record(p)
        motif_count += 1
        before_after.append((p.stem, orig_img, new_img))

    # 4b. Sync sha1_after in recolor_manifest.json for any modified files already tracked there
    manifest_path = Path(__file__).resolve().parent / "recolor_manifest.json"
    if manifest_path.exists():
        mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
        updated_m = 0
        for entry in mdata.get("entries", []):
            fpath = RES / entry["file"]
            if fpath.exists() and (BACKUP_DIR / fpath.relative_to(TEX)).exists():
                h = hashlib.sha1(fpath.read_bytes()).hexdigest()
                if entry.get("sha1_after") != h:
                    entry["sha1_after"] = h
                    updated_m += 1
        if updated_m:
            manifest_path.write_text(json.dumps(mdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"Synced {updated_m} entries in recolor_manifest.json")

    # 5. Render compact Before -> After comparison sheet (JPEG < 180 KB for artifact)
    S = 48
    per_row = 6
    cell_w = 2 * S + 18
    cell_h = S + 22
    rows = (len(before_after) + per_row - 1) // per_row
    W = per_row * cell_w + 16
    H = rows * cell_h + 34
    sheet = Image.new("RGB", (W, H), (26, 28, 34))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 10)
        title_font = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 13)
    except Exception:
        font = ImageFont.load_default()
        title_font = font

    draw.text(
        (10, 8),
        f"Before (Left) -> After (Right) | {top_count} Chiseled Tops + 1 Soulshale Top + {side_count} Chiseled Sides + {motif_count} Flat Motifs",
        fill=(235, 240, 248),
        font=title_font,
    )
    for idx, (label, before, after) in enumerate(before_after):
        r, c = divmod(idx, per_row)
        x = 10 + c * cell_w
        y = 32 + r * cell_h
        sheet.paste(before.resize((S, S), Image.Resampling.NEAREST), (x, y))
        sheet.paste(after.resize((S, S), Image.Resampling.NEAREST), (x + S + 4, y))
        short = label.replace("chiseled_", "c_").replace("_bricks", "")[:19]
        draw.text((x, y + S + 2), short, fill=(195, 202, 214), font=font)

    out_jpg = ROOT / "build/previews/flat_masonry_before_after.jpg"
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    # Keep width <= 1280 for proxy-safe artifacts
    if sheet.width > 1280:
        nh = round(sheet.height * (1280 / sheet.width))
        sheet = sheet.resize((1280, nh), Image.Resampling.LANCZOS)
    sheet.save(out_jpg, quality=84, optimize=True)
    print(f"Fixed {top_count} chiseled tops + 1 soulshale top + {side_count} chiseled sides + {motif_count} standalone flat textures.")
    print(f"Saved preview: {out_jpg} ({out_jpg.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
