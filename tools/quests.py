"""Every wish (side quest) -> web/data/quests.json: name, type, giver, description, objectives, reward (game localisation keys),
the save names of its steps, and the act from tools/wishes.json (whose tips i18n.py translates).
Run after build_data.py and before icons.py / i18n.py:  python quests.py <raw dir with asset_index.json>"""
import json, os, sys
from UnityPy.classes import PPtr
from common import *

RAW = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "web", "data")
idx = json.load(open(os.path.join(RAW, "asset_index.json")))
WISH = json.load(open(os.path.join(HERE, "wishes.json"), encoding="utf-8"))
items = json.load(open(os.path.join(D, "items.json"), encoding="utf-8"))

f = next(v[2] for v in idx.values() if v[1] == "Quest")
env = load(*[AA + d + "/" + f for d in os.listdir(AA) if os.path.isdir(AA + d) and os.path.exists(AA + d + "/" + f)])
key = lambda k: f"{k['Sheet']}/{k['Key']}" if k and k.get("Key") else None


def deref(o, p):  # a reference -> (class name, typetree), or (None, None)
    if not p or not p["m_PathID"]: return None, None
    try:
        r = PPtr(m_FileID=p["m_FileID"], m_PathID=p["m_PathID"], assetsfile=o.assets_file).deref()
        return cls(r), r.read_typetree()
    except Exception:
        return None, None


CURRENCY = {0: "UI/INV_NAME_COIN", 1: "UI/INV_NAME_SHARD"}  # QuestTargetCurrency.currencyType
quests = {}
for o in env.objects:
    if o.type.name != "MonoBehaviour" or cls(o) != "Quest": continue
    d = o.read_typetree()
    tg = []
    for t in d["targets"]:
        c, td = deref(o, t["Counter"])
        if c == "QuestTargetCurrency": tg.append({"nk": CURRENCY[td["currencyType"]], "n": t["Count"]})
        elif td and td.get("m_Name") and c and c.startswith(("Collectable", "DeliveryQuestItem")):
            tg.append({"item": td["m_Name"], "n": t["Count"]})
    _, typ = deref(o, d["questType"])
    _, rw = deref(o, d["rewardItem"])
    quests[d["m_Name"]] = {"id": d["m_Name"], "name": key(d["displayName"]), "giver": key(d["location"]), "type": key(typ["displayName"]) if typ else None,
                           "desc": key(d["inventoryDescription"]), "targets": tg,
                           "reward": {"item": rw["m_Name"], "n": d["rewardCount"]} if rw and rw.get("m_Name") != "Money Reward" else None}
# a wish and its "<name> Pre" step share one entry; WISH lists the wishes to show, by save name, in display order:
# "pre" = its first step when not "<name> Pre", "also" = later steps, "rk" = reward name key when the game gives no reward item
WISH.pop("_names")
out = []
for qid, w in WISH.items():
    q = dict(quests[qid])
    steps = [s for s in (w.get("pre", qid + " Pre"), qid, *w.get("also", [])) if s in quests]
    pre = quests.get(steps[0]) or {}
    q["giver"] = q["giver"] or pre.get("giver")
    q["reward"] = {"nk": w["rk"]} if "rk" in w else q["reward"] or next((quests[s]["reward"] for s in steps if quests[s]["reward"]), None)
    if q["type"] == "Quests/TYPE_COURIER_TITLE": q["targets"] = []  # a parcel's "count" is its health
    q["steps"], q["act"] = steps, w["act"]
    q["items"] = [i["id"] for i in items if i["icon"] and i["icon"] in {t.get("item") for t in q["targets"]}]
    q["items"] += [i["id"] for i in items if i.get("quest") == q["id"]]  # a wish with no item to find (find Tipp): its spots in quest_spots.json
    out.append(q)
missing = set(quests) - {s for q in out for s in q["steps"]}
json.dump(out, open(os.path.join(D, "quests.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "wishes; not listed:", sorted(missing))
