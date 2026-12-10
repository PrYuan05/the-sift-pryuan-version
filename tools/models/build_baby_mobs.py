"""Build custom Minecraft-style baby models directly from each mob's adult .geo.json.

Preserves 100% of the adult's exact UVs, texture style, climate variants, dyeable fur layers,
and glowmasks, while sculpting authentic modern-Minecraft baby proportions:
- Smaller, rounder chubby bodies & short stubby legs
- Proportionally oversized heads / faces / ears
- Simplified/miniaturized adult-only features (short antennae, tiny loot sack & crest,
  mini baby crystal, no adult mushrooms on Slabber)
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD_DIR = ROOT / "src/main/resources/assets/pysift/geckolib/models/entity"


def scale_cube(cube, anchor, sx, sy, sz, offset=(0.0, 0.0, 0.0)):
    """Scale a Bedrock cube's origin & size around an anchor point (preserves all UVs!)."""
    ox, oy, oz = cube["origin"]
    w, h, d = cube["size"]
    ax, ay, az = anchor
    nx = ax + (ox - ax) * sx + offset[0]
    ny = ay + (oy - ay) * sy + offset[1]
    nz = az + (oz - az) * sz + offset[2]
    cube["origin"] = [round(nx, 3), round(ny, 3), round(nz, 3)]
    cube["size"] = [round(w * sx, 3), round(h * sy, 3), round(d * sz, 3)]
    if "pivot" in cube:
        px, py, pz = cube["pivot"]
        cube["pivot"] = [
            round(ax + (px - ax) * sx + offset[0], 3),
            round(ay + (py - ay) * sy + offset[1], 3),
            round(az + (pz - az) * sz + offset[2], 3),
        ]


def scale_bone(bone, anchor, sx, sy, sz, offset=(0.0, 0.0, 0.0), scale_pivot=True):
    ax, ay, az = anchor
    if scale_pivot and "pivot" in bone:
        px, py, pz = bone["pivot"]
        bone["pivot"] = [
            round(ax + (px - ax) * sx + offset[0], 3),
            round(ay + (py - ay) * sy + offset[1], 3),
            round(az + (pz - az) * sz + offset[2], 3),
        ]
    for c in bone.get("cubes", []):
        scale_cube(c, anchor, sx, sy, sz, offset)


def load_adult(name):
    doc = json.loads((MOD_DIR / f"{name}.geo.json").read_text(encoding="utf-8"))
    return copy.deepcopy(doc)


def save_baby(name, doc):
    g = doc["minecraft:geometry"][0]
    g["description"]["identifier"] = f"geometry.{name}_baby"
    out = MOD_DIR / f"{name}_baby.geo.json"
    out.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    print(f"wrote {out.name}")


def bone_map(doc):
    return {b["name"]: b for b in doc["minecraft:geometry"][0]["bones"]}


# ============================================================================== 1. BABY NUZZLE
def build_nuzzle_baby(variant=""):
    name = f"nuzzle{variant}"
    doc = load_adult(name)
    bm = bone_map(doc)
    # Legs: short stubby paws (0.45x height, 0.62x width, pulled inward to match smaller body)
    for leg in ("front_left_leg", "front_right_leg", "back_left_leg", "back_right_leg"):
        if leg in bm:
            scale_bone(bm[leg], (0, 0, 0), 0.62, 0.45, 0.60)
    # Body: plump compact puffball (0.58x W/H, 0.54x D) lowered to sit right on stubby legs (y=2.2)
    b = bm["body"]
    b["pivot"] = [0, 2.2, 0]
    for c in b.get("cubes", []):
        ox, oy, oz = c["origin"]
        w, h, d = c["size"]
        # Face & eye cubes sit right on the front face (z <= -7.5, thin depth <= 2.5)
        if d <= 2.5 and oz <= -7.5:
            scale_cube(c, (0, 12, -9), 0.76, 0.76, 0.72, offset=(0, -5.0, 4.1))
        else:
            # Main wool body + climate extras (flowers / winter fur)
            scale_cube(c, (0, 4, 0), 0.58, 0.56, 0.54, offset=(0, -1.8, 0))
    # Antennae: adorable short baby sprouts (0.62x W, 0.42x H) perched on baby body top (~y=11.16)
    for ant in ("left_antenna", "right_antenna"):
        if ant in bm:
            scale_bone(bm[ant], (0, 20, -5), 0.62, 0.42, 0.62, offset=(0, -8.84, 2.2))
    save_baby(name, doc)


# ============================================================================== 2. BABY SLABBER
def build_slabber_baby(variant=""):
    name = f"slabber{variant}"
    doc = load_adult(name)
    bm = bone_map(doc)
    # Legs: stubby little pebble legs (0.58x W/D, 0.44x H)
    for leg in ("front_left_leg", "front_right_leg", "back_left_leg", "back_right_leg"):
        if leg in bm:
            scale_bone(bm[leg], (0, 0, 0), 0.56, 0.44, 0.56)
    # Body: compact low baby body (0.54x W, 0.52x H, 0.52x D) resting on y=4.0
    scale_bone(bm["body"], (0, 9, 0), 0.54, 0.52, 0.52, offset=(0, -4.8, 0))
    # Head: OVERSIZED modern-Minecraft baby calf/sniffer head (0.78x!) tucked cute & close!
    scale_bone(bm["head"], (0, 17, -10), 0.78, 0.78, 0.76, offset=(0, -7.8, 3.6))
    # Tongue: cute short blep (0.58x W, 0.44x H) matching baby head front
    if "tongue" in bm:
        scale_bone(bm["tongue"], (0, 13, -14), 0.58, 0.44, 0.75, offset=(0, -6.9, 5.2))
    # Clear adult mushrooms on baby
    if "mushrooms" in bm:
        bm["mushrooms"]["cubes"] = []
    for f in ("flower_1", "flower_2", "flower_3", "flower_4", "flower_5"):
        if f in bm:
            px, py, pz = bm[f]["pivot"]
            bm[f]["pivot"] = [round(px * 0.54, 3), round(4.2 + (py - 9) * 0.52, 3), round(pz * 0.52, 3)]
    save_baby(name, doc)


