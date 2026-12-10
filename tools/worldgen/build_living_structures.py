"""Build 3 editable small narrative structures for The Sift (v0.2.0 Living Sift):
1. blub_hot_spring  (噗魯怪靈液溫泉池) — Spirit Liquid hot spring deck with Blub Jelly Lamps, Teal/Mint Sift Lanterns & wild Blub spawns
2. singer_pavilion  (古老歌者涼亭)     — 4-pillar Soul Willow & stone pavilion with Soul Wind Chime, lit Echo Braziers & Lavender/Soul-Blue Lanterns
3. lootkin_burrow   (藏寶小鬼秘密樹洞) — Cozy amber-sandstone treasure den with Dusk-Gold/Coral Lanterns, Blub Jelly Lamp & treasure chest

All 3 templates are written as standard MC 26.3 (DataVersion 5023) gzipped .nbt files,
registered in data/pysift/structure_showcase/landmarks.json so the user can run
`/pysift_showcase` in-game to edit & re-save them anytime (and respects edited_structures.json!).
"""
import gzip
import io
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "src/main/resources/assets/pysift"
D = ROOT / "src/main/resources/data/pysift"
EDITED_FILE = ROOT / "tools/worldgen/art/edited_structures.json"
EDITED = set(json.loads(EDITED_FILE.read_text(encoding="utf-8"))) if EDITED_FILE.exists() else set()
DATA_VERSION = 5023


# ------------------------------------------------------------------ NBT writer (MC 26.3 format)
def _s(text: str) -> bytes:
    b = text.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _payload(tag: int, value):
    if tag == 3:
        return struct.pack(">i", value)
    if tag == 8:
        return _s(value)
    if tag == 10:
        out = b""
        for k, (t, v) in value.items():
            out += bytes([t]) + _s(k) + _payload(t, v)
        return out + b"\x00"
    if tag == 9:
        elem_tag, items = value
        return bytes([elem_tag]) + struct.pack(">i", len(items)) + b"".join(_payload(elem_tag, i) for i in items)
    raise ValueError(tag)


def nbt_file(root) -> bytes:
    raw = b"\x0a" + _s("") + _payload(10, root)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        gz.write(raw)
    return buf.getvalue()


def compound(d: dict):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out[k] = (10, compound(v))
        elif isinstance(v, int):
            out[k] = (3, v)
        else:
            out[k] = (8, str(v))
    return out


