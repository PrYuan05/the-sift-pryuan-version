"""Render crisp 3D isometric previews of the 4 new Sift decorative block models (JSON block elements)
for visual QA before wiring Java blocks & worldgen structures.
Outputs a compressed tablet-safe JPEG (< 150 KB) into the artifact directory.
"""
import glob
import io
import json
import math
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/pysift"
MOD_DIR = ASSETS / "models/block/decor"
OUT_PATH = Path(r"C:\Users\hoeyl\.gemini\antigravity\brain\1c27bf23-f9ee-42d8-a5df-d15ed456cc09\decor_blocks_3d_preview.jpg")

_VANILLA_JAR = None


def load_tex_image(tex_ref: str, textures: dict[str, str]) -> Image.Image:
    global _VANILLA_JAR
    while tex_ref.startswith("#"):
        tex_ref = textures[tex_ref[1:]]
    ns, rel = tex_ref.split(":", 1) if ":" in tex_ref else ("minecraft", tex_ref)
    if ns == "pysift":
        img = Image.open(ASSETS / "textures" / f"{rel}.png").convert("RGBA")
    else:
        if _VANILLA_JAR is None:
            jars = sorted(glob.glob(str(ROOT / ".gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/26.3/minecraft-clientOnly-*-26.3.jar")))
            _VANILLA_JAR = zipfile.ZipFile(jars[0])
        raw = _VANILLA_JAR.read(f"assets/minecraft/textures/{rel}.png")
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
    # If animated strip (height > width), crop first 16x16 frame
    if img.height > img.width:
        img = img.crop((0, 0, img.width, img.width))
    return img


def rot_pt(p, origin, axis, deg):
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    x, y, z = p[0] - origin[0], p[1] - origin[1], p[2] - origin[2]
    if axis == "x":
        ny, nz = y * c - z * s, y * s + z * c
        nx = x
    elif axis == "y":
        nx, nz = x * c + z * s, -x * s + z * c
        ny = y
    else:
        nx, ny = x * c - y * s, x * s + y * c
        nz = z
    return (nx + origin[0], ny + origin[1], nz + origin[2])


def project(p, yaw_deg=34.0, pitch_deg=24.0, scale=11.0, cx=120, cy=148):
    # Shift center of 16x16x16 block to (8, 8, 8)
    x, y, z = p[0] - 8.0, p[1] - 8.0, p[2] - 8.0
    yr = math.radians(yaw_deg)
    pr = math.radians(pitch_deg)
    # Yaw around Y
    x1 = x * math.cos(yr) + z * math.sin(yr)
    z1 = -x * math.sin(yr) + z * math.cos(yr)
    y1 = y
    # Pitch around X
    y2 = y1 * math.cos(pr) - z1 * math.sin(pr)
    z2 = y1 * math.sin(pr) + z1 * math.cos(pr)
    return (cx + x1 * scale, cy - y2 * scale, z2)