# ============================================================================== 3. BABY ECHO GOLEM
def build_echo_golem_baby():
    doc = load_adult("echo_golem")
    bm = bone_map(doc)
    # Legs: tiny stubby stone feet (0.58x W/D, 0.55x H)
    for leg in ("right_leg", "left_leg"):
        scale_bone(bm[leg], (0, 0, 0), 0.58, 0.55, 0.58)
    # Body: compact chibi torso (0.54x W/D, 0.50x H) resting on legs (y=1.6)
    scale_bone(bm["body"], (0, 3, 0), 0.54, 0.50, 0.54, offset=(0, -1.4, 0))
    # Head: OVERSIZED chibi golem head (0.74x W/H/D!) right on top of baby body (y=6.6)
    scale_bone(bm["head"], (0, 13, 0), 0.74, 0.74, 0.74, offset=(0, -6.4, 0))
    # Cage & Crystal: cute mini cradle (0.60x) & baby crystal bud (0.48x) perched on baby head (y=14.0)
    scale_bone(bm["cage"], (0, 23, 0), 0.60, 0.52, 0.60, offset=(0, -9.0, 0))
    scale_bone(bm["crystal"], (0, 28, 0), 0.48, 0.48, 0.48, offset=(0, -11.8, 0))
    # Arms & hands: cute stubby chibi arms attached to baby torso sides (x = +-3.8, y = 4.35)
    for arm, hand in (("right_arm", "right_hand"), ("left_arm", "left_hand")):
        scale_bone(bm[arm], (0, 8.5, 0), 0.54, 0.54, 0.54, offset=(0, -4.15, 0))
        scale_bone(bm[hand], (0, 8.5, 0), 0.54, 0.54, 0.54, offset=(0, -4.15, 0))
    save_baby("echo_golem", doc)


# ============================================================================== 4. BABY LOOTKIN
def build_lootkin_baby(variant=""):
    name = f"lootkin{variant}"
    doc = load_adult(name)
    bm = bone_map(doc)
    # 6 Legs: tiny stubby bug-goblin feet (0.62x W/D, 0.48x H)
    for leg in ("left_front_leg", "right_front_leg", "left_middle_leg", "right_middle_leg", "right_back_leg", "left_back_leg"):
        if leg in bm:
            scale_bone(bm[leg], (0, 0, 0), 0.62, 0.48, 0.62)
    # Body (includes face!): kept proportionally LARGER & rounder (0.72x W/H, 0.64x D!)
    scale_bone(bm["body"], (0, 3, -3), 0.72, 0.72, 0.64, offset=(0, -1.2, 1.0))
    # Sack: tiny baby coin pouch (0.48x!) tucked behind baby body
    if "sack" in bm:
        scale_bone(bm["sack"], (0, 5.5, 1), 0.48, 0.48, 0.48, offset=(0, -1.7, -0.4))
    # Crest: cute short baby horn-bud (0.64x W, 0.42x H) perched on baby head top
    if "crest" in bm:
        scale_bone(bm["crest"], (0, 10, -7), 0.64, 0.42, 0.64, offset=(0, -3.16, 2.44))
    save_baby(name, doc)


# ============================================================================== 5. BABY BLUB
def build_blub_baby(variant=""):
    name = f"blub{variant}"
    doc = load_adult(name)
    bm = bone_map(doc)
    # Legs: tiny stubby jelly paws (0.56x W/D, 0.50x H)
    for leg in ("front_left_leg", "front_right_leg", "back_right_leg", "back_left_leg"):
        if leg in bm:
            scale_bone(bm[leg], (0, 0, 0), 0.56, 0.50, 0.56)
    # Body & variant attachments (tail, lantern, fins): plump chibi cube (0.62x W/D, 0.60x H) sitting on y=1.0
    for part in ("body", "tail", "tail_upper", "lantern", "left_fin", "right_fin"):
        if part in bm:
            scale_bone(bm[part], (0, 2, 0), 0.62, 0.60, 0.62, offset=(0, -1.0, 0))
    # Ears: OVERSIZED adorable floppy baby ears (0.80x W/H!) perched on baby body top (y=5.2)
    for ear in ("left_ear", "right_ear"):
        if ear in bm:
            scale_bone(bm[ear], (0, 9, -3.5), 0.78, 0.80, 0.78, offset=(0, -3.8, 1.3))
    save_baby(name, doc)


if __name__ == "__main__":
    for v in ("", "_tropical", "_cold"):
        build_nuzzle_baby(v)
        build_slabber_baby(v)
        build_lootkin_baby(v)
    build_echo_golem_baby()
    for bv in ("", "_carapace", "_meadows", "_ravines", "_fungal"):
        build_blub_baby(bv)
    print("ALL 15 ADULT-DERIVED BABY MODELS (INCLUDING ALL CLIMATE & BLUB VARIANTS) BUILT!")