def wj(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Template:
    def __init__(self, w: int, h: int, d: int):
        self.size = (w, h, d)
        self.blocks = {}

    def set(self, x: int, y: int, z: int, name: str, nbt=None, **props):
        if 0 <= x < self.size[0] and 0 <= y < self.size[1] and 0 <= z < self.size[2]:
            if not name.startswith("minecraft:"):
                name = "pysift:" + name
            assert name.startswith("minecraft:") or (A / "blockstates" / f"{name.split(':')[1]}.json").exists(), f"Missing blockstate: {name}"
            self.blocks[(x, y, z)] = (name, {k: str(v).lower() for k, v in props.items()}, nbt)

    def fill(self, x0, y0, z0, x1, y1, z1, name, **props):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.set(x, y, z, name, **props)

    def chest(self, x: int, y: int, z: int, loot: str, facing="south"):
        self.set(x, y, z, "minecraft:chest", {"id": "minecraft:chest", "LootTable": f"pysift:chests/{loot}"}, facing=facing)

    def to_nbt(self) -> bytes:
        palette, index = [], {}
        blocks = []
        for (x, y, z), (name, props, nbt) in sorted(self.blocks.items()):
            key = (name, tuple(sorted(props.items())))
            if key not in index:
                index[key] = len(palette)
                entry = {"id": (8, name)}
                if props:
                    entry["properties"] = (10, {k: (8, v) for k, v in props.items()})
                palette.append(entry)
            b = {"pos": (9, (3, [x, y, z])), "state": (3, index[key])}
            if nbt:
                b["nbt"] = (10, compound(nbt))
            blocks.append(b)
        return nbt_file({
            "DataVersion": (3, DATA_VERSION),
            "size": (9, (3, list(self.size))),
            "palette": (9, (10, palette)),
            "blocks": (9, (10, blocks)),
            "entities": (9, (10, [])),
        })


# ==============================================================================
# 1. blub_hot_spring (11 x 7 x 11) — 噗魯怪靈液溫泉池
# ==============================================================================
def build_blub_hot_spring() -> Template:
    t = Template(11, 7, 11)
    # Stone basin foundation (y=0) & rim deck (y=1)
    t.fill(1, 0, 1, 9, 0, 9, "minecraft:deepslate_bricks")
    t.fill(1, 1, 1, 9, 1, 9, "minecraft:polished_deepslate")
    # Clear interior air above basin
    t.fill(1, 2, 1, 9, 6, 9, "minecraft:air")
    # Glowing Spirit Liquid hot spring pool in center (x=3..7, z=3..7, y=1)
    t.fill(3, 1, 3, 7, 1, 7, "spirit_liquid", level="0")
    t.fill(3, 0, 3, 7, 0, 7, "minecraft:deepslate_tiles")
    # Rounded organic corners on deck
    for cx, cz in ((1, 1), (9, 1), (1, 9), (9, 9)):
        t.set(cx, 1, cz, "minecraft:deepslate_brick_slab", type="bottom")
    # Stepping stones on north & south entry
    for x in (4, 5, 6):
        t.set(x, 1, 0, "minecraft:deepslate_brick_slab", type="bottom")
        t.set(x, 1, 10, "minecraft:deepslate_brick_slab", type="bottom")
    # Cozy timber gazebo canopy on back edge (z=8..9)
    for x in (2, 8):
        t.fill(x, 2, 8, x, 4, 8, "soul_willow_fence")
        t.set(x, 5, 8, "soul_willow_planks")
        t.set(x, 4, 7, "teal_sift_lantern", hanging="true")
    t.fill(2, 5, 7, 8, 5, 9, "soul_willow_slab", type="bottom")
    t.set(5, 4, 8, "soul_wind_chime")
    # Blub Jelly Lamps sitting right beside the pool!
    t.set(2, 2, 4, "blub_jelly_lamp", facing="east")
    t.set(8, 2, 6, "blub_jelly_lamp", facing="west")
    t.set(3, 2, 2, "mint_sift_lantern", hanging="false")
    t.set(7, 2, 2, "echo_brazier", lit="true")
    # Reward chest tucked under the awning
    t.chest(5, 2, 8, "blub_hot_spring", facing="north")
    return t


# ==============================================================================
# 2. singer_pavilion (9 x 9 x 9) — 古老歌者涼亭
# ==============================================================================
def build_singer_pavilion() -> Template:
    t = Template(9, 9, 9)
    # Tiered stone dais (y=0..1)
    t.fill(0, 0, 0, 8, 0, 8, "minecraft:deepslate_bricks")
    t.fill(1, 1, 1, 7, 1, 7, "minecraft:polished_deepslate")
    t.fill(1, 2, 1, 7, 7, 7, "minecraft:air")
    # 4 grand stairs leading up on all 4 cardinal sides
    for i in (3, 4, 5):
        t.set(i, 1, 0, "minecraft:deepslate_brick_stairs", facing="south", half="bottom")
        t.set(i, 1, 8, "minecraft:deepslate_brick_stairs", facing="north", half="bottom")
        t.set(0, 1, i, "minecraft:deepslate_brick_stairs", facing="east", half="bottom")
        t.set(8, 1, i, "minecraft:deepslate_brick_stairs", facing="west", half="bottom")
    # 4 corner columns (Soul Willow logs + stone capitals)
    for cx, cz in ((1, 1), (7, 1), (1, 7), (7, 7)):
        t.set(cx, 2, cz, "minecraft:chiseled_deepslate")
        t.fill(cx, 3, cz, cx, 5, cz, "soul_willow_log", axis="y")
        t.set(cx, 6, cz, "soul_willow_planks")
    # Roof eaves & stepped pagoda roof (y=6..8)
    t.fill(1, 6, 1, 7, 6, 7, "soul_willow_slab", type="top")
    t.fill(2, 6, 2, 6, 6, 6, "minecraft:air")
    t.fill(2, 7, 2, 6, 7, 6, "soul_willow_planks")
    t.fill(3, 7, 3, 5, 7, 5, "soul_willow_slab", type="top")
    t.fill(3, 8, 3, 5, 8, 5, "soul_willow_slab", type="bottom")
    t.set(4, 8, 4, "soul_crystal_block")
    # Centerpiece: hanging Soul Wind Chime right from ridge + note block altar + chest
    t.set(4, 6, 4, "soul_wind_chime")
    t.set(4, 2, 4, "minecraft:note_block")
    t.chest(4, 2, 6, "singer_pavilion", facing="north")
    # Flanking Echo Braziers & hanging Lavender / Soul-Blue Sift Paper Lanterns!
    t.set(2, 2, 2, "echo_brazier", lit="true")
    t.set(6, 2, 2, "echo_brazier", lit="true")
    t.set(2, 5, 2, "lavender_sift_lantern", hanging="true")
    t.set(6, 5, 2, "soul_blue_sift_lantern", hanging="true")
    t.set(2, 5, 6, "soul_blue_sift_lantern", hanging="true")
    t.set(6, 5, 6, "lavender_sift_lantern", hanging="true")
    return t


# ==============================================================================
# 3. lootkin_burrow (9 x 7 x 9) — 藏寶小鬼秘密樹洞
# ==============================================================================
def build_lootkin_burrow() -> Template:
    t = Template(9, 7, 9)
    # Sandstone base floor
    t.fill(0, 0, 0, 8, 0, 8, "amber_sandstone")
    t.fill(1, 1, 1, 7, 1, 7, "cut_amber_sandstone")
    # Hollow vaulted burrow dome (y=2..5)
    t.fill(1, 2, 1, 7, 4, 7, "amber_sandstone")
    t.fill(2, 2, 2, 6, 4, 6, "minecraft:air")
    t.fill(2, 5, 2, 6, 5, 6, "smooth_amber_sandstone")
    t.fill(3, 6, 3, 5, 6, 5, "amber_sandstone_slab", type="bottom")
    # Cozy arched front entrance on south side (z=7..8, x=3..5)
    t.fill(3, 2, 7, 5, 3, 8, "minecraft:air")
    t.set(3, 4, 7, "amber_sandstone_stairs", facing="east", half="top")
    t.set(5, 4, 7, "amber_sandstone_stairs", facing="west", half="top")
    t.set(4, 4, 7, "chiseled_amber_sandstone")
    # Decorative gold/amethyst treasure accents & decorated pots inside!
    t.set(2, 2, 2, "minecraft:amethyst_block")
    t.set(6, 2, 2, "minecraft:raw_gold_block")
    t.set(2, 2, 5, "minecraft:decorated_pot")
    t.set(6, 2, 5, "minecraft:decorated_pot")
    # Cute Blub Jelly Lamp + Dusk Gold & Coral Sift Lanterns!
    t.set(2, 3, 2, "blub_jelly_lamp", facing="south")
    t.set(4, 4, 4, "dusk_gold_sift_lantern", hanging="true")
    t.set(2, 2, 8, "coral_sift_lantern", hanging="false")
    t.set(6, 2, 8, "coral_sift_lantern", hanging="false")
    # Treasure chest tucked at the back of the burrow
    t.chest(4, 2, 2, "lootkin_burrow", facing="south")
    return t


# ==============================================================================
# LOOT TABLES + WORLDGEN JSONS + SHOWCASE REGISTRATION
# ==============================================================================
def make_chest_loot(name: str, entries):
    return {
        "type": "minecraft:chest",
        "random_sequence": f"pysift:chests/{name}",
        "pools": [
            {
                "rolls": {"type": "minecraft:uniform", "min": 3, "max": 6},
                "entries": entries,
            }
        ],
    }


def entry(item: str, weight: int, mn=1, mx=1):
    e = {"type": "minecraft:item", "name": item, "weight": weight}
    if mn != 1 or mx != 1:
        e["modifier"] = [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": mn, "max": mx}}]
    return e


def write_structure_set(name: str, biomes: list[str], salt: int, spacing: int, separation: int, spawn_overrides: dict):
    # 1. Biome tag
    wj(D / f"tags/worldgen/biome/has_structure/{name}.json", {"values": biomes})
    # 2. Template pool
    wj(D / f"worldgen/template_pool/{name}.json", {
        "fallback": "minecraft:empty",
        "elements": [{
            "weight": 1,
            "element": {
                "element_type": "minecraft:single_pool_element",
                "location": f"pysift:{name}",
                "processors": "minecraft:empty",
                "projection": "rigid",
            },
        }],
    })
    # 3. Structure definition
    wj(D / f"worldgen/structure/{name}.json", {
        "type": "minecraft:jigsaw",
        "biomes": f"#pysift:has_structure/{name}",
        "max_distance_from_center": 80,
        "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "size": 1,
        "spawn_overrides": spawn_overrides,
        "start_height": {"absolute": 0},
        "start_pool": f"pysift:{name}",
        "step": "surface_structures",
        "terrain_adaptation": "beard_thin",
        "use_expansion_hack": False,
    })
    # 4. Structure set
    wj(D / f"worldgen/structure_set/{name}.json", {
        "placement": {
            "type": "minecraft:random_spread",
            "salt": salt,
            "separation": separation,
            "spacing": spacing,
        },
        "structures": [{"structure": f"pysift:{name}", "weight": 1}],
    })


def main():
    specs = [
        (
            "blub_hot_spring",
            build_blub_hot_spring,
            ["pysift:willow_grove", "pysift:lullaby_hills"],
            70531201, 22, 8,
            {
                "creature": {
                    "bounding_box": "full",
                    "spawns": [{"type": "pysift:blub", "weight": 10, "count": 3}],
                }
            },
            make_chest_loot("blub_hot_spring", [
                entry("pysift:soul_berries", 10, 2, 6),
                entry("pysift:blub_jelly_lamp", 4, 1, 2),
                entry("pysift:teal_sift_lantern", 5, 1, 2),
                entry("pysift:mint_sift_lantern", 5, 1, 2),
                entry("pysift:spirit_liquid_bucket", 3, 1, 1),
                entry("minecraft:slime_ball", 8, 2, 5),
                entry("pysift:siftite_ingot", 4, 1, 2),
            ]),
        ),
        (
            "singer_pavilion",
            build_singer_pavilion,
            ["pysift:lullaby_hills", "pysift:willow_grove"],
            70531202, 24, 9,
            {},
            make_chest_loot("singer_pavilion", [
                entry("pysift:soul_wind_chime", 5, 1, 2),
                entry("pysift:echo_brazier", 4, 1, 2),
                entry("pysift:lavender_sift_lantern", 5, 1, 2),
                entry("pysift:soul_crystal_block", 4, 1, 2),
                entry("minecraft:amethyst_shard", 9, 2, 6),
                entry("minecraft:echo_shard", 4, 1, 2),
                entry("pysift:singer_pottery_sherd", 3, 1, 1),
                entry("minecraft:music_disc_otherside", 2, 1, 1),
            ]),
        ),
        (
            "lootkin_burrow",
            build_lootkin_burrow,
            ["pysift:amber_dunes", "pysift:crimson_strata_canyon"],
            70531203, 22, 8,
            {
                "creature": {
                    "bounding_box": "full",
                    "spawns": [{"type": "pysift:lootkin", "weight": 8, "count": 2}],
                }
            },
            make_chest_loot("lootkin_burrow", [
                entry("minecraft:gold_ingot", 9, 2, 5),
                entry("minecraft:gold_nugget", 10, 4, 12),
                entry("minecraft:amethyst_shard", 8, 2, 6),
                entry("pysift:charoite", 5, 1, 3),
                entry("pysift:siftite_ingot", 5, 1, 3),
                entry("pysift:dusk_gold_sift_lantern", 5, 1, 2),
                entry("pysift:coral_sift_lantern", 5, 1, 2),
                entry("pysift:blub_jelly_lamp", 3, 1, 1),
            ]),
        ),
    ]

    for name, builder, biomes, salt, spacing, separation, spawns, loot in specs:
        nbt_path = D / f"structure/{name}.nbt"
        if name in EDITED:
            print(f"skipping user-edited structure: {name}.nbt")
        else:
            nbt_path.parent.mkdir(parents=True, exist_ok=True)
            nbt_path.write_bytes(builder().to_nbt())
            print(f"wrote structure: {nbt_path.relative_to(ROOT)}")
        write_structure_set(name, biomes, salt, spacing, separation, spawns)
        for folder in ("loot_table", "loot_tables"):
            wj(D / f"{folder}/chests/{name}.json", loot)

    # Register all 3 in structure_showcase/landmarks.json so `/pysift_showcase` lets the user edit & save them!
    sc_path = D / "structure_showcase/landmarks.json"
    sc = json.loads(sc_path.read_text(encoding="utf-8"))
    tlist = sc.setdefault("templates", [])
    for name, *_ in specs:
        tid = f"pysift:{name}"
        if tid not in tlist:
            tlist.append(tid)
    wj(sc_path, sc)
    print("ALL 3 EDITABLE LIVING SIFT STRUCTURES REGISTERED (INCLUDING /pysift_showcase)!")


if __name__ == "__main__":
    main()