def render_model(model_path: Path, size=(240, 240), tint_rgb=None, yaw=34.0, pitch=24.0):
    doc = json.loads(model_path.read_text(encoding="utf-8"))
    tex_map = doc.get("textures", {})
    loaded = {}

    def get_img(ref):
        if ref not in loaded:
            loaded[ref] = load_tex_image(ref, tex_map)
        return loaded[ref]

    # Collect textured quads (subdivided into per-pixel micro-quads or UV-sampled triangles via z-buffer!)
    W, H = size
    buf = Image.new("RGBA", (W, H), (28, 34, 46, 255))
    px = buf.load()
    zbuf = [[-1e9] * W for _ in range(H)]

    # Soft studio radial vignette background
    for y in range(H):
        for x in range(W):
            dx = (x - W * 0.5) / (W * 0.65)
            dy = (y - H * 0.52) / (H * 0.65)
            d = min(1.0, math.hypot(dx, dy))
            r = int(42 - 16 * d)
            g = int(50 - 18 * d)
            b = int(66 - 20 * d)
            px[x, y] = (r, g, b, 255)

    # Light direction in world space (top-left-front)
    lx, ly, lz = -0.45, 0.80, -0.40
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    # Collect opaque & translucent quads so translucent jelly renders cleanly over interior eyes!
    opaque_quads = []
    trans_quads = []

    def draw_quad(pts3, uv, tex_img, shade, apply_tint, translucent=False):
        # Compute normal
        ax, ay, az = pts3[1][0] - pts3[0][0], pts3[1][1] - pts3[0][1], pts3[1][2] - pts3[0][2]
        bx, by, bz = pts3[3][0] - pts3[0][0], pts3[3][1] - pts3[0][1], pts3[3][2] - pts3[0][2]
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        if nl < 1e-6:
            return
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if shade:
            dot = max(0.0, nx * lx + ny * ly + nz * lz)
            lit = 0.62 + 0.42 * dot
        else:
            # Slight directional variation on unshaded cubes so translucent cube edges remain crisp
            dot = max(0.0, nx * lx + ny * ly + nz * lz)
            lit = 0.88 + 0.18 * dot

        proj = [project(p, yaw_deg=yaw, pitch_deg=pitch, scale=10.5, cx=W * 0.5, cy=H * 0.56) for p in pts3]
        u0, v0, u1, v1 = uv
        tw, th = tex_img.size
        tpx = tex_img.load()

        # Rasterize 2 triangles: (0,1,2) and (0,2,3)
        tris = [
            ((proj[0], (u0, v0)), (proj[1], (u1, v0)), (proj[2], (u1, v1))),
            ((proj[0], (u0, v0)), (proj[2], (u1, v1)), (proj[3], (u0, v1))),
        ]
        for (p0, t0), (p1, t1), (p2, t2) in tris:
            minx = max(0, int(math.floor(min(p0[0], p1[0], p2[0]))))
            maxx = min(W - 1, int(math.ceil(max(p0[0], p1[0], p2[0]))))
            miny = max(0, int(math.floor(min(p0[1], p1[1], p2[1]))))
            maxy = min(H - 1, int(math.ceil(max(p0[1], p1[1], p2[1]))))
            denom = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
            if abs(denom) < 1e-6:
                continue
            for py_i in range(miny, maxy + 1):
                for px_i in range(minx, maxx + 1):
                    w0 = ((p1[1] - p2[1]) * (px_i + 0.5 - p2[0]) + (p2[0] - p1[0]) * (py_i + 0.5 - p2[1])) / denom
                    w1 = ((p2[1] - p0[1]) * (px_i + 0.5 - p2[0]) + (p0[0] - p2[0]) * (py_i + 0.5 - p2[1])) / denom
                    w2 = 1.0 - w0 - w1
                    if w0 >= -1e-4 and w1 >= -1e-4 and w2 >= -1e-4:
                        z = w0 * p0[2] + w1 * p1[2] + w2 * p2[2]
                        if z <= zbuf[py_i][px_i]:
                            continue
                        uu = w0 * t0[0] + w1 * t1[0] + w2 * t2[0]
                        vv = w0 * t0[1] + w1 * t1[1] + w2 * t2[1]
                        tx = max(0, min(tw - 1, int(uu / 16.0 * tw)))
                        ty = max(0, min(th - 1, int(vv / 16.0 * th)))
                        r, g, b, a = tpx[tx, ty]
                        if a < 16:
                            continue
                        if apply_tint and tint_rgb is not None:
                            tr, tg, tb = (tint_rgb >> 16) & 255, (tint_rgb >> 8) & 255, tint_rgb & 255
                            r = int(r * tr / 255)
                            g = int(g * tg / 255)
                            b = int(b * tb / 255)
                        r = max(0, min(255, int(r * lit)))
                        g = max(0, min(255, int(g * lit)))
                        b = max(0, min(255, int(b * lit)))
                        if translucent and a < 250:
                            br, bg, bb, _ = px[px_i, py_i]
                            af = a / 255.0
                            px[px_i, py_i] = (
                                int(r * af + br * (1.0 - af)),
                                int(g * af + bg * (1.0 - af)),
                                int(b * af + bb * (1.0 - af)),
                                255,
                            )
                        else:
                            zbuf[py_i][px_i] = z
                            px[px_i, py_i] = (r, g, b, 255)

    for el in doc.get("elements", []):
        x0, y0, z0 = el["from"]
        x1, y1, z1 = el["to"]
        shade = el.get("shade", True)
        rot = el.get("rotation")

        def xform(pts):
            if not rot:
                return pts
            return [rot_pt(p, rot["origin"], rot["axis"], rot["angle"]) for p in pts]

        # Minecraft coords: North = -Z, South = +Z, West = -X, East = +X, Up = +Y, Down = -Y
        face_verts = {
            "north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
            "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
            "west":  [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
            "east":  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
            "up":    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
            "down":  [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
        }
        for fname, fdef in el.get("faces", {}).items():
            pts = xform(face_verts[fname])
            uv = fdef.get("uv", [0, 0, 16, 16])
            timg = get_img(fdef["texture"])
            apply_tint = fdef.get("tintindex") == 0
            # Check if texture has semi-transparency (16 < alpha < 250)
            alphas = [c[3] for c in timg.getdata()]
            is_trans = any(16 < a < 250 for a in alphas)
            avg_z = sum(project(p, yaw_deg=yaw, pitch_deg=pitch, scale=10.5, cx=W * 0.5, cy=H * 0.56)[2] for p in pts) / 4.0
            if is_trans:
                trans_quads.append((avg_z, pts, uv, timg, shade, apply_tint))
            else:
                opaque_quads.append((pts, uv, timg, shade, apply_tint))

    for pts, uv, timg, shade, apply_tint in opaque_quads:
        draw_quad(pts, uv, timg, shade, apply_tint, translucent=False)
    # Painter's sort back-to-front for translucent quads!
    for _, pts, uv, timg, shade, apply_tint in sorted(trans_quads, key=lambda q: q[0]):
        draw_quad(pts, uv, timg, shade, apply_tint, translucent=True)

    return buf


def main():
    cards = [
        ("Soul Wind Chime", "soul_wind_chime.json", None, 34, 20),
        ("Echo Brazier (Lit)", "echo_brazier.json", None, 35, 26),
        ("Echo Brazier (Unlit)", "echo_brazier_unlit.json", None, 35, 26),
        ("Blub Jelly Lamp", "blub_jelly_lamp.json", None, 205, 22),
        ("Sift Lantern (Teal)", "sift_lantern.json", 0x2EB8A6, 35, 24),
        ("Sift Lantern (Coral Hanging)", "sift_lantern_hanging.json", 0xF08A6C, 35, 22),
        ("Sift Lantern (Lavender)", "sift_lantern.json", 0xB39DDB, 35, 24),
        ("Sift Lantern (Dusk Gold Hang)", "sift_lantern_hanging.json", 0xF2CF6B, 35, 22),
    ]
    cw, ch = 260, 270
    cols, rows = 4, 2
    sheet = Image.new("RGB", (cw * cols, ch * rows), (22, 26, 36))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
    except Exception:
        font = ImageFont.load_default()

    for idx, (label, fn, tint, yaw, pitch) in enumerate(cards):
        r, c = divmod(idx, cols)
        ox, oy = c * cw, r * ch
        img = render_model(MOD_DIR / fn, size=(cw - 12, ch - 36), tint_rgb=tint, yaw=yaw, pitch=pitch)
        sheet.paste(img.convert("RGB"), (ox + 6, oy + 6))
        draw.rectangle([ox + 6, oy + ch - 28, ox + cw - 6, oy + ch - 4], fill=(18, 22, 32))
        draw.text((ox + 12, oy + ch - 25), label, fill=(232, 240, 250), font=font)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PATH, "JPEG", quality=85, optimize=True)
    print(f"Saved 3D decor preview: {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
