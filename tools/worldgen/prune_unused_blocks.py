"""Safely remove all ModBlocks.DEFS blocks (and their BUILDING_SETS members) that are in pysift:not_in_worldgen
and not referenced by any worldgen, dimension, or structure NBT.

Usage: python -I tools/worldgen/prune_unused_blocks.py [--apply]
"""
import gzip
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "src/main/resources"
A = RES / "assets/pysift"
D = RES / "data/pysift"
MOD_BLOCKS = ROOT / "src/main/java/pryuan05/pysift/block/ModBlocks.java"

SET_SUFFIXES = ("_bricks", "_slab", "_stairs", "_wall", "_brick_slab", "_brick_stairs", "_brick_wall")


def expand_set(base: str) -> list[str]:
    return [base, f"chiseled_{base}_bricks"] + [f"{base}{suf}" for suf in SET_SUFFIXES]


def collect_worldgen_and_structure_refs() -> set[str]:
    ref_re = re.compile(r'"pysift:([a-z0-9_]+)')
    used = set()
    for folder in (D / "worldgen", D / "dimension"):
        if folder.exists():
            for f in folder.rglob("*.json"):
                used |= set(ref_re.findall(f.read_text(encoding="utf-8")))
    if (D / "structure").exists():
        for f in (D / "structure").rglob("*.nbt"):
            raw = gzip.decompress(f.read_bytes())
            used |= {m.decode() for m in re.findall(rb"pysift:([a-z0-9_]+)", raw)}
    return used


