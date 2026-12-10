import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/models"))
import geo_preview3d as gp  # noqa: E402

MOD = ROOT / "src/main/resources/assets/pysift/geckolib/models/entity"
TEX = ROOT / "src/main/resources/assets/pysift/textures/entity"


def expand_box_uv(geo_doc):
    for b in geo_doc["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            uv = c.get("uv")
            if isinstance(uv, list):
                u, v = uv
                w, h, d = [max(1, int(round(s))) for s in c["size"]]
                c["uv"] = {
                    "north": {"uv": [u + d, v + d], "uv_size": [w, h]},
                    "south": {"uv": [u + 2 * d + w, v + d], "uv_size": [w, h]},
                    "east":  {"uv": [u, v + d], "uv_size": [d, h]},
                    "west":  {"uv": [u + d + w, v + d], "uv_size": [d, h]},
                    "up":    {"uv": [u + d, v], "uv_size": [w, d]},
                    "down":  {"uv": [u + d + w, v], "uv_size": [w, d]},
                }
    return geo_doc


rows = []
for m, label in [
    ("nuzzle", "Nuzzle Baby (adult-derived)"),
    ("slabber", "Slabber Baby (adult-derived)"),
    ("echo_golem", "Echo Golem Baby (adult-derived)"),
    ("lootkin", "Lootkin Baby (adult-derived)"),
    ("blub", "Blub Baby (adult-derived)"),
]:
    geo_doc = expand_box_uv(json.loads((MOD / f"{m}_baby.geo.json").read_text(encoding="utf-8")))
    tex = Image.open(TEX / f"{m}.png").convert("RGBA")
    rows.append(gp.render_views(geo_doc, tex, scale=10, title=label))

w = max(r.width for r in rows)
h = sum(r.height for r in rows) + 10 * (len(rows) - 1)
sheet = Image.new("RGB", (w, h), (22, 26, 34))
y = 0
for r in rows:
    sheet.paste(r.convert("RGB"), ((w - r.width) // 2, y))
    y += r.height + 10

out = Path(r"C:\Users\hoeyl\.gemini\antigravity\brain\1c27bf23-f9ee-42d8-a5df-d15ed456cc09\baby_mobs_3d_preview.jpg")
sheet.thumbnail((1200, 1750), Image.LANCZOS)
sheet.save(out, "JPEG", quality=84)
print("Saved preview:", out, out.stat().st_size, "bytes")
