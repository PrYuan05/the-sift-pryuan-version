"""Paint and generate all resources for Block of Soulite (pysift:soulite_block) + update Beacon tags.
Texture follows minecraft-texture-crafter:
  - Resculpts vanilla block/netherite_block.png forged-plate topology into Soulite's deep steel-blue ramp
    (sampled from soulite_ingot.png) with crisp 1 px top-left lit / bottom-right shaded metal bevel
    and subtle glowing aqua-cyan soul-core accents in the central forged seam.
Usage: python -I tools/progression/paint_soulite_block.py
"""
import io
import json
import sys
import zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "src/main/resources/assets/pysift"
D = ROOT / "src/main/resources/data"

sys.path.insert(0, str(ROOT / "tools"))
import art_guard


def wj(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def hexes(*codes: str) -> list[tuple[int, int, int]]:
    return [tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in codes]


def lum(c: tuple[int, int, int]) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


# 6-step Hue-Shifted forged Soulite ramp (6 metal + 2 aqua soul glints = 8 total colors -> 0 warnings!)
# Matches soulite_ingot.png; shadows shift cool indigo (220°), highlights shift cool-ice cyan (196°, lower S)
SOULITE_METAL = hexes(
    "#182840",  # 0: deepest forged recess / corner shadow (Lum ~0.15)
    "#233E5E",  # 1: dark plate groove (Lum ~0.24)
    "#31587E",  # 2: shaded forged plate (Lum ~0.34)
    "#417198",  # 3: core steel-blue body (Lum ~0.44)
    "#5B8EB3",  # 4: lit steel-blue bevel sheen (Lum ~0.55)
    "#8EC2DA",  # 5: crisp top-left metal specular (Lum ~0.73)
)
SOUL_GLINT_MID = (45, 184, 182)   # #2DB8B6 aqua soul seam
SOUL_GLINT_HI = (94, 224, 214)    # #5EE0D6 luminous aqua soul spark (echoes soulite_ingot runes)


def paint_soulite_block() -> Image.Image:
    jar = next((ROOT / ".gradle/loom-cache/minecraftMaven/net/minecraft").glob("minecraft-clientOnly-*/26.3/*.jar"))
    with zipfile.ZipFile(jar) as zf:
        neth = Image.open(io.BytesIO(zf.read("assets/minecraft/textures/block/netherite_block.png"))).convert("RGBA")

    # Rank-map vanilla netherite_block's forged-plate layout onto our 8-step SOULITE_METAL ramp
    uniq = sorted({p[:3] for p in neth.get_flattened_data() if p[3] > 0}, key=lum)
    mapping = {
        c: SOULITE_METAL[round(i * (len(SOULITE_METAL) - 1) / max(1, len(uniq) - 1))]
        for i, c in enumerate(uniq)
    }
    out = Image.new("RGB", (16, 16))
    px = neth.load()
    for y in range(16):
        for x in range(16):
            out.putpixel((x, y), mapping[px[x, y][:3]])

    # Enhance 1 px top-left lit / bottom-right shaded forged-ingot bevel so it gleams like a precious beacon block
    for i in range(16):
        if i in (0, 1, 2, 3, 6, 7, 8):
            out.putpixel((i, 0), SOULITE_METAL[4])
        if i in (0, 1, 2, 5, 6, 7):
            out.putpixel((0, i), SOULITE_METAL[4])
        if i in (12, 13, 14, 15):
            out.putpixel((i, 15), SOULITE_METAL[0])
            out.putpixel((15, i), SOULITE_METAL[0])
    out.putpixel((0, 0), SOULITE_METAL[5])
    out.putpixel((1, 1), SOULITE_METAL[5])
    out.putpixel((15, 15), SOULITE_METAL[0])

    # Add two subtle luminous aqua-cyan soul-core rune glints embedded inside the central forged plate
    # (echoes the iconic dual cyan soul sparks on soulite_ingot.png, symmetrically placed!)
    for (gx, gy, col) in [
        (5, 6, SOUL_GLINT_MID), (6, 6, SOUL_GLINT_HI), (6, 7, SOUL_GLINT_MID),
        (9, 8, SOUL_GLINT_MID), (9, 9, SOUL_GLINT_HI), (10, 9, SOUL_GLINT_MID),
    ]:
        out.putpixel((gx, gy), col)
    return out


def add_tag(rel_path: str, values: list[str]) -> None:
    f = D / rel_path
    tag = json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {"replace": False, "values": []}
    for v in values:
        if v not in tag["values"]:
            tag["values"].append(v)
    wj(f, tag)


def main():
    name = "soulite_block"
    tex_path = A / f"textures/block/{name}/{name}.png"
    tex_path.parent.mkdir(parents=True, exist_ok=True)
    img = paint_soulite_block()
    img.save(tex_path)
    art_guard.record(tex_path)
    print("Painted", tex_path.relative_to(ROOT))

    # Blockstate, block model, item model, item definition
    wj(A / f"blockstates/{name}.json", {"variants": {"": {"model": f"pysift:block/{name}/{name}"}}})
    wj(A / f"models/block/{name}/{name}.json", {
        "parent": "minecraft:block/cube_all",
        "textures": {"all": f"pysift:block/{name}/{name}"},
    })
    wj(A / f"models/item/{name}.json", {"parent": f"pysift:block/{name}/{name}"})
    wj(A / f"items/{name}.json", {"model": {"type": "minecraft:model", "model": f"pysift:item/{name}"}})

    # MC 26.3 loot table
    loot = {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "condition": {"type": "minecraft:survives_explosion"},
            "entries": [{"type": "minecraft:item", "name": f"pysift:{name}"}],
        }],
        "random_sequence": f"pysift:blocks/{name}",
    }
    for folder in ("loot_table", "loot_tables"):
        wj(D / f"pysift/{folder}/blocks/{name}.json", loot)

    # Recipes: 9 soulite_ingot <-> 1 soulite_block
    wj(D / f"pysift/recipe/{name}.json", {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["###", "###", "###"],
        "key": {"#": "pysift:soulite_ingot"},
        "result": {"id": f"pysift:{name}", "count": 1},
    })
    wj(D / f"pysift/recipe/soulite_ingot_from_{name}.json", {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "ingredients": [f"pysift:{name}"],
        "result": {"id": "pysift:soulite_ingot", "count": 9},
    })

    # Tags (mineable + diamond tool + beacon base blocks + beacon payment items)
    add_tag("minecraft/tags/block/mineable/pickaxe.json", [f"pysift:{name}"])
    add_tag("minecraft/tags/block/needs_diamond_tool.json", [f"pysift:{name}"])
    add_tag("minecraft/tags/block/blocks_motion_no_leaves.json", [f"pysift:{name}"])
    add_tag("minecraft/tags/block/beacon_base_blocks.json", [
        "pysift:siftite_block",
        "pysift:patina_block",
        "pysift:soulite_block",
        "pysift:soul_crystal_block",
    ])
    add_tag("minecraft/tags/item/beacon_payment_items.json", [
        "pysift:siftite_ingot",
        "pysift:patina_ingot",
        "pysift:soulite_ingot",
        "pysift:aurum_ingot",
        "pysift:charoite",
    ])

    # Lang (en_us & zh_tw)
    for lang, label in (("en_us", "Block of Soulite"), ("zh_tw", "靈髓塊")):
        lp = A / f"lang/{lang}.json"
        data = json.loads(lp.read_text(encoding="utf-8-sig"))
        data[f"block.pysift.{name}"] = label
        data[f"item.pysift.{name}"] = label
        wj(lp, dict(sorted(data.items())))
    print("Generated soulite_block resources and updated Beacon tags!")


if __name__ == "__main__":
    main()
