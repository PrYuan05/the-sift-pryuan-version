"""Fast (<1s) static validator for Minecraft 26.3 datapack JSON schemas under src/main/resources/data/pysift/.
Catches 1.20/1.21 legacy keys that Gradle compileJava / processResources cannot detect!

Usage: python -I tools/verify_datapack_26_3.py
Exit code 1 if any schema error is found.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src/main/resources/data/pysift"
ERRORS: list[str] = []


def err(path: Path, msg: str):
    ERRORS.append(f"{path.relative_to(ROOT)}: {msg}")


def walk_loot_ranges(path: Path, obj, loc=""):
    if isinstance(obj, dict):
        if "min" in obj and "max" in obj and "type" not in obj:
            err(path, f"{loc}: bare min/max range missing '\"type\": \"minecraft:uniform\"'")
        if "functions" in obj:
            err(path, f"{loc}: legacy 'functions' key (MC 26.3 uses 'modifier' with 'type')")
        if "function" in obj:
            err(path, f"{loc}: legacy 'function' key (MC 26.3 uses 'type')")
        if "conditions" in obj and isinstance(obj["conditions"], list):
            for c in obj["conditions"]:
                if isinstance(c, dict) and "condition" in c:
                    err(path, f"{loc}: legacy 'conditions[].condition' (MC 26.3 uses 'condition': {{'type': ...}})")
        for k, v in obj.items():
            walk_loot_ranges(path, v, f"{loc}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_loot_ranges(path, v, f"{loc}[{i}]")


def main():
    # 1. Validate all JSON syntax
    all_jsons = list(DATA.rglob("*.json"))
    parsed = {}
    for p in all_jsons:
        try:
            parsed[p] = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            err(p, f"invalid JSON: {e}")

    # 2. Check worldgen/structure/*.json (26.3 spawn_overrides uses 'count', not minCount/maxCount)
    for p in (DATA / "worldgen/structure").glob("*.json"):
        doc = parsed.get(p)
        if not isinstance(doc, dict):
            continue
        for cat, ov in doc.get("spawn_overrides", {}).items():
            for sp in ov.get("spawns", []):
                if "minCount" in sp or "maxCount" in sp:
                    err(p, f"spawn_overrides.{cat}.spawns uses legacy minCount/maxCount (MC 26.3 requires 'count')")
                if "count" not in sp:
                    err(p, f"spawn_overrides.{cat}.spawns missing required 26.3 'count'")

    # 3. Check loot_table/**/*.json (26.3 uniform type, modifier, condition)
    for folder in ("loot_table", "loot_tables"):
        lt_dir = DATA / folder
        if lt_dir.exists():
            for p in lt_dir.rglob("*.json"):
                doc = parsed.get(p)
                if doc is not None:
                    walk_loot_ranges(p, doc, "root")

    # 4. Check advancement/**/*.json (26.3 minecraft:location player object & predicate key)
    adv_dir = DATA / "advancement"
    if adv_dir.exists():
        for p in adv_dir.rglob("*.json"):
            doc = parsed.get(p)
            if not isinstance(doc, dict):
                continue
            for cname, crit in doc.get("criteria", {}).items():
                if not isinstance(crit, dict):
                    continue
                if crit.get("trigger") == "minecraft:location":
                    cond = crit.get("conditions", {})
                    pl = cond.get("player")
                    if isinstance(pl, list):
                        err(p, f"criteria.{cname}.conditions.player is a list (MC 26.3 requires an object)")
                    elif isinstance(pl, dict):
                        if "condition" in pl:
                            err(p, f"criteria.{cname}.conditions.player uses legacy 'condition' (MC 26.3 uses 'type')")
                        pred = pl.get("predicate", {})
                        if isinstance(pred, dict) and "location" in pred and "minecraft:location" not in pred:
                            err(p, f"criteria.{cname}.conditions.player.predicate uses legacy 'location' (MC 26.3 uses 'minecraft:location')")

    if ERRORS:
        print(f"DATAPACK 26.3 AUDIT FAILED ({len(ERRORS)} error(s)):")
        for e in ERRORS[:40]:
            print("  -", e)
        sys.exit(1)
    print(f"DATAPACK 26.3 AUDIT PASSED ({len(all_jsons)} JSON files verified, 0 errors!)")


if __name__ == "__main__":
    main()
