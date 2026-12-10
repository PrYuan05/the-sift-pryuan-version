"""Every resource of a stone's building family (VoidStoneFamily.java / VoidObsidianFamily.java), copied from vanilla and rewritten.
Usage: python -I tools/worldgen/build_void_stone_family.py <project> [--stone void_stone|void_obsidian]

Vanilla deepslate's polished / tiles / cracked forms and vanilla smooth stone, as the chosen stone (void_stone = the basalt
bedrock, default; void_obsidian = the obsidian shell of the soul crystal geodes); the plain stone, bricks and chiseled bricks
already exist (ModBlocks, building sets). A stone without a pillar also gets one, from vanilla quartz_pillar.
  blockstates, block / item models, item definitions  <- minecraft-clientOnly jar
  recipes (crafting, smelting, stonecutting), loot tables, tags  <- minecraft-common jar
Names: "cobbled_deepslate" and "deepslate" become the stone, a whole word "stone" (smooth stone) becomes the stone.
Ingredients: cobbled deepslate / stone -> pysift:<stone>, deepslate bricks -> pysift:<stone>_bricks.
Textures are hand-painted (tools/worldgen/paint_void_stone.py, paint_void_obsidian.py: textures/block/<stone>/<name>.png);
this script only points the models at them. New full blocks also go into #minecraft:blocks_motion_no_leaves (CLAUDE.md).
"""
import json, re, sys, zipfile
from pathlib import Path

P = Path(sys.argv[1]).resolve()
STONE = sys.argv[sys.argv.index("--stone") + 1] if "--stone" in sys.argv else "void_stone"
STONES = {"void_stone": ("Void Stone", "虛黑岩"), "void_obsidian": ("Void Obsidian", "虛空黑曜石")}
EN, ZH = STONES[STONE]
RES = P / "src/main/resources"
A, D = RES / "assets/pysift", RES / "data"


def _jar(kind):
    """The 26.3 jar from this checkout's loom cache, the main checkout's (worktrees have none) or the global one."""
    roots = [P, Path(__import__("subprocess").run(["git", "-C", str(P), "rev-parse", "--git-common-dir"],
                                                    capture_output=True, text=True).stdout.strip()).resolve().parent]
    for root in roots:
        hits = sorted((root / ".gradle/loom-cache/minecraftMaven/net/minecraft").glob(f"minecraft-{kind}-*/26.3/minecraft-{kind}-*-26.3.jar"))
        if hits:
            return zipfile.ZipFile(hits[0])
    return zipfile.ZipFile(Path.home() / f".gradle/caches/fabric-loom/26.3/minecraft-{'client-only' if kind == 'clientOnly' else kind}.jar")


CLIENT, COMMON = _jar("clientOnly"), _jar("common")

PARTS = ["polished_deepslate", "polished_deepslate_slab", "polished_deepslate_stairs", "polished_deepslate_wall",
         "deepslate_tiles", "deepslate_tile_slab", "deepslate_tile_stairs", "deepslate_tile_wall",
         "cracked_deepslate_bricks", "cracked_deepslate_tiles", "smooth_stone", "smooth_stone_slab"]
FULL = ["polished_deepslate", "deepslate_tiles", "cracked_deepslate_bricks", "cracked_deepslate_tiles", "smooth_stone"]
INGREDIENTS = {"minecraft:cobbled_deepslate": f"pysift:{STONE}", "minecraft:stone": f"pysift:{STONE}",
               "minecraft:deepslate_bricks": f"pysift:{STONE}_bricks"}
FORMS = {"": ("", ""), "_slab": (" Slab", "半磚"), "_stairs": (" Stairs", "階梯"), "_wall": (" Wall", "牆")}
NAMES = {}  # our id -> (en, zh)
for f, (fe, fz) in FORMS.items():
    NAMES[f"polished_{STONE}{f}"] = (f"Polished {EN}{fe}", f"磨製{ZH}{fz}")
    NAMES[f"smooth_{STONE}{f}"] = (f"Smooth {EN}{fe}", f"平滑{ZH}{fz}")
    NAMES[f"{STONE}_tile{f or 's'}"] = (f"{EN} Tile{fe or 's'}", f"{ZH}磚瓦{fz}")
    NAMES[f"cracked_{STONE}_tile{f or 's'}"] = (f"Cracked {EN} Tile{fe or 's'}", f"裂紋{ZH}磚瓦{fz}")
    NAMES[f"cracked_{STONE}_brick{f or 's'}"] = (f"Cracked {EN} Brick{fe or 's'}", f"裂紋{ZH}磚{fz}")
