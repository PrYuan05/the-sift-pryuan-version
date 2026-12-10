"""Generate every resource of VariedDarkSlateFamily.java directly from MC 26.3 vanilla JARs:
  - polished_varied_dark_slate (+ slab/stairs/wall)
  - varied_dark_slate_tiles (+ slab/stairs/wall)
  - cracked_varied_dark_slate_bricks (+ slab/stairs/wall)
  - cracked_varied_dark_slate_tiles (+ slab/stairs/wall)
  - smooth_varied_dark_slate (+ slab/stairs/wall)
Usage: python -I tools/worldgen/build_varied_dark_slate_family.py .
"""
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

P = Path(sys.argv[1]).resolve()
RES = P / "src/main/resources"
A, D = RES / "assets/pysift", RES / "data"
CACHE = P / ".gradle/loom-cache/minecraftMaven/net/minecraft"
CLIENT = zipfile.ZipFile(next(CACHE.glob("minecraft-clientOnly-*/26.3/minecraft-clientOnly-*-26.3.jar")))
COMMON = zipfile.ZipFile(next(CACHE.glob("minecraft-common-*/26.3/minecraft-common-*-26.3.jar")))

BASE_ID = "varied_dark_slate"
PARTS = [
    "polished_deepslate", "polished_deepslate_slab", "polished_deepslate_stairs", "polished_deepslate_wall",
    "cracked_deepslate_bricks", "smooth_stone", "smooth_stone_slab",
]
FULL = ["polished_deepslate", "cracked_deepslate_bricks", "smooth_stone"]
INGREDIENTS = {
    "minecraft:cobbled_deepslate": f"pysift:{BASE_ID}",
    "minecraft:stone": f"pysift:{BASE_ID}",
    "minecraft:deepslate_bricks": f"pysift:{BASE_ID}_bricks",
}
NAMES = {
    "polished_varied_dark_slate":            ("Polished Varied Dark Slate",            "磨製雜色深色板岩"),
    "polished_varied_dark_slate_slab":       ("Polished Varied Dark Slate Slab",       "磨製雜色深色板岩半磚"),
    "polished_varied_dark_slate_stairs":     ("Polished Varied Dark Slate Stairs",     "磨製雜色深色板岩階梯"),
    "polished_varied_dark_slate_wall":       ("Polished Varied Dark Slate Wall",       "磨製雜色深色板岩牆"),
    "cracked_varied_dark_slate_bricks":      ("Cracked Varied Dark Slate Bricks",      "裂紋雜色深色板岩磚"),
    "cracked_varied_dark_slate_brick_slab":  ("Cracked Varied Dark Slate Brick Slab",  "裂紋雜色深色板岩磚半磚"),
    "cracked_varied_dark_slate_brick_stairs":("Cracked Varied Dark Slate Brick Stairs","裂紋雜色深色板岩磚階梯"),
    "cracked_varied_dark_slate_brick_wall":  ("Cracked Varied Dark Slate Brick Wall",  "裂紋雜色深色板岩磚牆"),
    "smooth_varied_dark_slate":              ("Smooth Varied Dark Slate",              "平滑雜色深色板岩"),
    "smooth_varied_dark_slate_slab":         ("Smooth Varied Dark Slate Slab",         "平滑雜色深色板岩半磚"),
    "smooth_varied_dark_slate_stairs":       ("Smooth Varied Dark Slate Stairs",       "平滑雜色深色板岩階梯"),
    "smooth_varied_dark_slate_wall":         ("Smooth Varied Dark Slate Wall",         "平滑雜色深色板岩牆"),
}
DERIVE = {
    "cracked_varied_dark_slate_bricks": ("cracked_varied_dark_slate_brick", "cracked_varied_dark_slate_bricks", ("slab", "stairs", "wall")),
    "smooth_varied_dark_slate":         ("smooth_varied_dark_slate",        "smooth_varied_dark_slate",         ("stairs", "wall")),
}
TEMPLATE = "polished_deepslate"


