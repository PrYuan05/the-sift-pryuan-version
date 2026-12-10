"""Audit ModBlocks.DEFS blocks currently in not_in_worldgen.json and check if any are referenced in Java/recipes/tags."""
import json
import pathlib
import re

P = pathlib.Path(__file__).resolve().parents[2]
D = P / "src/main/resources/data/pysift"
niw = json.loads((D / "tags/block/not_in_worldgen.json").read_text(encoding="utf-8"))["values"]
niw_ids = {(v["id"] if isinstance(v, dict) else v).split(":", 1)[1] for v in niw}

java = (P / "src/main/java/pryuan05/pysift/block/ModBlocks.java").read_text(encoding="utf-8")
defs = re.findall(r'\b(?:block|pillar|facing)\("([a-z0-9_]+)"', java)
set_bases = set(re.findall(r'"([a-z0-9_]+)"', re.search(r"BUILDING_SETS = List\.of\((.*?)\);", java, re.S)[1]))

# Check all recipes
recipe_refs = set()
for f in (D / "recipe").rglob("*.json"):
    for m in re.findall(r'"pysift:([a-z0-9_]+)"', f.read_text(encoding="utf-8")):
        recipe_refs.add(m)

# Check all Java files outside ModBlocks.java
other_java_refs = set()
for f in (P / "src/main/java").rglob("*.java"):
    if f.name == "ModBlocks.java":
        continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for b in niw_ids:
        if f'"{b}"' in txt:
            other_java_refs.add(b)

unused_defs = [b for b in defs if b in niw_ids]
print(f"ModBlocks.DEFS in not_in_worldgen: {len(unused_defs)}")
for b in unused_defs:
    flags = []
    if b in set_bases:
        flags.append("HAS_SET")
    if b in recipe_refs:
        flags.append("IN_RECIPE")
    if b in other_java_refs:
        flags.append("IN_JAVA")
    print(f"  {b:40s} {' '.join(flags)}")

# Also check ModProgression blocks in not_in_worldgen
prog_txt = "\n".join(p.read_text(encoding="utf-8") for p in (P / "src/main/java/pryuan05/pysift/progression").glob("*.java"))
prog_blocks = re.findall(r'register(?:Block|Plant)\("([a-z0-9_]+)"', prog_txt)
print("\nModProgression blocks in not_in_worldgen:", [b for b in prog_blocks if b in niw_ids])