# every block gets slab / stairs / wall (user rule); forms vanilla has no template for are made from the
# polished_deepslate ones: base block id -> (prefix of the new ids, texture, forms)
DERIVE = {
    f"cracked_{STONE}_bricks": (f"cracked_{STONE}_brick", f"cracked_{STONE}_bricks", ("slab", "stairs", "wall")),
    f"cracked_{STONE}_tiles": (f"cracked_{STONE}_tile", f"cracked_{STONE}_tiles", ("slab", "stairs", "wall")),
    f"smooth_{STONE}": (f"smooth_{STONE}", f"smooth_{STONE}", ("stairs", "wall")),
}
TEMPLATE = "polished_deepslate"


def lj(p): return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def wj(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def jar_json(jar, name): return json.loads(jar.read(name))


def rename(name):
    out, toks = [], name.split("_")
    for i, t in enumerate(toks):
        if t == "cobbled" and i + 1 < len(toks) and toks[i + 1] == "deepslate":
            continue
        out += STONE.split("_") if t in ("deepslate", "stone") else [t]
    return "_".join(out)


IDS = {f"minecraft:{p}": f"pysift:{rename(p)}" for p in PARTS} | INGREDIENTS
textures, models = {}, {}


def is_ours(ref):
    name = ref.split(":", 1)[-1].split("/")[-1]
    return any(k in name for k in ("deepslate", "smooth_stone")) and "cobbled" not in name


def texture_ref(ref):
    if not ref.startswith("minecraft:block/") or not is_ours(ref):
        return ref
    ours = f"pysift:block/{STONE}/{rename(ref.split('/', 1)[1])}"
    textures[ours] = ref
    return ours


def model_ref(ref):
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
        if obj.startswith("minecraft:blocks/") and obj.split("/", 1)[1] in PARTS:      # loot random_sequence
            return f"pysift:blocks/{rename(obj.split('/', 1)[1])}"
    return obj


def derive():
    """Slab / stairs / wall for the blocks vanilla leaves without them, from the polished_deepslate forms: block ids,
    model names and the texture are swapped; recipes (crafting + stonecutting from the base), loot and tags the same way."""
    made = []
    for base, (prefix, tex, forms) in DERIVE.items():
        def sub(obj, key=None):
            if isinstance(obj, dict):
                return {k: sub(v, k) for k, v in obj.items()}
            if isinstance(obj, list):
                return [sub(v, key) for v in obj]
            if isinstance(obj, str):
                if obj == f"minecraft:block/{TEMPLATE}" and key not in ("model", "parent"):
                    return f"pysift:block/{STONE}/{tex}"                       # the texture
                if obj == f"minecraft:block/{TEMPLATE}":
                    return f"pysift:block/{base}"                                 # double slab -> the full block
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
                if n.startswith("data/minecraft/tags/") and n.endswith(".json") and "/worldgen/" not in n                         and f"minecraft:{part}" in jar_json(COMMON, n)["values"]:
                    path = D / "minecraft/tags" / n[len("data/minecraft/tags/"):]
                    data = lj(path) if path.exists() else {"replace": False, "values": []}
                    if f"pysift:{ours}" not in data["values"]:
                        data["values"].append(f"pysift:{ours}")
                    wj(path, data)
    return made


PILLAR = STONE != "void_stone"          # void_stone's pillar is a ModBlocks block with its own resources


def pillar():
    """<stone>_pillar from vanilla quartz_pillar: blockstate, models (upright + horizontal), item, the shaped recipe
    (two polished blocks stacked) and stonecutting from the stone, loot and tags."""
    ours = f"{STONE}_pillar"

    def sub(obj, key=None):
        if isinstance(obj, dict):
            return {k: sub(v, k) for k, v in obj.items()}
        if isinstance(obj, list):
            return [sub(v, key) for v in obj]
        if isinstance(obj, str):
            if obj.startswith("minecraft:block/quartz_pillar_") and key not in ("model", "parent"):
                return f"pysift:block/{ours}/{ours}_" + obj.rsplit("_", 1)[1]       # top / side texture
            if obj.startswith("minecraft:block/quartz_pillar"):
                return f"pysift:block/{ours}" + obj[len("minecraft:block/quartz_pillar"):]
            return {"minecraft:quartz_pillar": f"pysift:{ours}", "minecraft:quartz_block": f"pysift:polished_{STONE}",
                    "minecraft:blocks/quartz_pillar": f"pysift:blocks/{ours}"}.get(obj, obj)
        return obj
    for kind in ("blockstates", "items"):
        wj(A / f"{kind}/{ours}.json", sub(jar_json(CLIENT, f"assets/minecraft/{kind}/quartz_pillar.json")))
    for m in ("", "_horizontal"):
        wj(A / f"models/block/{ours}{m}.json", sub(jar_json(CLIENT, f"assets/minecraft/models/block/quartz_pillar{m}.json")))
    wj(D / f"pysift/recipe/{ours}.json", sub(jar_json(COMMON, "data/minecraft/recipe/quartz_pillar.json")))
    cut = sub(jar_json(COMMON, "data/minecraft/recipe/quartz_pillar_from_quartz_block_stonecutting.json"))
    cut["ingredient"] = f"pysift:{STONE}"
    wj(D / f"pysift/recipe/{ours}_from_{STONE}_stonecutting.json", cut)
    table = sub(jar_json(COMMON, "data/minecraft/loot_table/blocks/quartz_pillar.json"))
    for d in ("loot_table", "loot_tables"):
        wj(D / f"pysift/{d}/blocks/{ours}.json", table)
    for n in COMMON.namelist():
        if n.startswith("data/minecraft/tags/") and n.endswith(".json") and "/worldgen/" not in n                 and "minecraft:quartz_pillar" in jar_json(COMMON, n)["values"]:
            path = D / "minecraft/tags" / n[len("data/minecraft/tags/"):]
            data = lj(path) if path.exists() else {"replace": False, "values": []}
            data["values"] += [f"pysift:{ours}"] if f"pysift:{ours}" not in data["values"] else []
            wj(path, data)
    NAMES[ours] = (f"{EN} Pillar", f"{ZH}柱")
    FULL_IDS.append(ours)
    return ours


FULL_IDS = []


def main():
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
    # recipes: every vanilla recipe whose result is one of the parts; skipped if an ingredient is still vanilla deepslate
    recipes, skipped = 0, []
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
            skipped.append(m[1])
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
    if PILLAR:
        print("pillar:", pillar())
    motion = D / "minecraft/tags/block/blocks_motion_no_leaves.json"
    data = lj(motion)
    data["values"] += [f"pysift:{b}" for b in [rename(p) for p in FULL] + FULL_IDS if f"pysift:{b}" not in data["values"]]
    wj(motion, data)
    print("derived:", derive())
    for code in ("en_us", "zh_tw"):
        lang = lj(A / f"lang/{code}.json")
        for bid, (en, zh) in NAMES.items():
            lang[f"block.pysift.{bid}"] = en if code == "en_us" else zh
            lang[f"item.pysift.{bid}"] = lang[f"block.pysift.{bid}"]   # block items read item.* in 26.3
        wj(A / f"lang/{code}.json", lang)
    print(f"{len(PARTS)} blocks, {len(models)} models, {len(textures)} textures, {recipes} recipes, {tags} tags")
    import subprocess, sys as _sys                          # keep models grouped per block (tools/texture_pipeline/group_models.py)
    subprocess.run([_sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "texture_pipeline/group_models.py"), str(P)], check=True)
    print("textures:", sorted(t.split("/")[-1] for t in textures))
    if skipped:
        print("recipes skipped (vanilla ingredient left):", skipped)
    if missing:
        print(f"MISSING textures (run paint_{STONE}.py --apply):", missing)


if __name__ == "__main__":
    main()
