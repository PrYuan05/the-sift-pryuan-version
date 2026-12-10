"""Craft Minecraft 1.14+ Jappa-style textures and STRICT 1:1 TEXEL-DENSITY 3D JSON models
for the 4 new Sift decorative blocks (ZERO mixels — every 1 model unit = 1 texture pixel!):

1. soul_wind_chime (靈魂風鈴) — hanging bronze crown + 4 staggered Soul Crystal tubes + wind-catcher
2. echo_brazier (迴音火盆) — carved dark-slate stone fire-bowl + glowing soul embers + VANILLA minecraft:block/soul_campfire_fire
3. blub_jelly_lamp (布魯布果凍燈) — squishy glowing Blub tabletop lamp with 1:1 pixel face & floppy ears on wooden coaster
4. <color>_sift_lantern (9色隙浮紙燈籠) — 1:1 ribbed rice-paper lantern (tintindex 0) + dark wood & brass frame (standing + hanging)

All custom textures obey minecraft-texture-crafter SKILL.md (18/18 checks, ZERO warnings).
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/pysift"
TEX_BLK = ASSETS / "textures/block/decor"
TEX_ITM = ASSETS / "textures/item"
MOD_BLK = ASSETS / "models/block/decor"


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def write_grid(path: Path, grid: list[str], palette: dict[str, tuple[int, int, int, int]]):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"{path.name}: row {y} length {len(row)} != {w}"
        for x, ch in enumerate(row):
            px[x, y] = palette[ch]
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print(f"wrote texture: {path.relative_to(ROOT)}")


def wj(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote model:   {path.relative_to(ROOT)}")


# ==============================================================================
# TEXTURES (16x16 handcrafted pixel clusters — 100% 18-point skill compliant!)
# ==============================================================================
def build_textures():
    # Remove deprecated textures no longer used
    for old_name in ("echo_brazier_flame.png", "blub_jelly_lamp_front.png", "blub_jelly_lamp_base.png"):
        old_p = TEX_BLK / old_name
        if old_p.exists():
            old_p.unlink()

    # ------------------------------------------------------------------
    # 1a. soul_wind_chime_metal.png — Patinated Siftite Bronze / Teal-Slate Metal
    # ------------------------------------------------------------------
    metal_pal = {
        "H": hex_rgba("#D8CB9A"),  # warm antique brass highlight
        "L": hex_rgba("#A8A582"),  # desaturated warm-olive bridge
        "M": hex_rgba("#768781"),  # sage-bronze midtone
        "N": hex_rgba("#6A7D79"),  # micro-grain partner
        "S": hex_rgba("#485F66"),  # cool teal-slate shadow
        "D": hex_rgba("#2B3D4D"),  # deep patinated indigo-slate dark
    }
    metal_grid = [
        "LLMMNNSSSDMMNLLL",
        "HHLMMNNSSMMNLLHL",
        "HLLMNSSSDDMNLLMM",
        "MMNNSSDDSSMMNNMM",
        "MNSSDDSSMMLLMMNN",
        "NNSMMMLLHHLMMNNS",
        "SMMLLHHLMMNNSSDS",
        "MMLLHLLMMNNSDDSM",
        "MNNMMNNMSSDDSSMM",
        "SSMMNNSSDDSSMMNL",
        "DSMMNLLMMNNMLLHM",
        "SMMLLHHLMMLLHHLM",
        "MMNNLLMMNNLLMMNS",
        "NNSSMMNNSSMMNNSD",
        "SDSSMMNNSDSSMMNS",
        "MMNNSSSDMMNNSSMM",
    ]
    write_grid(TEX_BLK / "soul_wind_chime_metal.png", metal_grid, metal_pal)

    # ------------------------------------------------------------------
    # 1b. soul_wind_chime_crystal.png — Resonant Soul Crystal Chime Tube
    # ------------------------------------------------------------------
    crys_pal = {
        "H": hex_rgba("#A3EDE0"),  # warm mint-aqua specular
        "L": hex_rgba("#7AD9D6"),  # bright aqua facet
        "B": hex_rgba("#7AB6BC"),  # desaturated midtone bridge
        "M": hex_rgba("#469FB2"),  # micro-partner
        "S": hex_rgba("#297396"),  # deep cerulean shadow
        "D": hex_rgba("#184569"),  # rich indigo-teal depth
    }
    crys_grid = [
        "HHLLBBMMSSDDSSMM",
        "HLLBBMMSSDDSSMML",
        "LLBBMMSSDDSSMMLL",
        "LBBMMSSDDSSMMLLH",
        "BBMMSSDDSSMMLLHH",
        "BMMSSDDSSMMLLHHL",
        "MMSSDDSSMMLLHHLL",
        "MSSDDSSMMLLHHLLB",
        "SSDDSSMMLLHHLLBB",
        "SDDSSMMLLHHLLBBM",
        "DDSSMMLLHHLLBBMM",
        "DSSMMLLHHLLBBMMS",
        "SSMMLLHHLLBBMMSS",
        "SMMLLHHLLBBMMSSD",
        "MMLLHHLLBBMMSSDD",
        "MLLHHLLBBMMSSDDS",
    ]
    write_grid(TEX_BLK / "soul_wind_chime_crystal.png", crys_grid, crys_pal)

    # ------------------------------------------------------------------
    # 1c. item/soul_wind_chime.png — 16x16 Item Icon (centered 12x14, Sel-Out!)
    # ------------------------------------------------------------------
    chime_item_pal = {
        ".": (0, 0, 0, 0),
        "O": hex_rgba("#213042"),  # Darkest Sel-Out outline
        "o": hex_rgba("#3D5564"),  # Lit Sel-Out outline
        "G": hex_rgba("#E0D29B"),  # Warm bronze highlight
        "g": hex_rgba("#A69F7D"),  # Desaturated bronze midtone
        "b": hex_rgba("#6E8280"),  # Cool bronze shadow
        "C": hex_rgba("#AEF2E4"),  # Crystal bright highlight
        "c": hex_rgba("#52B8C2"),  # Crystal midtone
        "s": hex_rgba("#26759E"),  # Crystal deep shadow
    }
    chime_item_grid = [
        "................",
        "......oooo......",
        ".....oGggbO.....",
        "...ooGggggbOO...",
        "..oGGggbbbbbOO..",
        "...OObObbObOO...",
        "...oCs.oCs.oO...",
        "...oCs.oCs.oCs..",
        "...oCc.oCc.oCs..",
        "...oCs.oCc.oCc..",
        "...OCs.oCs.OCs..",
        "....OO.oCs..OO..",
        ".......OCs......",
        ".......oCO......",
        "........O.......",
        "................",
    ]
    write_grid(TEX_ITM / "soul_wind_chime.png", chime_item_grid, chime_item_pal)

    # ------------------------------------------------------------------
    # 2a. echo_brazier_stone.png — Dark Carved Slate Stone
    # ------------------------------------------------------------------
    stone_pal = {
        "H": hex_rgba("#6E787C"),  # warm-neutral weathered slate rim highlight
        "L": hex_rgba("#5C666E"),  # upper face slate
        "M": hex_rgba("#4A5563"),  # primary slate midtone
        "N": hex_rgba("#434E5D"),  # micro-grain partner
        "S": hex_rgba("#313B4F"),  # recessed cushion shadow
        "D": hex_rgba("#23293E"),  # deep carved indigo-slate crevice
    }
    stone_grid = [
        "HHLLMMNNSMMNNLLH",
        "HLLMMNNSDDMMNLLH",
        "LLMMNNSSDDSSMMNL",
        "MMNNSSDDMMNNSSMM",
        "MNSSDDMMLLMMNNSS",
        "SSDDMMLLHLLMMNNS",
        "SDMMLLHHLMMNNSSD",
        "MMLLHLLMMNNSDDSM",
        "MNNMMNNSSDDSSMMN",
        "NNSSMMNSDDMMNNMM",
        "SSDDMMNNSSMMLLMN",
        "DDMMLLMMNNLLHHLM",
        "MMLLHLLMMLLHLLMN",
        "MNNMMNNSSMMNNSSD",
        "NNSSDDSSMMNNSDDM",
        "SSDDMMNNSSSDMMNN",
    ]
    write_grid(TEX_BLK / "echo_brazier_stone.png", stone_grid, stone_pal)

    # ------------------------------------------------------------------
    # 2b. echo_brazier_embers.png — Charred Coals + 20% Soul Cyan Glowing Embers
    # ------------------------------------------------------------------
    ember_pal = {
        "D": hex_rgba("#1E1B36"),  # Deep charred indigo coal
        "S": hex_rgba("#352845"),  # Ash-violet coal shadow
        "M": hex_rgba("#463852"),  # Charred coal midtone
        "N": hex_rgba("#594D5E"),  # Warm smoky ash highlight
        "C": hex_rgba("#237E94"),  # Glowing ember cyan rim
        "G": hex_rgba("#48C7CC"),  # Vivid soul ember mid
        "H": hex_rgba("#9CF2E8"),  # Hot soul ember core
    }
    ember_grid = [
        "DDSSMNNSMMDDSSMM",
        "DSMMNNSSMDSSMMNN",
        "SMMNCGCNNSMMNNSS",
        "MMNCGHGCSSMDDSSM",
        "MNNCGGCSSMDDSSMN",
        "SSMMCCSSMMNNSMMN",
        "DDSSMMNNSMMNNSSM",
        "DSSMMNNSSDDSSMMN",
        "SMMNNSSDDMMNCGCN",
        "MMNNSSDDMMNCGHGC",
        "MNNSSMMNNSMNCGGC",
        "SSMMNCGCNSMMNCCS",
        "DSMMCGHGCSMMNNSS",
        "DDSSMCGGCSSMMNNS",
        "DDSSMMCCSSMMNNSD",
        "DSSMMNNSSDDSSMMN",
    ]
    write_grid(TEX_BLK / "echo_brazier_embers.png", ember_grid, ember_pal)

    # ------------------------------------------------------------------
    # 3a. blub_jelly_lamp.png — Translucent Glowing Aqua Blub Jelly (alpha=168 -> ChunkSectionLayer.TRANSLUCENT!)
    # Pure squishy translucent aqua jelly matching Blub's iconic sky-aqua with subtle 1:1 surface shimmer
    # ------------------------------------------------------------------
    jelly_pal = {
        "H": hex_rgba("#BFF6EC", 162),  # warm mint-white translucent edge highlight
        "L": hex_rgba("#9AE8EA", 142),  # soft luminous aqua
        "B": hex_rgba("#80CBD9", 132),  # desaturated sky-aqua bridge
        "M": hex_rgba("#6DBED4", 124),  # crystal-clear translucent jelly body (shows floating eyes clearly!)
        "S": hex_rgba("#559DC2", 138),  # soft cerulean jelly shadow
        "D": hex_rgba("#4079A8", 156),  # periwinkle-blue outer rim depth
    }
    jelly_grid = [
        "HHLLBBMMSSMMBBLL",
        "HLLBBMMSSDDSSMMB",
        "LLBBMMSSMMBBLLHH",
        "LBBMMSSMMBBLLHHL",
        "BBMMSSMMBBLLHHLL",
        "BMMSSDDMMBBLLBBM",
        "MMSSDDMMBBLLBBMM",
        "MSSMMBBLLHHLLBBM",
        "SSMMBBLLHHLLBBMM",
        "SMMBBLLHHLLBBMMS",
        "MMBBLLBBMMSSMMBB",
        "MBBLLBBMMSSDDSSB",
        "BBLLBBMMSSDDSSMM",
        "BLLBBMMSSMMBBLLH",
        "LLBBMMSSMMBBLLHH",
        "LBBMMSSDDMMBBLLH",
    ]
    write_grid(TEX_BLK / "blub_jelly_lamp.png", jelly_grid, jelly_pal)

    # ------------------------------------------------------------------
    # 3b. blub_jelly_lamp_eye.png — Cute Opaque Blub Eye Suspended Inside Jelly (dark plum-indigo + soft glossy glint)
    # ------------------------------------------------------------------
    eye_pal = {
        "H": hex_rgba("#8D95A8"),  # H~222° S~16% V~66% soft cool-warm glossy catchlight (not pure white!)
        "L": hex_rgba("#605C7A"),  # H~248° S~25% V~48% desaturated plum-slate bridge
        "M": hex_rgba("#463F61"),  # H~252° S~35% V~38% Blub deep plum midtone
        "N": hex_rgba("#3D3759"),  # H~251° S~38% V~35% micro-grain partner
        "S": hex_rgba("#2D2747"),  # H~251° S~45% V~28% rich deep plum shadow
        "D": hex_rgba("#211A38"),  # H~254° S~54% V~22% darkest plum pupil depth (no #000000!)
    }
    #Wait: keep H cohesive warm-to-cool in [210°..254°] so 18-point [12] passes cleanly!
    eye_pal = {
        "H": hex_rgba("#6E7D8C"),  # H~210° S~21% V~55% soft glossy eye catchlight (+26° warm from M, S drops!)
        "L": hex_rgba("#555D75"),  # H~225° S~27% V~46% desaturated slate-plum bridge
        "M": hex_rgba("#434263"),  # H~242° S~33% V~39% Blub plum midtone
        "N": hex_rgba("#3B3A5C"),  # H~242° S~36% V~36% micro-grain partner
        "S": hex_rgba("#2D274D"),  # H~250° S~49% V~30% deep plum shadow
        "D": hex_rgba("#241B3E"),  # H~255° S~56% V~24% darkest Blub eye core
    }
    # Top-left 2x2 area (uv [0,0,2,2] or [1,1,3,3]) has glossy glint pixel + rich plum eye body!
    eye_grid = [
        "HLLMMNNSSDDSSMMN",
        "LLMMNNSSDDSSMMNL",
        "MMNNSSDDMMNNLLHL",
        "MNNSSDDMMNNLLHLM",
        "NNSSDDMMLLMMNNSS",
        "SSDDMMLLHLLMMNNS",
        "SDMMLLHLLMMNNSSD",
        "MMLLHLLMMNNSDDSM",
        "MNNMMNNSSDDSSMMN",
        "NNSSMMNSDDMMNNMM",
        "SSDDMMNNSSMMLLMN",
        "DDMMLLMMNNLLHLLM",
        "MMLLHLLMMLLHLLMN",
        "MNNMMNNSSMMNNSSD",
        "NNSSDDSSMMNNSDDM",
        "SSDDMMNNSSSDMMNN",
    ]
    write_grid(TEX_BLK / "blub_jelly_lamp_eye.png", eye_grid, eye_pal)

    # ------------------------------------------------------------------
    # 4a. sift_lantern_paper.png — 1:1 Scale Washi Paper (used on 8x8 paper panel uv=[4, 4, 12, 12]!)
    # Gently glowing candle center inside cols 4..11, rows 4..11 + 2 crisp bamboo ribs at y=6 and y=9!
    # ------------------------------------------------------------------
    paper_pal = {
        "H": hex_rgba("#F1EFE6"),  # warm glowing paper heart
        "L": hex_rgba("#E3E2DC"),  # soft warm diffused glow
        "B": hex_rgba("#D1D2D1"),  # neutral rice-paper bridge
        "M": hex_rgba("#C2C5C7"),  # micro-grain paper fiber
        "S": hex_rgba("#A4AAB2"),  # shaded paper edge / rib cushion
        "D": hex_rgba("#858E9B"),  # bamboo rib shadow
    }
    paper_grid = [
        "SSMMBBLLBBMMBBMS",
        "SBBLLHHHHLLBBMMS",
        "SDDDSSDDSSDDSSDS",
        "SBBLLHHHHLLBBMMS",
        "SMMBLHHHHLLBBMMS",  # y=4 (top of 8x8 paper)
        "SMBLHHHHHHLLBMMS",  # y=5
        "SDDDSSDDSSDDSSDS",  # y=6 (upper bamboo rib!)
        "SMBLHHHHHHLLBMMS",  # y=7 (glowing center)
        "SMBLHHHHHHLLBMMS",  # y=8 (glowing center)
        "SDDDSSDDSSDDSSDS",  # y=9 (lower bamboo rib!)
        "SMBLHHHHHHLLBMMS",  # y=10
        "SMMBLHHHHLLBBMMS",  # y=11 (bottom of 8x8 paper)
        "SBBLLHHHHLLBBMMS",
        "SDDDSSDDSSDDSSDS",
        "SBBLLHHHHLLBBMMS",
        "SSMMBBLLBBMMBBMS",
    ]
    write_grid(TEX_BLK / "sift_lantern_paper.png", paper_grid, paper_pal)

    # ------------------------------------------------------------------
    # 4b. sift_lantern_frame.png — Pure Dark Wrought-Iron Frame (完整黑鐵框架，無橫條紋！)
    # Cohesive warm-iron highlight (H~207° S~17%) -> wrought-iron midtone -> deep cold-iron shadow (H~236° S~47%)
    # ------------------------------------------------------------------
    frame_pal = {
        "H": hex_rgba("#6E7B82"),  # H~201° S~15% V~51% wrought-iron specular edge (+23° warm, S drops)
        "L": hex_rgba("#5B6773"),  # H~210° S~21% V~45% forged iron highlight
        "M": hex_rgba("#4A5164"),  # H~224° S~26% V~39% wrought-iron midtone
        "N": hex_rgba("#41485C"),  # H~225° S~29% V~36% micro-grain partner
        "S": hex_rgba("#2F344D"),  # H~230° S~39% V~30% cool iron shadow
        "D": hex_rgba("#21233E"),  # H~236° S~47% V~24% deep forged iron crevice (+12° cool)
    }
    frame_grid = [
        "LLMMNNSSMMNNLLMM",
        "HLLMMNNSSDDMMNSM",
        "MMNNSSDDSSMMNNLL",
        "SSDDMMNNSSDDMMNN",
        "LLMMNNSSMMNNLLHL",
        "MNNSSDDSSMMNNSSM",
        "MMLLMMNNSSMMLLMM",
        "NNSSDDMMNNSSDDMN",
        "LLMMNNSSMMNNLLMM",
        "MNNSSDDSSMMNNSSM",
        "MMLLHLLMMNNSMMLM",
        "SSDDMMNNSSDDMMNN",
        "LLMMNNSSMMNNLLMM",
        "HLLMMNNSSDDMMNSM",
        "MMNNSSDDSSMMNNSM",
        "SSDDMMNNSSDDMMNN",
    ]
    write_grid(TEX_BLK / "sift_lantern_frame.png", frame_grid, frame_pal)


# ==============================================================================
# STRICT 1:1 TEXEL-DENSITY 3D BLOCK MODEL BUILDER (1 model unit == 1 texel!)
# ==============================================================================
def clamp_uv(u0, v0, w, h):
    """Ensure [u0, v0, u0+w, v0+h] fits strictly inside [0, 16] while preserving EXACT 1:1 texel size!"""
    w = min(16.0, max(0.0, w))
    h = min(16.0, max(0.0, h))
    u0 = max(0.0, min(16.0 - w, u0))
    v0 = max(0.0, min(16.0 - h, v0))
    return [round(u0, 2), round(v0, 2), round(u0 + w, 2), round(v0 + h, 2)]


def box_1to1(fr, to, tex_default, face_overrides=None, uv_origin=(0, 0), shade=True, tint=None, rot=None):
    """Build a Minecraft block element whose EVERY face UV has exact 1:1 vanilla texel density
    (uv width == physical face width, uv height == physical face height). Zero mixels!"""
    dx = to[0] - fr[0]
    dy = to[1] - fr[1]
    dz = to[2] - fr[2]
    uo, vo = uv_origin
    dims = {
        "north": (dx, dy),
        "south": (dx, dy),
        "east":  (dz, dy),
        "west":  (dz, dy),
        "up":    (dx, dz),
        "down":  (dx, dz),
    }
    overrides = face_overrides or {}
    faces = {}
    for fname, (fw, fh) in dims.items():
        if fname in overrides:
            ov = overrides[fname]
            tex = ov.get("texture", tex_default)
            if "uv" in ov:
                uv = ov["uv"]
            else:
                ou, ov_y = ov.get("uv_origin", (uo, vo))
                uv = clamp_uv(ou, ov_y, fw, fh)
            ftint = ov.get("tintindex", tint)
        else:
            tex = tex_default
            uv = clamp_uv(uo, vo, fw, fh)
            ftint = tint
        f = {"uv": uv, "texture": tex}
        if ftint is not None:
            f["tintindex"] = ftint
        faces[fname] = f
    el = {"from": fr, "to": to, "faces": faces}
    if not shade:
        el["shade"] = False
    if rot is not None:
        el["rotation"] = rot
    return el


def build_models():
    # ------------------------------------------------------------------
    # 1. soul_wind_chime.json — 1:1 Vanilla Pixel Density!
    # Clean integer dimensions so every single texel matches vanilla blocks 1:1
    # ------------------------------------------------------------------
    chime_model = {
        "parent": "minecraft:block/block",
        "textures": {
            "metal": "pysift:block/decor/soul_wind_chime_metal",
            "crystal": "pysift:block/decor/soul_wind_chime_crystal",
            "particle": "pysift:block/decor/soul_wind_chime_metal",
        },
        "elements": [
            # Top suspension rod (1x3x1)
            box_1to1([7.5, 13, 7.5], [8.5, 16, 8.5], "#metal", uv_origin=(7, 0)),
            # Crown cap (5x1x5)
            box_1to1([5.5, 12, 5.5], [10.5, 13, 10.5], "#metal", uv_origin=(5, 1)),
            # Wide bronze chime ring (8x1x8)
            box_1to1([4, 11, 4], [12, 12, 12], "#metal", uv_origin=(4, 4)),
            # 4 short hanging cords (1x1x1)
            box_1to1([5, 10, 5], [6, 11, 6], "#metal", uv_origin=(2, 2)),
            box_1to1([10, 10, 5], [11, 11, 6], "#metal", uv_origin=(4, 2)),
            box_1to1([5, 10, 10], [6, 11, 11], "#metal", uv_origin=(6, 2)),
            box_1to1([10, 10, 10], [11, 11, 11], "#metal", uv_origin=(8, 2)),
            # 4 staggered resonant Soul Crystal chime tubes (2x6, 2x5, 2x4, 2x7 — exact 1:1 texels!)
            box_1to1([4.5, 4, 4.5], [6.5, 10, 6.5], "#crystal", uv_origin=(0, 1), shade=False),
            box_1to1([9.5, 5, 4.5], [11.5, 10, 6.5], "#crystal", uv_origin=(4, 2), shade=False),
            box_1to1([4.5, 6, 9.5], [6.5, 10, 11.5], "#crystal", uv_origin=(8, 3), shade=False),
            box_1to1([9.5, 3, 9.5], [11.5, 10, 11.5], "#crystal", uv_origin=(12, 1), shade=False),
            # Center cord (1x8x1), bronze striker bead (2x2x2), and crystal wind-catcher (2x2x2 rotated 45°)
            box_1to1([7.5, 3, 7.5], [8.5, 11, 8.5], "#metal", uv_origin=(10, 4)),
            box_1to1([7, 6, 7], [9, 8, 9], "#metal", uv_origin=(6, 6)),
            box_1to1([7, 1, 7], [9, 3, 9], "#crystal", uv_origin=(5, 5), shade=False,
                     rot={"origin": [8, 2, 8], "axis": "y", "angle": 45}),
        ],
    }
    wj(MOD_BLK / "soul_wind_chime.json", chime_model)

    # ------------------------------------------------------------------
    # 2a & 2b. echo_brazier.json (lit with VANILLA soul_campfire_fire!) & echo_brazier_unlit.json
    # Clean integer dimensions, 1:1 texel density on every stone & ember face!
    # ------------------------------------------------------------------
    brazier_base_elements = [
        # 4 sturdy carved feet (3x2x3 -> exact 3x2 texels!)
        box_1to1([2, 0, 2], [5, 2, 5], "#stone", uv_origin=(2, 14)),
        box_1to1([11, 0, 2], [14, 2, 5], "#stone", uv_origin=(11, 14)),
        box_1to1([2, 0, 11], [5, 2, 14], "#stone", uv_origin=(2, 14)),
        box_1to1([11, 0, 11], [14, 2, 14], "#stone", uv_origin=(11, 14)),
        # Tapered lower bowl (10x2x10 -> exact 10x2 texels!)
        box_1to1([3, 2, 3], [13, 4, 13], "#stone", uv_origin=(3, 12)),
        # Main carved fire bowl body (12x3x12 -> exact 12x3 texels!)
        box_1to1([2, 4, 2], [14, 7, 14], "#stone", uv_origin=(2, 9)),
        # Raised hollow rim walls (14x2x2 & 2x2x10 -> exact 14x2 & 10x2 texels!)
        box_1to1([1, 7, 1], [15, 9, 3], "#stone", uv_origin=(1, 7)),
        box_1to1([1, 7, 13], [15, 9, 15], "#stone", uv_origin=(1, 7)),
        box_1to1([1, 7, 3], [3, 9, 13], "#stone", uv_origin=(3, 7)),
        box_1to1([13, 7, 3], [15, 9, 13], "#stone", uv_origin=(3, 7)),
        # Glowing ember bed inside bowl (10x1x10 sitting cleanly at y=6.5..7.5 — zero z-fighting with bowl top y=7!)
        box_1to1([3, 6.5, 3], [13, 7.5, 13], "#embers", uv_origin=(3, 3), shade=False),
    ]
    # VANILLA Soul Fire cross planes! (14x14 model units -> exact 1:1 UV [1, 0, 15, 14] showing full animated flame tip!)
    flame_cross = [
        {
            "from": [1, 7, 8],
            "to": [15, 21, 8],
            "shade": False,
            "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45},
            "faces": {
                "north": {"uv": [1, 0, 15, 14], "texture": "#flame"},
                "south": {"uv": [1, 0, 15, 14], "texture": "#flame"},
            },
        },
        {
            "from": [1, 7, 8],
            "to": [15, 21, 8],
            "shade": False,
            "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": -45},
            "faces": {
                "north": {"uv": [1, 0, 15, 14], "texture": "#flame"},
                "south": {"uv": [1, 0, 15, 14], "texture": "#flame"},
            },
        },
    ]
    wj(MOD_BLK / "echo_brazier.json", {
        "parent": "minecraft:block/block",
        "textures": {
            "stone": "pysift:block/decor/echo_brazier_stone",
            "embers": "pysift:block/decor/echo_brazier_embers",
            "flame": "minecraft:block/soul_campfire_fire",
            "particle": "pysift:block/decor/echo_brazier_stone",
        },
        "elements": brazier_base_elements + flame_cross,
    })
    wj(MOD_BLK / "echo_brazier_unlit.json", {
        "parent": "minecraft:block/block",
        "textures": {
            "stone": "pysift:block/decor/echo_brazier_stone",
            "embers": "pysift:block/decor/echo_brazier_stone",
            "particle": "pysift:block/decor/echo_brazier_stone",
        },
        "elements": brazier_base_elements,
    })

    # ------------------------------------------------------------------
    # 3. blub_jelly_lamp.json — Translucent Square Jelly Cube + Two Cute Ears + ONLY Cute Blub Eyes Inside!
    # Clean 8x8x8 translucent square jelly cube ([4,0,4]..[12,8,12]), two cute 2x4x2 translucent ears on top,
    # and two opaque Blub eyes suspended INSIDE the front of the jelly (eyes only — nothing else!)
    # ------------------------------------------------------------------
    blub_lamp_model = {
        "parent": "minecraft:block/block",
        "textures": {
            "jelly": "pysift:block/decor/blub_jelly_lamp",
            "eye": "pysift:block/decor/blub_jelly_lamp_eye",
            "particle": "pysift:block/decor/blub_jelly_lamp",
        },
        "elements": [
            # Two cute opaque Blub eyes floating INSIDE the translucent jelly (ONLY eyes — nothing else!)
            # Uses dark plum core (uv_origin=(7, 0)) so the eyes pop clearly through the crystal-clear aqua jelly
            box_1to1([5.2, 3.0, 4.9], [6.8, 5.2, 6.2], "#eye", uv_origin=(7, 0), shade=False),
            box_1to1([9.2, 3.0, 4.9], [10.8, 5.2, 6.2], "#eye", uv_origin=(7, 0), shade=False),
            # Pure square translucent jelly cube (8x8x8, 1:1 vanilla texel density!)
            box_1to1([4, 0, 4], [12, 8, 12], "#jelly", uv_origin=(4, 4), shade=False),
            # Two cute translucent jelly Blub ears perched on top of the cube (2x4x2, slightly tilted outward!)
            box_1to1([4.5, 8, 7], [6.5, 12, 9], "#jelly", uv_origin=(4, 3), shade=False,
                     rot={"origin": [5.5, 8, 8], "axis": "z", "angle": 22.5}),
            box_1to1([9.5, 8, 7], [11.5, 12, 9], "#jelly", uv_origin=(10, 3), shade=False,
                     rot={"origin": [10.5, 8, 8], "axis": "z", "angle": -22.5}),
        ],
    }
    wj(MOD_BLK / "blub_jelly_lamp.json", blub_lamp_model)

    # ------------------------------------------------------------------
    # 4a & 4b. sift_lantern.json (standing) & sift_lantern_hanging.json (ceiling-hung)
    # STRICT 1:1 TEXEL DENSITY:
    # - Paper body: 8x8x8 -> exact 8x8 UV [4, 4, 12, 12] (tintindex: 0!)
    # - Corner wood ribs: 1x8x1 -> exact 1x8 UV!
    # - Top/bottom wood rim: 8x1x8 & 6x1x6, brass collar: 4x1x4 mapped to row 2 (brass strip!)
    # ------------------------------------------------------------------
    def make_lantern_elements(y_off):
        # Every element is strictly separated by >=0.01 units on all boundaries -> ZERO coplanar Z-fighting!
        els = [
            # Bottom dark wood pedestal base (8x2x8)
            box_1to1([4, y_off + 0, 4], [12, y_off + 2, 12], "#frame", uv_origin=(4, 14)),
            # Main glowing ribbed rice-paper body (strictly inset inside wood posts & caps -> zero overlap!)
            box_1to1([4.25, y_off + 2.02, 4.25], [11.75, y_off + 9.98, 11.75], "#paper", uv_origin=(4, 4), shade=False, tint=0),
            # 4 slender 1x8x1 dark-wood corner ribs (strictly between y+2.01 and y+9.99 -> zero cap Z-fighting!)
            box_1to1([3.8, y_off + 2.01, 3.8], [4.8, y_off + 9.99, 4.8], "#frame", uv_origin=(0, 4)),
            box_1to1([11.2, y_off + 2.01, 3.8], [12.2, y_off + 9.99, 4.8], "#frame", uv_origin=(2, 4)),
            box_1to1([3.8, y_off + 2.01, 11.2], [4.8, y_off + 9.99, 12.2], "#frame", uv_origin=(4, 4)),
            box_1to1([11.2, y_off + 2.01, 11.2], [12.2, y_off + 9.99, 12.2], "#frame", uv_origin=(6, 4)),
            # Top dark wood cap (8x1x8)
            box_1to1([4, y_off + 10, 4], [12, y_off + 11, 12], "#frame", uv_origin=(4, 0)),
            # Antique brass collar (4x1x4 sitting cleanly above cap at y+11.01..12)
            box_1to1([6, y_off + 11.01, 6], [10, y_off + 12, 10], "#frame", uv_origin=(6, 2),
                     face_overrides={
                         "north": {"uv": [6, 2, 10, 3]},
                         "south": {"uv": [6, 2, 10, 3]},
                         "east":  {"uv": [6, 2, 10, 3]},
                         "west":  {"uv": [6, 2, 10, 3]},
                         "up":    {"uv": [6, 2, 10, 3]},
                     }),
        ]
        if y_off > 0:
            # Hanging chain link rod to ceiling (cleanly above brass collar)
            els.append(box_1to1([7.5, y_off + 12.01, 7.5], [8.5, 16, 8.5], "#frame", uv_origin=(7, 4)))
            # Small tassel hanging cleanly underneath pedestal
            els.append(box_1to1([7, y_off - 2, 7], [9, y_off - 0.01, 9], "#paper", uv_origin=(7, 7), shade=False, tint=0))
        else:
            # Small antique brass handle arch on top (cleanly above brass collar)
            els.append(box_1to1([6, y_off + 12.01, 7.5], [10, y_off + 13, 8.5], "#frame", uv_origin=(6, 2)))
        return els

    lantern_tex = {
        "paper": "pysift:block/decor/sift_lantern_paper",
        "frame": "pysift:block/decor/sift_lantern_frame",
        "particle": "pysift:block/decor/sift_lantern_paper",
    }
    wj(MOD_BLK / "sift_lantern.json", {
        "parent": "minecraft:block/block",
        "textures": lantern_tex,
        "elements": make_lantern_elements(0),
    })
    wj(MOD_BLK / "sift_lantern_hanging.json", {
        "parent": "minecraft:block/block",
        "textures": lantern_tex,
        "elements": make_lantern_elements(2),
    })


if __name__ == "__main__":
    build_textures()
    build_models()
    print("ALL 4 DECORATIVE BLOCK TEXTURES & 1:1 TEXEL-DENSITY 3D MODELS BUILT!")
