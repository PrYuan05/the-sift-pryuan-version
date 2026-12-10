## v0.1.0 — Baby Friendly Mobs, Breeding & Wild 4-Blub Towers / 友善生物幼體造型、繁殖與野生 4 隻噗魯怪疊疊樂

### 🐣 Custom Baby Models & Breeding (5 Friendly Mobs)
Every friendly mob now has its own **custom adult-derived baby model** (chibi proportions: oversized head/face/ears, short stubby legs, miniaturized adult features) while preserving 100% of each mob's vanilla-style textures, climate variants, dyeable fur layers, and glowmasks!

- **Nuzzle (親暱獸)** — Breed with **Soul Berries** (`pysift:soul_berries`)
  - Full support for **Temperate / Tropical (mini hibiscus flowers) / Cold (128×64 winter fluff)** baby models and **all 25 fur colors** (16 vanilla dyes + 9 Sift dyes), including parent fur color & climate inheritance.
- **Slabber (泥板獸)** — Breed with **Soul Crystal Block** (`pysift:soul_crystal_block`)
  - Oversized calf-like head, cute tiny tongue blep, stubby stone legs, no adult mushrooms; full Temperate / Tropical / Cold baby model support.
- **Echo Golem (迴音傀儡)** — Breed with **Soul Crystal Block** (`pysift:soul_crystal_block`)
  - Native baby growth & resonance breeding: feed two adult Echo Golems Soul Crystal Blocks to spawn a chibi Baby Echo Golem with a mini crystal bud & glowmask; babies follow adults and grow faster when fed Soul Crystal Blocks.
- **Lootkin (藏寶小鬼)** — Breed with **Gold Ingot / Amethyst Shard / Siftite Ingot**
  - Holding shiny breeding treasure stops Lootkins from fleeing so you can lure and breed them; tiny coin pouch, mini horn bud, 6 stubby feet, and full Temperate / Tropical / Cold baby model support.
- **Blub (噗魯怪)** — Breed with **Soul Berries** (`pysift:soul_berries`)
  - Chibi jelly body with oversized floppy ears across **all 5 Blub biome variants** (`Soul Engorged`, `Carapace`, `Meadows` with mini lantern, `Ravines` with mini fins, and `Fungal`).

### 🗼 Wild 4-Blub Stack Towers (野生 4 隻噗魯怪疊疊樂)
- Wild Blubs now have a **35% chance** to spawn as a natural **4-Blub stacked tower** (with a 25% chance for the topmost Blub to be a baby).
- **Top-Only Hop-On / Hop-Off AI & Animations**:
  - Only the **topmost Blub** in a stack can wind up and hop off (`animation.blub.hop_off`).
  - Free ground Blubs naturally seek stacks shorter than 4 and hop onto the top (`animation.blub.hop_on`), swaying gently while stacked (`animation.blub.stack_idle`).
