"""Game localisation (all languages) -> web/data/i18n/<LANG>.json, and name keys + icon files for the web's items and shops.
Run after build_data.py, shops.py, icons.py and mapimg.py:  python i18n.py <raw dir with icons.json>"""
import base64, json, os, re, sys, html
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import UnityPy
from common import G

RAW = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "web", "data")
ICONS = set(f[:-4] for f in os.listdir(os.path.join(HERE, "..", "web", "img", "icons")))
KEY = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"  # the game's localisation files are AES-ECB encrypted with this key

loc = {}
for o in UnityPy.load(G + "Hollow Knight Silksong_Data/resources.assets").objects:
    if o.type.name != "TextAsset": continue
    d = o.read()
    m = re.match(r"^(ZH_TW|[A-Z]{2})_(.+)$", d.m_Name)
    if not m: continue
    c = Cipher(algorithms.AES(KEY), modes.ECB()).decryptor()
    raw = c.update(base64.b64decode(d.m_Script)) + c.finalize()
    raw = raw[:-raw[-1]].decode("utf-8")  # PKCS7 padding
    loc.setdefault(m.group(1), {})[m.group(2)] = {k: re.sub(r"\s*<br>\s*", " ", html.unescape(v)).strip()
                                                  for k, v in re.findall(r'<entry name="([^"]+)">(.*?)</entry>', raw, re.S)}
ui = json.load(open(os.path.join(HERE, "ui.json"), encoding="utf-8"))
assert set(ui) <= set(loc), set(ui) - set(loc)

icons = json.load(open(os.path.join(RAW, "icons.json")))
items = json.load(open(os.path.join(D, "items.json"), encoding="utf-8"))
shops = json.load(open(os.path.join(D, "shops.json"), encoding="utf-8"))
gmap = json.load(open(os.path.join(D, "map.json")))
ABIL = {"hasNeedleThrow": "UI/INV_NAME_SKILL_THROW", "hasDash": "UI/INV_NAME_SKILL_SPRINT", "hasThreadSphere": "UI/INV_NAME_SKILL_SPHERE",
        "hasWalljump": "UI/INV_NAME_WALLJUMP", "hasSilkCharge": "UI/INV_NAME_SKILL_SILKDASH", "hasHarpoonDash": "UI/INV_NAME_SKILL_HARPOON",
        "hasSuperJump": "UI/INV_NAME_SKILL_ASCENT", "hasNeedolin": "UI/INV_NAME_SKILL_NEEDOLIN", "hasBrolly": "UI/INV_NAME_DRESS_BROLLY",
        "hasDoubleJump": "UI/INV_NAME_DRESS_DJ", "hasSilkBossNeedle": "UI/INV_NAME_SKILL_SILKBOSS_NEEDLE"}
CAT_NAME = {"bench": "UI/KEY_BENCH", "bellway": "UI/KEY_BELLWAY", "mapper": "Titles/MAPPER_MAIN", "mask": "UI/INV_NAME_HEART_PIECE_1",
            "spool": "UI/INV_NAME_SPOOL_PIECE_HALF", "silkheart": "Prompts/MEMORY_MSG_TITLE_SILKHEART"}
CAT_ONE = {"rosary": "one.rosary", "craftmetal": "one.craft", "flea": "one.flea", "crest": "one.crest", "ability": "one.ability"}
CAT_IMG = {"bench": "pin_bench", "bellway": "pin_bench_bell", "flea": "pin_flea", "rosary": "Rosary_Set_Small", "craftmetal": "Tool Metal",
           "mapper": "Abyss Map", "mask": "Heart Piece", "spool": "Silk Spool"}
VENDOR = {"Arquitecto": "ARCHITECT", "Bellhart (mobiliario)": "BELLHART", "Forja": "FORGEDAUGHTER", "Frey": "BELLHART_SHOPKEEP", "Grindle": "GRINDLE",
          "Jubilana": "CITY_MERCHANT", "Mercader de la Senda del Cazador": "ANT_MERCHANT", "Mort": "PILGRIM_REST_SHOP", "Pebb": "BB_SHOPKEEP",
          "Shakra": "MAPPER"}  # Titles sheet: <KEY>_SUPER + _MAIN + _SUB
for i in items:
    i["nk"] = ((icons.get(i["icon"]) or {}).get("name") or ABIL.get(i["pd"]) or ("Journal/NAME_GIANT_FLEA" if i["pd"] == "uncagedGiantFlea" else None)
               or CAT_NAME.get(i["cat"]) or "ui:" + CAT_ONE.get(i["cat"], "cat." + i["cat"]))
    i["img"] = i["icon"] if i["icon"] in ICONS else CAT_IMG.get(i["cat"])
for s in shops:
    s["nk"] = (icons.get(s["shopItem"]) or {}).get("name") or (icons.get(s["item"]) or {}).get("name")
    s["img"] = next((n for n in (s["item"], s["shopItem"]) if n in ICONS), None)
# zone of each map folder: its main on-map label (a sub-label if it has none)
area_key = {"Dust Maze": "DUST_MAZE", "Bonetown": "BONETOWN"}
for sub in (False, True):
    for l in gmap["labels"]:
        if l["sub"] == sub: area_key.setdefault(l["area"], l["key"])
gmap["areaKey"] = area_key

keys = {i["nk"] for i in items} | {s["nk"] for s in shops if s["nk"]}
os.makedirs(os.path.join(D, "i18n"), exist_ok=True)
for lang, u in ui.items():
    L = loc[lang]; get = lambda k: L.get(k.split("/")[0], {}).get(k.split("/")[1])
    u = dict(u, **{"cat.mapper": get("Titles/MAPPER_MAIN"), "cat.bellway": get("UI/KEY_BELLWAY")})
    vendors = {v: " ".join(filter(None, (get(f"Titles/{k}_{p}") for p in ("SUPER", "MAIN", "SUB")))) for v, k in VENDOR.items()}
    names = {k: get(k) for k in keys if not k.startswith("ui:") and get(k)}
    json.dump({"ui": u, "names": names, "abil": {b: get(k) for b, k in ABIL.items()}, "vendors": vendors, "zones": L["Map Zones"]}, open(os.path.join(D, "i18n", lang + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
json.dump(items, open(os.path.join(D, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(shops, open(os.path.join(D, "shops.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(gmap, open(os.path.join(D, "map.json"), "w"), separators=(",", ":"))
miss = sorted({k for k in keys if not k.startswith("ui:") and not loc["EN"].get(k.split("/")[0], {}).get(k.split("/")[1])})
print(len(ui), "languages;", sum(1 for i in items if i["img"]), "/", len(items), "items with icon; keys missing in EN:", miss)
