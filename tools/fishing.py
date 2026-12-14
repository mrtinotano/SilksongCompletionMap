"""Fishing spots: every water surface where the Linecaster can catch reelbugs (ReelbugSource.reelbugGroup), and what each
group holds -> fishing.json (raw, for build_data.py)."""
import os, json
from multiprocessing import Pool

FIELDS = ("reelbugGroup", "reelbugGroupPersistent")


def work(f):
    from common import load, cls, SC
    env = load(SC + f)
    tr, boxes, out, cand = {}, {}, [], []
    for o in env.objects:
        t = o.type.name
        if t == "Transform": tr[o.path_id] = o.read(check_read=False)
        elif t == "BoxCollider2D":
            d = o.read(check_read=False); boxes[d.m_GameObject.path_id] = d
        elif t == "MonoBehaviour":
            c = cls(o) or ""
            if any(s in c for s in ("Water", "Reel", "Fish", "Pool", "Lake", "Lava")): cand.append(o)
    g2t = {t.m_GameObject.path_id: p for p, t in tr.items()}
    for o in cand:
        try: d = o.read_typetree()
        except Exception: continue
        if not d.get("reelbugGroup", {}).get("m_PathID") and not d.get("reelbugGroupPersistent", {}).get("m_PathID"): continue
        gid = d["m_GameObject"]["m_PathID"]
        x = y = 0.0; sx = sy = 1.0; chain, t = [], g2t.get(gid)
        while t in tr: chain.append(tr[t]); t = tr[t].m_Father.path_id
        for t in reversed(chain):
            x += t.m_LocalPosition.x * sx; y += t.m_LocalPosition.y * sy; sx *= t.m_LocalScale.x; sy *= t.m_LocalScale.y
        w = h = 0.0
        b = boxes.get(gid)
        if b:
            x += b.m_Offset.x * sx; y += b.m_Offset.y * sy; w, h = abs(b.m_Size.x * sx), abs(b.m_Size.y * sy)
        out.append({"pos": [round(x, 2), round(y, 2)], "w": round(w, 2), "h": round(h, 2),
                    "group": d["reelbugGroup"]["m_PathID"], "persist": d["reelbugGroupPersistent"]["m_PathID"],
                    "chance": d.get("reelbugGroupPersistentChance", 0), "noLure": d.get("rejectReelbugLure", 0)})
    return f[:-7], out


def assets():
    """ReelbugGroup -> [(probability, reelbug)], Reelbug -> (item, lure), item -> (name key, region), region -> hint key."""
    from common import load, cls, AA
    D = AA + "dataassets_assets_assets/"
    env = load(*[D + x for x in os.listdir(D)])
    groups, bugs, items, regions = {}, {}, {}, {}
    for o in env.objects:
        if o.type.name != "MonoBehaviour": continue
        c = cls(o)
        if c not in ("ReelbugGroup", "Reelbug", "CollectableItemReelbug", "ReelbugRegion"): continue
        d = o.read_typetree(); k = str(o.path_id)
        if c == "ReelbugGroup": groups[k] = {"name": d["m_Name"], "bugs": [[e["Probability"], str(e["Reelbug"]["m_PathID"])] for e in d["reelbugGroup"]]}
        elif c == "Reelbug": bugs[k] = {"name": d["m_Name"], "item": str(d["collectibleItem"]["m_PathID"]), "lure": d["requiredLureType"]}
        elif c == "CollectableItemReelbug": items[k] = {"name": d["m_Name"], "key": d["displayName"]["Key"], "region": str(d["region"]["m_PathID"]), "tier": d["rewardTier"]}
        else: regions[k] = {"name": d["m_Name"], "hint": d["hintDescription"]["Key"]}
    return {"groups": groups, "bugs": bugs, "items": items, "regions": regions}


if __name__ == "__main__":
    from common import SC
    a = assets()
    with Pool(8) as p: spots = {k: v for k, v in p.map(work, sorted(os.listdir(SC)), chunksize=4) if v}
    json.dump({"spots": spots, **a}, open("fishing.json", "w"), indent=0)
    print(len(spots), "scenes with fishing,", sum(map(len, spots.values())), "spots;", len(a["items"]), "reelbugs")