def lj(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def wj(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jar_json(jar, name):
    return json.loads(jar.read(name))


def rename(name: str) -> str:
    out, toks = [], name.split("_")
    for i, t in enumerate(toks):
        if t == "cobbled" and i + 1 < len(toks) and toks[i + 1] == "deepslate":
            continue
        out += ["varied", "dark", "slate"] if t in ("deepslate", "stone") else [t]
    return "_".join(out)


IDS = {f"minecraft:{p}": f"pysift:{rename(p)}" for p in PARTS} | INGREDIENTS
textures, models = {}, {}


def is_ours(ref: str) -> bool:
    name = ref.split(":", 1)[-1].split("/")[-1]
    return any(k in name for k in ("deepslate", "smooth_stone")) and "cobbled" not in name


def texture_ref(ref: str) -> str:
    if not ref.startswith("minecraft:block/") or not is_ours(ref):
        return ref
    ours = f"pysift:block/{BASE_ID}/{rename(ref.split('/', 1)[1])}"
    textures[ours] = ref
    return ours


def model_ref(ref: str) -> str:
    if not ref.startswith("minecraft:block/") or not is_ours(ref):
        return ref
    ours = "pysift:block/" + rename(ref.split("/", 1)[1])
    models[ours] = ref
    return ours


def rewrite(obj, key=None):
    if isinstance(obj, dict):
        if key == "textures":
            return {k: texture_ref(v) if isinstance(v, str) and not v.startswith("#") else v for k, v in obj.items()}
        return {k: rewrite(v, k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [rewrite(v, key) for v in obj]
    if isinstance(obj, str):
        if key in ("model", "parent", "base"):
            return model_ref(obj)
        if obj in IDS:
            return IDS[obj]
        if obj.startswith("minecraft:blocks/") and obj.split("/", 1)[1] in PARTS:
            return f"pysift:blocks/{rename(obj.split('/', 1)[1])}"
    return obj


def derive():
    made = []
    for base, (prefix, tex, forms) in DERIVE.items():
        def sub(obj, key=None):
            if isinstance(obj, dict):
                return {k: sub(v, k) for k, v in obj.items()}
            if isinstance(obj, list):
                return [sub(v, key) for v in obj]
            if isinstance(obj, str):
                if obj == f"minecraft:block/{TEMPLATE}" and key not in ("model", "parent"):
                    return f"pysift:block/{BASE_ID}/{tex}"
                if obj == f"minecraft:block/{TEMPLATE}":
                    return f"pysift:block/{base}"
                for f in ("slab", "stairs", "wall"):
                    if obj.startswith(f"minecraft:block/{TEMPLATE}_{f}"):
                        return f"pysift:block/{prefix}_{f}" + obj[len(f"minecraft:block/{TEMPLATE}_{f}"):]
                    if obj == f"minecraft:{TEMPLATE}_{f}":
                        return f"pysift:{prefix}_{f}"
                    if obj == f"minecraft:blocks/{TEMPLATE}_{f}":
                        return f"pysift:blocks/{prefix}_{f}"
                if obj == f"minecraft:{TEMPLATE}":
                    return f"pysift:{base}"
            return obj

        for f in forms:
            part, ours = f"{TEMPLATE}_{f}", f"{prefix}_{f}"
            made.append(ours)
            for kind in ("blockstates", "items"):
                wj(A / f"{kind}/{ours}.json", sub(jar_json(CLIENT, f"assets/minecraft/{kind}/{part}.json")))
            for n in CLIENT.namelist():
                m = re.fullmatch(rf"assets/minecraft/models/block/({part}[a-z_]*)\.json", n)
                if m:
                    wj(A / f"models/block/{prefix}_{f}{m[1][len(part):]}.json", sub(jar_json(CLIENT, n)))
            for n in (f"{part}", f"{part}_from_{TEMPLATE}_stonecutting"):
                wj(D / ("pysift/recipe/" + ours + ("" if n == part else f"_from_{base}_stonecutting") + ".json"),
                   sub(jar_json(COMMON, f"data/minecraft/recipe/{n}.json")))
            table = sub(jar_json(COMMON, f"data/minecraft/loot_table/blocks/{part}.json"))
            for d in ("loot_table", "loot_tables"):
                wj(D / f"pysift/{d}/blocks/{ours}.json", table)
            for n in COMMON.namelist():
                if n.startswith("data/minecraft/tags/") and n.endswith(".json") and "/worldgen/" not in n \
                        and f"minecraft:{part}" in jar_json(COMMON, n)["values"]:
                    path = D / "minecraft/tags" / n[len("data/minecraft/tags/"):]
                    data = lj(path) if path.exists() else {"replace": False, "values": []}
                    if f"pysift:{ours}" not in data["values"]:
                        data["values"].append(f"pysift:{ours}")
                    wj(path, data)
    return made


def cleanup_removed_tiles():
    """Remove any leftover varied_dark_slate_tile* files, tag entries, and lang keys."""
    import shutil
    for root in (A, D):
        for p in sorted(root.rglob("*varied_dark_slate_tile*"), reverse=True):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.is_file():
                p.unlink(missing_ok=True)
    for tag_file in (D / "minecraft/tags").rglob("*.json"):
        data = lj(tag_file)
        vals = data.get("values")
        if isinstance(vals, list):
            new_vals = [v for v in vals if not (isinstance(v, str) and "varied_dark_slate_tile" in v)]
            if len(new_vals) != len(vals):
                data["values"] = new_vals
                wj(tag_file, data)
    for code in ("en_us", "zh_tw"):
        lp = A / f"lang/{code}.json"
        lang = lj(lp)
        cleaned = {k: v for k, v in lang.items() if "varied_dark_slate_tile" not in k}
        if len(cleaned) != len(lang):
            wj(lp, cleaned)


def main():
    cleanup_removed_tiles()
    for name in PARTS:
        for kind in ("blockstates", "items"):
            wj(A / f"{kind}/{rename(name)}.json", rewrite(jar_json(CLIENT, f"assets/minecraft/{kind}/{name}.json")))
    done = set()
    while set(models) - done:
        for ours in sorted(set(models) - done):
            done.add(ours)
            path = models[ours].split(":", 1)[1]
            wj(A / f"models/{ours.split(':', 1)[1]}.json", rewrite(jar_json(CLIENT, f"assets/minecraft/models/{path}.json")))
    missing = [t for t in textures if not (A / "textures" / (t.split(":", 1)[1] + ".png")).exists()]
    recipes = 0
    for n in COMMON.namelist():
        m = re.fullmatch(r"data/minecraft/recipe/([a-z_]+)\.json", n)
        if not m:
            continue
        recipe = jar_json(COMMON, n)
        result = recipe.get("result", {})
        if (result.get("id") if isinstance(result, dict) else result) not in {f"minecraft:{p}" for p in PARTS}:
            continue
        out = rewrite(recipe)
        if re.search(r'"minecraft:[a-z_]*(deepslate|smooth_stone)', json.dumps(out)):
            continue
        wj(D / f"pysift/recipe/{rename(m[1])}.json", out)
        recipes += 1
    for name in PARTS:
        table = rewrite(jar_json(COMMON, f"data/minecraft/loot_table/blocks/{name}.json"))
        for d in ("loot_table", "loot_tables"):
            wj(D / f"pysift/{d}/blocks/{rename(name)}.json", table)
    tags = 0
    for n in COMMON.namelist():
        if not (n.startswith("data/minecraft/tags/") and n.endswith(".json")) or "/worldgen/" in n:
            continue
        add = [IDS[v] for v in jar_json(COMMON, n)["values"]
               if isinstance(v, str) and v in IDS and v.split(":", 1)[1] in PARTS]
        if not add:
            continue
        path = D / "minecraft/tags" / n[len("data/minecraft/tags/"):]
        data = lj(path) if path.exists() else {"replace": False, "values": []}
        data["values"] += [v for v in add if v not in data["values"]]
        wj(path, data)
        tags += 1
    motion = D / "minecraft/tags/block/blocks_motion_no_leaves.json"
    data = lj(motion)
    data["values"] += [f"pysift:{rename(p)}" for p in FULL if f"pysift:{rename(p)}" not in data["values"]]
    wj(motion, data)
    derived = derive()
    for code in ("en_us", "zh_tw"):
        lang = lj(A / f"lang/{code}.json")
        for bid, (en, zh) in NAMES.items():
            lang[f"block.pysift.{bid}"] = en if code == "en_us" else zh
            lang[f"item.pysift.{bid}"] = lang[f"block.pysift.{bid}"]
        wj(A / f"lang/{code}.json", lang)
    subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "texture_pipeline/group_models.py"), str(P)], check=True)
    print(f"VARIED DARK SLATE FAMILY BUILT: {len(PARTS)}+{len(derived)} blocks, {len(models)} models, {recipes} recipes, {tags} tags!")
    if missing:
        print("MISSING textures:", missing)


if __name__ == "__main__":
    main()
