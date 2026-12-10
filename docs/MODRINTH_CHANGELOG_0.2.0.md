## v0.2.0 — Living Sift, Prism Badlands, Decor Blocks & Polish / 隙浮生機、彩層惡地、裝飾方塊與全面優化

---

### ✨ Added / 新增內容

#### 🏜️ New Biome & Worldgen / 全新生態系與世界生成
- **Prism Badlands (`pysift:prism_badlands` / 彩層惡地)**
  - An Overworld Badlands–inspired color-banded biome in The Sift featuring cleanly zoned **`teal_capped_bleached_sand`** plateaus, **`bleached_sandstone`** shelves, and **`pale_sand`** dune basins.
  - Crisp, uniform single-color horizontal strata and layered flat-topped mesas (`spire_prism_badlands`) built with 6 SiftColors terracottas (**Mint**, **Teal**, **Soul Blue**, **Void**, **Rose**, **Coral**) interleaved with natural bleached sandstone bands, spirit ponds, and badlands flora (`soft_teal_*`, `rift_mint_*`, `blue_curled_fern`, `olive_forked_stalk`, `yellow_agave`, `carapace_flower`, `puff_grass`, `bone_spire`, and cliff vines).
- **Teal-Capped Bleached Sandstone (`pysift:teal_capped_bleached_sand` / 青覆漂白砂岩)**
  - Reworked `teal_capped_gray_strata` into a bleached-sandstone variant capped with a `silted_strata`-matched aqua-teal turf crust, with full English & Traditional Chinese localization and vegetation support.
- **3 New Small Narrative Structures / 3 座全新敘事小結構**
  - **Blub Hot Spring (`blub_hot_spring`)**, **Singer Pavilion (`singer_pavilion`)**, and **Lootkin Burrow (`lootkin_burrow`)** — naturally generated in The Sift and registered for `/pysift_showcase`.

#### 🧱 New Blocks, Storage Metals & Beacon Support / 新增方塊、金屬塊與烽火台支援
- **Block of Soulite (`pysift:soulite_block` / 靈髓塊)**
  - Crafted from 9× `soulite_ingot` (and reversible back to 9 ingots), featuring a custom Jappa-style forged steel-blue texture with subtle aqua soul-rune glints and Netherite-grade blast resistance.
- **Full Beacon Support / 完整烽火台支援**
  - **Beacon Base Blocks (`#minecraft:beacon_base_blocks`)**: `siftite_block`, `patina_block`, `soulite_block`, and `soul_crystal_block` can now power Beacons.
  - **Beacon Payment Items (`#minecraft:beacon_payment_items`)**: `siftite_ingot`, `patina_ingot`, `soulite_ingot`, `aurum_ingot`, and `charoite` can be used to activate Beacon powers.
- **New Decorative Blocks / 全新裝飾方塊**
  - **Soul Wind Chime (`soul_wind_chime`)**: hangs and sways smoothly with damped pendulum physics in the breeze and when clicked.
  - **Echo Brazier (`echo_brazier`)**: lit and unlit soul-fire brazier using vanilla animated soul campfire fire.
  - **Blub Jelly Lamp (`blub_jelly_lamp`)**: translucent square jelly cube with floppy ears and suspended glowing Blub eyes.
  - **25-Color Sift Paper Lanterns (`<color>_sift_lantern`)**: standing and hanging paper lanterns in all **9 Sift colors + all 16 vanilla dye colors**, framed in solid forged dark iron.
- **Varied Dark Slate Masonry Family (`varied_dark_slate`)**
  - Added `polished_varied_dark_slate`, `cracked_varied_dark_slate_bricks`, and `smooth_varied_dark_slate` (each with Slab, Stairs, and Wall variants) with hand-painted variegated slate textures.

#### 🐾 Living Ecology & Advancements / 生態互動與進度
- **Living Sift Mob Interactions**:
  - **Baby Nuzzle**: warm nuzzle grants brief `Regeneration I`.
  - **Baby Slabber**: sniffs and digs up Soul Berries.
  - **Baby Lootkin**: trades shiny Gold Nuggets / Amethyst Shards.
  - **4-Blub Stack Cascade**: responds with a synchronized cascade wave to Goat Horns and Tuning Forks.
  - **Pollinator**: accelerates growth of flowered Slabbers.
  - **Adult & Baby Echo Golems**: resonant crystal harmony interactions.
- **6 New Advancements**: `blub_tower`, `warm_nuzzle`, `sift_rainbow_nuzzle`, `mini_choir`, `baby_collection`, and `living_landmarks`.

#### 🎨 Texture & Content Polish / 材質翻新與精簡
- Repainted **29 overly smooth `chiseled_*_top.png`** textures (plus standalone flat stone/brick variants) with proper Jappa stone-grain clusters, contrast, and direction-aware Hue Shifting.
- Pruned **214 unused legacy blocks** (78 ungenerated base blocks + 17 unused building sets) and their orphaned models, recipes, and textures for a leaner, cleaner catalog.

---

### 🐛 Fixed / 問題修復
- **Wild 4-Blub Stack Floating Fix / 修正野外 4 隻布魯布疊疊樂懸空問題**: Overrode `getPassengerAttachmentPoint` (`0.54 * scale`) and `getVehicleAttachmentPoint` (`Vec3.ZERO`) in `BlubEntity` to match Blub's 9 px visual head height instead of the 0.8-block hitbox height, so stacked Blubs sit flush on top of each other.
- **Ritual Singer's Miniature Echo Golem / 修正吟唱者懷中迷你迴音傀儡模型**: `EchoGolemEntity.becomeToy()` now sets `setBaby(true)` with `Attributes.SCALE = 0.72` so carried mini Echo Golems render with the proper chibi baby model.
- **Creative Tab Ordering & Placement / 修正創造模式分頁排序與歸類**:
  - Preserved the original color-grouped order in the **Sift: Colored Blocks** tab (`Section.COLORED` is no longer scrambled when colored blocks are used in worldgen or structures).
  - Moved `siftite_block`, `raw_siftite_block`, `raw_patina_block`, and `soulite_block` into the main Building/Natural tabs (and vanilla tabs) instead of the Unused Blocks tab.
- **Sift Paper Lantern Visuals / 修正紙燈籠貼圖閃爍與頂框材質**: Eliminated coplanar Z-fighting on the top frame and repainted the frame texture as pure forged dark iron (removed unintended brass/wood stripe).
- **Soul Wind Chime Click Direction / 修正靈魂風鈴點擊擺動方向**: Corrected the pitch/roll sign so tapping a chime swings it away from the player naturally.
- **Prism Badlands Mesa Layer Mixing / 修正彩層惡地台地混色問題**: Added `sharp_bands: true` to `StrataSpireFeature` to disable vertical boundary dithering on Prism Badlands mesas, ensuring each horizontal terracotta layer is 100% uniform single-color.
- **Minecraft 26.3 Datapack Compliance / 修正 MC 26.3 資料包格式相容性**: Updated structure spawn counts (`count`), uniform loot roll ranges (`type: minecraft:uniform`), entry modifiers (`modifier`), loot conditions (`condition`), and advancement location predicates (`minecraft:location`) for clean world loading in Minecraft 26.3.
