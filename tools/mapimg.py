"""Composites every GameMapScene room sprite (tinted with its area colour, as in game) into web/img/map.webp,
and writes the map bounds and zone labels (Map Zones localisation keys) to web/data/map.json."""
import os, json
from PIL import Image, ImageChops
from common import *

OUT = os.path.join(os.path.dirname(__file__), "..", "web")
S = 64  # pixels per map unit
SP = AA + "atlases_assets_assets/sprites/"
env = load(AA + "maps_assets_all.bundle", *[SP + x for x in os.listdir(SP)])
tr, gos, srs, gms, labels = {}, {}, {}, set(), []
for o in env.objects:
    t = o.type.name
    if t in ("Transform", "RectTransform"): tr[o.path_id] = o.read(check_read=False)
    elif t == "GameObject": gos[o.path_id] = o.read(check_read=False)
    elif t == "SpriteRenderer": d = o.read(check_read=False); srs[d.m_GameObject.path_id] = d
    elif t == "MonoBehaviour":
        c = cls(o)
        if c == "GameMapScene": gms.add(o.read(check_read=False).m_GameObject.path_id)
        elif c == "SetTextMeshProGameText": labels.append(o.read_typetree())
g2t = {t.m_GameObject.path_id: p for p, t in tr.items()}


def chain(g):
    out, t = [], g2t[g]
    while t in tr: out.append(t); t = tr[t].m_Father.path_id
    return out[::-1]


def world(g):
    x = y = 0.0; sx = sy = 1.0
    for t in map(tr.get, chain(g)):
        x += t.m_LocalPosition.x * sx; y += t.m_LocalPosition.y * sy; sx *= t.m_LocalScale.x; sy *= t.m_LocalScale.y
    return x, y, sx, sy


def names(g): return [gos[tr[t].m_GameObject.path_id].m_Name for t in chain(g)]


parts, missing = [], set()
for g in gms:
    sr = srs.get(g)
    if names(g)[0] != "Game_Map_Hornet" or not sr or not sr.m_Sprite.path_id: continue
    try: sp = sr.m_Sprite.read()
    except FileNotFoundError as e: missing.add(str(e).split()[1]); continue
    x, y, sx, sy = world(g)
    w, h = sp.m_Rect.width / sp.m_PixelsToUnits * abs(sx), sp.m_Rect.height / sp.m_PixelsToUnits * abs(sy)
    if w < 0.05: continue
    parts.append((x - sp.m_Pivot.x * w, y - sp.m_Pivot.y * h, w, h, sp, sr.m_Color, sx < 0, sy < 0))
x0 = min(p[0] for p in parts); y0 = min(p[1] for p in parts)
x1 = max(p[0] + p[2] for p in parts); y1 = max(p[1] + p[3] for p in parts)
canvas = Image.new("RGBA", (round((x1 - x0) * S), round((y1 - y0) * S)))
for x, y, w, h, sp, c, fx, fy in parts:
    try: crop = sp.image.convert("RGBA")
    except FileNotFoundError as e: missing.add(str(e).split()[1]); continue
    # Unity trims transparent borders when packing: put the trimmed pixels back at their offset inside the full sprite rect.
    r, off = sp.m_Rect, sp.m_RD.textureRectOffset
    im = Image.new("RGBA", (round(r.width), round(r.height)))
    im.paste(crop, (round(off.x), round(r.height - off.y - crop.height)))
    im = im.resize((max(1, round(w * S)), max(1, round(h * S))), Image.LANCZOS)
    if fx: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if fy: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    tint = Image.new("RGBA", im.size, tuple(round(v * 255) for v in (c.r, c.g, c.b, c.a)))
    canvas.alpha_composite(ImageChops.multiply(im, tint), (round((x - x0) * S), round((y1 - y - h) * S)))
canvas.save(os.path.join(OUT, "img", "map.webp"), quality=90, method=6)

# Zone labels drawn on the map itself (not the "next area" arrows): Game_Map_Hornet/<Area>/Area Name*
lab = []
for d in labels:
    g = d["m_GameObject"]["m_PathID"]
    if g not in g2t: continue
    n = names(g)
    if n[0] == "Game_Map_Hornet" and n[-1].startswith("Area Name") and "Next Area" not in "/".join(n):
        x, y, _, _ = world(g)
        lab.append({"key": d["text"]["Key"], "area": n[1], "sub": n[-1].startswith("Area Name Sub"), "x": round(x, 3), "y": round(y, 3)})
mj = os.path.join(OUT, "data", "map.json")
# keep the areaKey that i18n.py adds, so re-running only this script does not break the web's zone names
old = json.load(open(mj)) if os.path.exists(mj) else {}
json.dump({"bounds": [round(x0, 3), round(y0, 3), round(x1 - x0, 3), round(y1 - y0, 3)], "labels": lab, **({"areaKey": old["areaKey"]} if "areaKey" in old else {})},
          open(mj, "w"), separators=(",", ":"))
print("missing", missing); print(len(parts), "room sprites", canvas.size, len(lab), "labels")