def main():
    apply = "--apply" in sys.argv
    niw_data = json.loads((D / "tags/block/not_in_worldgen.json").read_text(encoding="utf-8"))
    niw_ids = {(v["id"] if isinstance(v, dict) else v).split(":", 1)[1] for v in niw_data["values"]}

    java = MOD_BLOCKS.read_text(encoding="utf-8")
    defs = re.findall(r'\b(?:block|pillar|facing)\("([a-z0-9_]+)"', java)
    bs_match = re.search(r"BUILDING_SETS = List\.of\((.*?)\);", java, re.S)
    set_bases = set(re.findall(r'"([a-z0-9_]+)"', bs_match.group(1))) if bs_match else set()

    wg_used = collect_worldgen_and_structure_refs()
    target_bases = [b for b in defs if b in niw_ids and b not in wg_used]
    target_set_bases = [b for b in target_bases if b in set_bases]

    all_remove = set()
    for b in target_bases:
        all_remove.add(b)
        if b in set_bases:
            all_remove.update(expand_set(b))

    # Double-check none of all_remove are used in worldgen/structures
    overlap = all_remove & wg_used
    if overlap:
        print("SAFETY ABORT: overlap with worldgen/structures:", sorted(overlap))
        sys.exit(1)

    print(f"Target base blocks to remove: {len(target_bases)} ({len(target_set_bases)} with building sets)")
    print(f"Total block IDs to remove: {len(all_remove)}")

    # Check Java references outside ModBlocks.java
    for jf in (ROOT / "src/main/java").rglob("*.java"):
        if jf.name == "ModBlocks.java":
            continue
        txt = jf.read_text(encoding="utf-8", errors="ignore")
        hits = sorted(b for b in all_remove if f'"{b}"' in txt)
        if hits:
            print(f"  Java ref in {jf.relative_to(ROOT)}: {hits}")

    if not apply:
        print("Dry-run complete. Re-run with --apply to execute.")
        return

    # 1. Remove from ModBlocks.java (DEFS entries + BUILDING_SETS entries)
    new_lines = []
    removed_def_lines = 0
    for ln in java.splitlines(keepends=True):
        m = re.search(r'\b(?:block|pillar|facing)\("([a-z0-9_]+)"', ln)
        if m and m.group(1) in target_bases:
            removed_def_lines += 1
            continue
        new_lines.append(ln)
    new_java = "".join(new_lines)

    # Rebuild BUILDING_SETS List.of(...) cleanly without removed set bases
    def _clean_sets(m):
        kept = [s for s in re.findall(r'"([a-z0-9_]+)"', m.group(1)) if s not in target_set_bases]
        if not kept:
            return "BUILDING_SETS = List.of();"
        rows = []
        for i in range(0, len(kept), 5):
            rows.append("            " + ", ".join(f'"{s}"' for s in kept[i : i + 5]))
        return "BUILDING_SETS = List.of(\n" + ",\n".join(rows) + "\n    );"

    new_java = re.sub(r"BUILDING_SETS = List\.of\((.*?)\);", _clean_sets, new_java, flags=re.S)
    MOD_BLOCKS.write_text(new_java, encoding="utf-8")
    print(f"Updated ModBlocks.java: removed {removed_def_lines} DEFS lines & {len(target_set_bases)} BUILDING_SETS entries")

    # 2. Delete blockstates, items, item models, block models, loot tables
    del_files, del_dirs = 0, 0
    for bid in sorted(all_remove):
        for p in (
            A / f"blockstates/{bid}.json",
            A / f"items/{bid}.json",
            A / f"models/item/{bid}.json",
            A / f"models/block/{bid}.json",
            D / f"loot_table/blocks/{bid}.json",
            D / f"loot_tables/blocks/{bid}.json",
        ):
            if p.exists():
                p.unlink()
                del_files += 1
        mdir = A / "models/block" / bid
        if mdir.is_dir():
            shutil.rmtree(mdir)
            del_dirs += 1

    # 3. Delete recipes referencing any removed block
    del_recipes = 0
    if (D / "recipe").exists():
        for rf in list((D / "recipe").rglob("*.json")):
            txt = rf.read_text(encoding="utf-8")
            refs = set(re.findall(r'"pysift:([a-z0-9_]+)"', txt))
            if refs & all_remove:
                rf.unlink()
                del_recipes += 1

    # 4. Delete unreferenced block textures belonging to removed blocks
    still_used_tex = set()
    for mf in (A / "models").rglob("*.json"):
        for m in re.findall(r"pysift:block/([a-z0-9_/]+)", mf.read_text(encoding="utf-8")):
            still_used_tex.add(m)

    del_pngs = 0
    tex_root = A / "textures/block"
    for bid in sorted(all_remove):
        tdir = tex_root / bid
        if tdir.is_dir():
            for png in list(tdir.rglob("*.png")):
                rel = png.relative_to(tex_root).with_suffix("").as_posix()
                if rel not in still_used_tex:
                    png.unlink()
                    del_pngs += 1
            # Remove empty directory
            if not any(tdir.iterdir()):
                tdir.rmdir()

    # 5. Strip removed block IDs from all block/item tags under data/minecraft/tags & data/pysift/tags
    cleaned_tags = 0
    for tag_root in (RES / "data/minecraft/tags", D / "tags"):
        if not tag_root.exists():
            continue
        for tf in tag_root.rglob("*.json"):
            data = json.loads(tf.read_text(encoding="utf-8"))
            if "values" not in data or not isinstance(data["values"], list):
                continue
            orig_len = len(data["values"])
            new_vals = []
            for v in data["values"]:
                vid = v["id"] if isinstance(v, dict) else v
                if isinstance(vid, str) and vid.startswith("pysift:") and vid.split(":", 1)[1] in all_remove:
                    continue
                new_vals.append(v)
            if len(new_vals) != orig_len:
                data["values"] = new_vals
                tf.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                cleaned_tags += 1

    # 6. Strip lang keys
    for lname in ("en_us.json", "zh_tw.json"):
        lp = A / "lang" / lname
        ldata = json.loads(lp.read_text(encoding="utf-8"))
        for bid in all_remove:
            ldata.pop(f"block.pysift.{bid}", None)
            ldata.pop(f"item.pysift.{bid}", None)
        lp.write_text(json.dumps(dict(sorted(ldata.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 7. Prune deleted PNGs from recolor_manifest.json & ai_texture_hashes.json
    mpath = ROOT / "tools/texture_pipeline/recolor_manifest.json"
    if mpath.exists():
        mdata = json.loads(mpath.read_text(encoding="utf-8"))
        mdata["entries"] = [e for e in mdata.get("entries", []) if (A / e["file"]).exists()]
        mpath.write_text(json.dumps(mdata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    hpath = ROOT / "tools/ai_texture_hashes.json"
    if hpath.exists():
        hdata = json.loads(hpath.read_text(encoding="utf-8"))
        hdata = {k: v for k, v in hdata.items() if (ROOT / k).exists()}
        hpath.write_text(json.dumps(dict(sorted(hdata.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Deleted: {del_files} json files, {del_dirs} model dirs, {del_recipes} recipes, {del_pngs} PNGs; cleaned {cleaned_tags} tag files.")


if __name__ == "__main__":
    main()
