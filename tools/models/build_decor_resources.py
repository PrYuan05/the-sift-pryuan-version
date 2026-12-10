"""Generate blockstates, MC 26.3 items/*.json (with constant ARGB tints for 9 Sift lanterns),
loot tables, crafting recipes, mineable tags, and en_us / zh_tw translations for SiftDecorBlocks.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "src/main/resources/assets/pysift"
D = ROOT / "src/main/resources/data"

SIFT_COLOURS = {
    "teal":      (0x2EB8A6, "Teal",         "青碧"),
    "mint":      (0x8FE3C0, "Mint",         "薄荷"),
    "coral":     (0xF08A6C, "Coral",        "珊瑚"),
    "amber":     (0xE8A33A, "Amber",        "琥珀"),
    "lavender":  (0xB39DDB, "Lavender",     "薰衣草"),
    "rose":      (0xD9536E, "Crimson Rose", "赤紅玫瑰"),
    "soul_blue": (0x8EC5F0, "Soul Blue",    "靈魂藍"),
    "void":      (0x3A2E48, "Void",         "虛黑"),
    "dusk_gold": (0xF2CF6B, "Dusk Gold",    "暮光金"),
}

VANILLA_COLOURS = {
    "white":      (0xF9FFFE, "White",      "白"),
    "orange":     (0xF9801D, "Orange",     "橘"),
    "magenta":    (0xC74EBD, "Magenta",    "洋紅"),
    "light_blue": (0x3AB3DA, "Light Blue", "淺藍"),
    "yellow":     (0xFED83D, "Yellow",     "黃"),
    "lime":       (0x80C71F, "Lime",       "淺綠"),
    "pink":       (0xF38BAA, "Pink",       "粉紅"),
    "gray":       (0x474F52, "Gray",       "灰"),
    "light_gray": (0x9D9D97, "Light Gray", "淺灰"),
    "cyan":       (0x169C9C, "Cyan",       "青"),
    "purple":     (0x8932B8, "Purple",     "紫"),
    "blue":       (0x3C44AA, "Blue",       "藍"),
    "brown":      (0x835432, "Brown",      "棕"),
    "green":      (0x5E7C16, "Green",      "綠"),
    "red":        (0xB02E26, "Red",        "紅"),
    "black":      (0x1D1D21, "Black",      "黑"),
}


def argb(rgb: int) -> int:
    v = 0xFF000000 | rgb
    return v - (1 << 32)


def wj(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def simple_drop(block_id: str):
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "condition": {"type": "minecraft:survives_explosion"},
                "entries": [{"type": "minecraft:item", "name": f"pysift:{block_id}"}],
                "rolls": 1,
            }
        ],
        "random_sequence": f"pysift:blocks/{block_id}",
    }


def write_loot(block_id: str):
    lt = simple_drop(block_id)
    for folder in ("loot_table", "loot_tables"):
        wj(D / f"pysift/{folder}/blocks/{block_id}.json", lt)


def main():
    # ------------------------------------------------------------------ 1. Soul Wind Chime
    wj(A / "blockstates/soul_wind_chime.json", {
        "variants": {"": {"model": "pysift:block/decor/soul_wind_chime"}}
    })
    wj(A / "models/item/soul_wind_chime.json", {
        "parent": "minecraft:item/generated",
        "textures": {"layer0": "pysift:item/soul_wind_chime"},
    })
    wj(A / "items/soul_wind_chime.json", {
        "model": {"type": "minecraft:model", "model": "pysift:item/soul_wind_chime"}
    })
    write_loot("soul_wind_chime")
    wj(D / "pysift/recipe/soul_wind_chime.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": [" S ", "ICI", " A "],
        "key": {
            "S": "pysift:siftite_ingot",
            "I": "minecraft:iron_nugget",
            "C": "pysift:soul_crystal_block",
            "A": "minecraft:amethyst_shard",
        },
        "result": {"id": "pysift:soul_wind_chime", "count": 1},
    })

    # ------------------------------------------------------------------ 2. Echo Brazier
    wj(A / "blockstates/echo_brazier.json", {
        "variants": {
            "lit=true":  {"model": "pysift:block/decor/echo_brazier"},
            "lit=false": {"model": "pysift:block/decor/echo_brazier_unlit"},
        }
    })
    wj(A / "items/echo_brazier.json", {
        "model": {"type": "minecraft:model", "model": "pysift:block/decor/echo_brazier"}
    })
    write_loot("echo_brazier")
    wj(D / "pysift/recipe/echo_brazier.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["DLD", "DCD", " S "],
        "key": {
            "D": "minecraft:deepslate_bricks",
            "L": "minecraft:soul_torch",
            "C": "pysift:soul_crystal_block",
            "S": "pysift:siftite_ingot",
        },
        "result": {"id": "pysift:echo_brazier", "count": 1},
    })

    # ------------------------------------------------------------------ 3. Blub Jelly Lamp
    wj(A / "blockstates/blub_jelly_lamp.json", {
        "variants": {
            "facing=north": {"model": "pysift:block/decor/blub_jelly_lamp"},
            "facing=east":  {"model": "pysift:block/decor/blub_jelly_lamp", "y": 90},
            "facing=south": {"model": "pysift:block/decor/blub_jelly_lamp", "y": 180},
            "facing=west":  {"model": "pysift:block/decor/blub_jelly_lamp", "y": 270},
        }
    })
    wj(A / "items/blub_jelly_lamp.json", {
        "model": {"type": "minecraft:model", "model": "pysift:block/decor/blub_jelly_lamp"}
    })
    write_loot("blub_jelly_lamp")
    wj(D / "pysift/recipe/blub_jelly_lamp.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": [" B ", "BSB", " G "],
        "key": {
            "B": "pysift:soul_berries",
            "S": "minecraft:slime_ball",
            "G": "minecraft:glowstone_dust",
        },
        "result": {"id": "pysift:blub_jelly_lamp", "count": 1},
    })

    # ------------------------------------------------------------------ 4. 9 Sift Paper Lanterns
    pickaxe_blocks = ["pysift:soul_wind_chime", "pysift:echo_brazier"]
    en_add = {
        "block.pysift.soul_wind_chime": "Soul Wind Chime",
        "item.pysift.soul_wind_chime":  "Soul Wind Chime",
        "block.pysift.echo_brazier":    "Echo Brazier",
        "item.pysift.echo_brazier":     "Echo Brazier",
        "block.pysift.blub_jelly_lamp": "Blub Jelly Lamp",
        "item.pysift.blub_jelly_lamp":  "Blub Jelly Lamp",
    }
    zh_add = {
        "block.pysift.soul_wind_chime": "靈魂風鈴",
        "item.pysift.soul_wind_chime":  "靈魂風鈴",
        "block.pysift.echo_brazier":    "迴音火盆",
        "item.pysift.echo_brazier":     "迴音火盆",
        "block.pysift.blub_jelly_lamp": "布魯布果凍燈",
        "item.pysift.blub_jelly_lamp":  "布魯布果凍燈",
    }

    all_lanterns = [
        (cid, rgb, en, zh, f"pysift:{cid}_dye") for cid, (rgb, en, zh) in SIFT_COLOURS.items()
    ] + [
        (cid, rgb, en, zh, f"minecraft:{cid}_dye") for cid, (rgb, en, zh) in VANILLA_COLOURS.items()
    ]

    for cid, rgb, en, zh, dye_id in all_lanterns:
        bid = f"{cid}_sift_lantern"
        pickaxe_blocks.append(f"pysift:{bid}")
        wj(A / f"blockstates/{bid}.json", {
            "variants": {
                "hanging=false": {"model": "pysift:block/decor/sift_lantern"},
                "hanging=true":  {"model": "pysift:block/decor/sift_lantern_hanging"},
            }
        })
        wj(A / f"items/{bid}.json", {
            "model": {
                "type": "minecraft:model",
                "model": "pysift:block/decor/sift_lantern",
                "tints": [{"type": "minecraft:constant", "value": argb(rgb)}],
            }
        })
        write_loot(bid)
        wj(D / f"pysift/recipe/{bid}.json", {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "group": "sift_lantern",
            "pattern": [" P ", "PTP", " D "],
            "key": {
                "P": "minecraft:paper",
                "T": "minecraft:torch",
                "D": dye_id,
            },
            "result": {"id": f"pysift:{bid}", "count": 1},
        })
        en_add[f"block.pysift.{bid}"] = f"{en} Sift Paper Lantern"
        en_add[f"item.pysift.{bid}"]  = f"{en} Sift Paper Lantern"
        zh_add[f"block.pysift.{bid}"] = f"{zh}色隙浮紙燈籠"
        zh_add[f"item.pysift.{bid}"]  = f"{zh}色隙浮紙燈籠"

    # Update mineable/pickaxe tag cleanly
    pickaxe_tag = D / "minecraft/tags/block/mineable/pickaxe.json"
    if pickaxe_tag.exists():
        tdoc = json.loads(pickaxe_tag.read_text(encoding="utf-8"))
        vals = tdoc.setdefault("values", [])
        for b in pickaxe_blocks:
            if b not in vals:
                vals.append(b)
        wj(pickaxe_tag, tdoc)

    # Merge translations cleanly
    for fname, additions in (("en_us.json", en_add), ("zh_tw.json", zh_add)):
        lp = A / "lang" / fname
        doc = json.loads(lp.read_text(encoding="utf-8"))
        doc.update(additions)
        wj(lp, doc)

    print(f"Generated resources for {3 + len(all_lanterns)} decorative blocks (25-color lanterns!) + recipes + tags + lang!")


if __name__ == "__main__":
    main()
