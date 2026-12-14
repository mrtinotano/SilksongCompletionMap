"""Item icons -> web/img/icons/<name>.png, and the localisation key of each item's name -> icons.json (read by i18n.py)."""
import os, json, re
from UnityPy.classes import PPtr
from PIL import Image
from common import *

HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "web", "data")
IMG = os.path.join(HERE, "..", "web", "img", "icons")
items = json.load(open(os.path.join(D, "items.json"), encoding="utf-8"))
shops = json.load(open(os.path.join(D, "shops.json"), encoding="utf-8"))
quests = json.load(open(os.path.join(D, "quests.json"), encoding="utf-8"))
want = ({n for i in items if i["icon"] for n in i["icon"].split("|")} | {f[0] for i in items for f in i.get("fish", [])} | {s["item"] for s in shops} | {s["shopItem"] for s in shops}
        | {t["item"] for q in quests for t in q["targets"] if "item" in t} | {q["reward"]["item"] for q in quests if "item" in (q["reward"] or {})})
SP = AA + "atlases_assets_assets/sprites/"
env = load(AA + "dataassets_assets_assets/dataassets", *[SP + x for x in os.listdir(SP)], SP + "_atlases/inventory.spriteatlas.bundle",
           SP + "_atlases/prompts.spriteatlas.bundle")
ABIL_SPRITES = {"Inv_0029_spell_core_outer_icons_0000_1_" + k: v for k, v in
                {"sprint": "Ability Sprint", "wall_jump": "Ability Wall Jump", "harpoon_dash": "Ability Harpoon Dash", "super_jump": "Ability Super Jump"}.items()}
ABIL_SPRITES.update({"Inv_0029_spell_core_outer_icons_0000_1": "Ability Needolin", "I_spine_cloak_down": "Ability Faydown Cloak",
                     "I_spine_cloak": "Ability Drifters Cloak", "Hornet_Inv_pane_icons_0003_needle_sharpened": "Ability Needle Strike",
                     "Inv_0029_spell_core_outer_icons_eva_heal": "Melody Sylphsong", "deep_melody_prompts": "Melody Elegy",
                     "bellbeast_melody_prompts": "Melody Beastling Call", "melody_prompts_0000_architect": "Melody Architect",
                     "melody_prompts_0001_conductor": "Melody Conductor", "melody_prompts_0002_librarian": "Melody Librarian"})
ITEM = re.compile(r"^(ToolItem|Collectable|ToolCrest|PlayerDataCollectable|MateriumItem|ShopItem)")


def find(d, test):  # depth-first: first (key, value) for which test holds
    if isinstance(d, dict):
        for k, v in d.items():
            if test(k, v): return v
            r = find(v, test)
            if r is not None: return r
    elif isinstance(d, list):
        for v in d:
            r = find(v, test)
            if r is not None: return r
    return None


is_name = lambda k, v: isinstance(v, dict) and v.get("Key") and re.search(r"(?i)^(displayName|typeName|singleDisplayName|uiMsgName)$", k)
is_icon = lambda k, v: isinstance(v, dict) and v.get("m_PathID") and re.search(r"(?i)^(icon|inventorySprite|crestSprite|typeIcon|itemSprite)$", k)
objs, relic_types = {}, {}
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    c = cls(o)
    if not c or not ITEM.match(c): continue
    n = o.read(check_read=False).m_Name
    if c == "CollectableItemRelicType": relic_types[n] = o
    if n in want: objs.setdefault(n, (c, o))
os.makedirs(IMG, exist_ok=True)
out = {}
for n, (c, o) in sorted(objs.items()):
    d = o.read_typetree()
    if c == "CollectableRelic":  # relics carry no name/icon of their own: use their type ("R Bone Record" for "Bone Record ...")
        t = max((t for t in relic_types if n.startswith(t[2:])), key=len, default=None)
        if t: d = relic_types[t].read_typetree(); o = relic_types[t]
    k, ic = find(d, is_name), find(d, is_icon)
    if c == "ShopItem" and not ic and d["savedItem"]["m_PathID"]:  # a shop entry shows its item's icon
        si = PPtr(m_FileID=d["savedItem"]["m_FileID"], m_PathID=d["savedItem"]["m_PathID"], assetsfile=o.assets_file).deref()
        sd = si.read_typetree(); ic, o = find(sd, is_icon), si
        if sd["m_Name"] in want - set(objs):  # items found only through a shop (Heart Piece, Silk Spool)
            k2 = find(sd, is_name) or k; out[sd["m_Name"]] = {"cls": "via shop", "name": f'{k2["Sheet"]}/{k2["Key"]}'}
            if ic: PPtr(m_FileID=ic["m_FileID"], m_PathID=ic["m_PathID"], assetsfile=si.assets_file).read().image.save(os.path.join(IMG, sd["m_Name"] + ".png")); out[sd["m_Name"]]["icon"] = 1
    e = out[n] = {"cls": c, "name": f'{k["Sheet"]}/{k["Key"]}' if k else None}
    if ic:
        try:
            PPtr(m_FileID=ic["m_FileID"], m_PathID=ic["m_PathID"], assetsfile=o.assets_file).read().image.save(os.path.join(IMG, n + ".png"))
            e["icon"] = 1
        except Exception as ex: e["err"] = str(ex)[:60]
for o in env.objects:  # map pins for benches, bellway stations and fleas; movement ability icons
    if o.type.name != "Sprite": continue
    n = o.read(check_read=False).m_Name
    if n in ("pin_bench", "pin_bench_bell", "pin_flea") or n in ABIL_SPRITES:
        o.read().image.save(os.path.join(IMG, ABIL_SPRITES.get(n, n) + ".png"))
for f in os.listdir(IMG):  # markers are drawn small: 64 px is plenty
    im = Image.open(os.path.join(IMG, f)); im.thumbnail((64, 64)); im.save(os.path.join(IMG, f), optimize=True)
json.dump(out, open("icons.json", "w"), indent=0)
print(len(want), "wanted", len(out), "found; missing:", sorted(want - set(out)))
print("no icon:", {n: e.get("err") for n, e in out.items() if not e.get("icon")})
print("no name:", [n for n, e in out.items() if not e["name"]])
