## v0.1.1 — Bug Fixes / 問題修復（待發布草稿）

### 🐛 Bug Fixes / 修復項目
- **Ritual Singer's Baby Echo Golem (儀式歌者懷抱的小迴音傀儡)**
  - Fixed the miniature Echo Golem that the Ritual Singer picks up and spins around while waiting during the Ancient City portal ritual (`EchoGolemEntity.becomeToy()`): it now uses the new **custom Baby Echo Golem model** (`setBaby(true)`, `echo_golem_baby.geo.json`) scaled cleanly (`0.72`) to match the Singer's arms instead of a shrunk adult model.
  - 修正遠古城市開門儀式期間，歌者等待時抱起舉高轉圈圈的小迴音傀儡仍套用舊版縮小成體的問題，現已正式替換為**專屬幼體迴音傀儡模型**（含迷你水晶芽與夜光層），並微調縮放比例以完美貼合歌者雙手懷抱動作。
