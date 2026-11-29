# minecraft-texture-crafter（給其他 agent 的安裝說明）

畫 Minecraft 原版風格貼圖的 Claude Code skill，涵蓋物品、方塊與生物（實體），以 Minecraft 26.3 原版為準。

## 內容

| 檔案 | 用途 |
| :-- | :-- |
| `SKILL.md` | 主流程：第零步設定卡 → 第一步取原版參考 → 第二步色盤 → 第三步工法 A~F → 第四步檢核 |
| `references/texture_art_handbook.md` | 物品與方塊的完整理論（色相偏移、Sel-Out、像素簇、無縫、深色材質） |
| `references/vanilla_building_patterns.md` / `.png` | 原版石磚、磚瓦、磨製等建材的骨架量測 |
| `references/mob_texture_guide.md` | **生物貼圖專欄**：原版 32 張生物的量測表、box UV、光影、色盤、筆法、臉、圖層、氣候變體、升級流程、AI 常見毛病 |
| `scripts/inspect_vanilla_texture.py` | 物品與方塊的原版提取、色盤分析與 18 項檢核（`--kind`） |
| `scripts/inspect_mob_texture.py` | 生物貼圖檢核（原版校準門檻、`--compare` 升級前後比對、`--ref` 並排原版） |

## 安裝

1. 把整個 `minecraft-texture-crafter/` 資料夾放到專案的 `.claude/skills/` 底下（或 `~/.claude/skills/`）。
2. 需要 Python 3.10 以上，以及 Pillow（`pip install pillow`）。
3. 腳本要讀原版貼圖，所以要有 Minecraft 26.3 的 client jar，找的順序是：
   1. 環境變數 `MC_CLIENT_JAR`（直接指到 jar）。
   2. 專案內的 Fabric Loom 快取：`.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/26.3/*.jar`。在 Fabric 專案跑過一次 `gradlew build` 就會有。
   3. `~/.gradle/caches/fabric-loom/26.3/minecraft-client*.jar`。

   如果都沒有：
   - 從 Mojang 的版本清單（`https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`）找到 26.3 的版本 JSON，下載裡面 `downloads.client.url` 的 jar。
   - 把路徑設進 `MC_CLIENT_JAR`。
   - 原版貼圖只拿來量測和參考，不要複製進模組。

## 快速試用

```bash
python -I scripts/inspect_mob_texture.py --search wolf
python -I scripts/inspect_mob_texture.py --vanilla cow/cow_temperate pig/pig_warm
python -I scripts/inspect_mob_texture.py path/to/my_mob.png --ref wolf/wolf
python -I scripts/inspect_vanilla_texture.py item/mace.png --kind handheld
```

## 注意

- `SKILL.md` 裡寫到 `tools/...`、`pysift`、`.texture_backups/` 的段落是 The Sift（pysift）模組專案自己的工具與規則。在別的專案裡把它們當作範例，換成那個專案的對應做法。
- 對使用者的回覆語言依各專案的規定（The Sift 專案用繁體中文）。
