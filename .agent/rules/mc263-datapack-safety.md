# Minecraft 26.3 Datapack Safety Rules (The Sift Workspace)

`compileJava` and `processResources` ONLY compile Java and copy JSON files—they NEVER validate Minecraft 26.3 datapack codecs (`worldgen/`, `loot_table/`, `advancement/`, `recipe/`). Follow these mandatory rules on every task that adds or edits files under `src/main/resources/data/`:

1. **Always Reference the Live 26.3 Vanilla JAR Schema First**
   - Before writing any new `worldgen/structure`, `loot_table`, `advancement`, or `recipe` JSON, inspect an existing 26.3 vanilla example inside `~/.gradle/caches/fabric-loom/26.3/minecraft-common.jar` (or an existing working file in `src/main/resources/data/pysift/`).
   - Never rely on 1.20/1.21 memory for JSON keys! Known **Minecraft 26.3 breaking schema changes**:
     - **`worldgen/structure/*.json`**: `spawn_overrides.*.spawns[]` uses `"count"` (NOT `"minCount"` / `"maxCount"`).
     - **`loot_table/**/*.json`**:
       - Range providers MUST include `"type": "minecraft:uniform"` (never bare `{"min": a, "max": b}`).
       - Entry modifiers use `"modifier": [{"type": "minecraft:set_count", ...}]` (NOT `"functions"` / `"function"`).
       - Pool/entry conditions use `"condition": {"type": "..."}` (NOT `"conditions": [{"condition": "..."}]`).
     - **`advancement/**/*.json`**: `minecraft:location` uses `"player": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:location": {...}}}` (an object with `"type"` and `"minecraft:location"`, NOT a list with `"condition"` and `"location"`).
     - **`structure/*.nbt`**: `DataVersion` is `5023`, palette entries use `"id"` / `"properties"` (NOT `"Name"` / `"Properties"`).

2. **Mandatory Pre-Delivery Verification Gate**
   - After ANY edit to `src/main/resources/data/`, ALWAYS run:
     ```powershell
     python -I tools/verify_datapack_26_3.py
     ```
   - Whenever adding new structures, loot tables, advancements, or biomes, ALWAYS run a headless boot smoke test with `.\gradlew.bat runSiftTestServer --no-daemon` (which uses isolated `run-server/`) and confirm `run-server/logs/latest.log` reaches `Done (` with **zero** `Registry loading errors` / `Failed to parse` lines before reporting completion to the user, then cleanly stop the test server.
