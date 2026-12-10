"""Audit all chiseled, bricks, smooth, polished, and tile textures using inspect_vanilla_texture.py in-process."""
import importlib.util
import json
import pathlib
import sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources/assets/pysift"
TEX_DIR = RES / "textures/block"
SCRIPT = ROOT / ".agent/skills/minecraft-texture-crafter/scripts/inspect_vanilla_texture.py"

spec = importlib.util.spec_from_file_location("ivt", SCRIPT)
ivt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ivt)


def audit_file(path: pathlib.Path, kind: str = "block"):
    img = Image.open(path).convert("RGBA")
    info = ivt.analyze_texture(path.name, img)
    adv = ivt.advanced_checks(info, kind, None)
    warns = []
    # Check [1] value span
    dark_mode = ivt.is_dark_palette(info["palette_sorted"])
    min_span = 0.11 if dark_mode else 0.22
    if info["lum_span"] < min_span:
        warns.append(f"[1] ΔLum={info['lum_span']:.2f}<{min_span}")
    # Check [2] hue shift
    if len(info["palette_sorted"]) >= 2:
        th, _, _ = ivt.rgb_to_hsv_deg(*info["palette_sorted"][0][0])
        bh, _, _ = ivt.rgb_to_hsv_deg(*info["palette_sorted"][-1][0])
        dh = min(abs(th - bh), 360.0 - abs(th - bh))
        if dh < 8.0:
            warns.append(f"[2] ΔH={dh:.1f}°<8°")
    # Check [3] pure black/white
    if info["pure_black_coords"] or info["pure_white_coords"]:
        warns.append(f"[3] pure B/W: {len(info['pure_black_coords'])}/{len(info['pure_white_coords'])}")
    # Check [4] orphan
    orph_ratio = len(info["orphan_coords"]) / max(1, info["total_opaque"]) * 100.0
    if orph_ratio > 25.0:
        warns.append(f"[4] orphans={orph_ratio:.1f}%>25%")
    # Advanced checks
    for name, status, note in adv:
        if status != "✅":
            warns.append(f"{name}: {note}")
    return warns


def run_group(paths, label, kind_fn):
    flat, other = [], []
    for p in paths:
        rel = p.relative_to(TEX_DIR).as_posix()
        warns = audit_file(p, kind_fn(p))
        if any("[18]" in w for w in warns):
            flat.append((rel, warns))
        elif warns:
            other.append((rel, warns))
    print(f"\n=== {label}: {len(paths)} total | {len(flat)} FLAT [18] | {len(other)} other warnings ===")
    for rel, w in flat:
        short = [x.split(" → ")[0] for x in w]
        print(f"  FLAT: {rel} -> {' | '.join(short)}")
    for rel, w in other:
        short = [x.split(" → ")[0] for x in w]
        print(f"  WARN: {rel} -> {' | '.join(short)}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    chiseled_tops = sorted(p for p in TEX_DIR.rglob("*.png") if "chiseled" in p.stem and p.stem.endswith("_top"))
    chiseled_sides = sorted(p for p in TEX_DIR.rglob("*.png") if "chiseled" in p.stem and not p.stem.endswith("_top"))
    bricks = sorted(p for p in TEX_DIR.rglob("*.png") if "brick" in p.stem and "chiseled" not in p.stem)
    smooth_pol = sorted(p for p in TEX_DIR.rglob("*.png") if ("smooth_" in p.stem or "polished_" in p.stem) and "chiseled" not in p.stem)

    run_group(chiseled_tops, "CHISELED TOPS", lambda _: "block")
    run_group(chiseled_sides, "CHISELED SIDES", lambda _: "chiseled")
    run_group(bricks, "BRICKS", lambda _: "bricks")
    run_group(smooth_pol, "SMOOTH & POLISHED", lambda _: "block")

    # Also check chiseled blockstates using cube_all
    bs_dir = RES / "blockstates"
    print("\n=== Chiseled blockstates using cube_all (no separate top) ===")
    for bs in sorted(bs_dir.glob("*chiseled*.json")):
        d = json.loads(bs.read_text(encoding="utf-8"))
        v = next(iter(d.get("variants", {}).values()))
        if isinstance(v, list):
            v = v[0]
        mpath = RES / "models" / (v["model"].split(":", 1)[1] + ".json")
        m = json.loads(mpath.read_text(encoding="utf-8"))
        if m.get("parent") != "minecraft:block/cube_column":
            print(f"  {bs.stem}: parent={m.get('parent')} textures={m.get('textures')}")


if __name__ == "__main__":
    main()
