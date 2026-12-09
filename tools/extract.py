"""One pass over every scene bundle: collectibles with position, save key, gating conditions and hints -> scenes.json."""
import os, json, re
from multiprocessing import Pool

NAMED = re.compile(r"^(Heart Piece|Silk Spool|Flea Rescue (?!Activation|Scene).*|Lost Flea|Giant Flea Cage|Crest Get Shrine|"
                   r"Shrine Weaver Ability|Silk Heart|Silk Needle Spell Get|Mapper.*NPC|Craft Pickup|Ladybug Craft Pickup|"
                   r"Crest Upgrade Shrine)( \(\d+\))?$")
COMPS = ("CollectableItemPickup", "RestBench", "BellBench", "RosaryCache", "RosaryCacheShrine")
# GameObject names in a room that need an ability to use (room-level hint).
ROOM_ABIL = [(re.compile(r"^Harpoon Ring"), "hasHarpoonDash"), (re.compile(r"^Weaver_super_jump_pad$"), "hasSuperJump")]
# Components that need an ability to get past (Clawline anchors, Needolin-opened weaver doors, Drifter's Cloak updrafts):
# one map marker per room and ability, on the first one found.
# (Not HarpoonHook: it is on everything the Clawline can latch onto, flies and bounce pods included. The anchors are the
# "Harpoon Ring" objects, in ROOM_ABIL.)
GATES = {"SongGateString": "hasNeedolin", "SongGateStringControl": "hasNeedolin", "UmbrellaWindRegion": "hasBrolly"}  # Weave_02 has only the Control
HINTS = [(r"Breakable Wall|explode_wall|Secret|smash_floor|Collapser|One Way Wall", "wall"), (r"Battle Scene|Battle Gate", "arena"),
         (r"Boss Scene", "boss"), (r"[Cc]age", "cage"), (r"Chest", "chest"), (r"Reward", "reward"), (r"Hang Sack|string", "hanging"),
         (r"Black ?Silk|BlackThread|Black_Thread", "blackthread"), (r"Sleeping", "sleeping"), (r"Barrel", "barrel"), (r"Branches", "branches")]


def work(f):
    from common import load, cls, SC
    idx = json.load(open("asset_index.json"))
    real = json.load(open("scene_names.json"))
    env = load(SC + f)
    scene = real.get(f[:-7], f[:-7])
    tr, gos, comps = {}, {}, {}
    for o in env.objects:
        t = o.type.name
        if t in ("Transform", "RectTransform"): tr[o.path_id] = o.read(check_read=False)
        elif t == "GameObject": gos[o.path_id] = o.read(check_read=False)
        elif t == "MonoBehaviour":
            comps.setdefault(o.read(check_read=False).m_GameObject.path_id, []).append((cls(o), o))
    g2t = {t.m_GameObject.path_id: p for p, t in tr.items()}

    def up(gid):  # self, then ancestors
        out, t = [], g2t.get(gid)
        while t in tr: out.append(tr[t].m_GameObject.path_id); t = tr[t].m_Father.path_id
        return out

    def down(gid, depth=2):
        out, frontier = [], [gid]
        for _ in range(depth):
            frontier = [tr[c.path_id].m_GameObject.path_id for g in frontier for c in tr[g2t[g]].m_Children if c.path_id in tr]
            out += frontier
        return out

    def comp(gid, name):
        return next((o for c, o in comps.get(gid, []) if c == name), None)

    def save_key(gid):
        for g in [gid] + down(gid) + up(gid)[1:4]:
            o = comp(g, "PersistentBoolItem")
            if o:
                d = o.read_typetree()["itemData"]
                return [d["SceneName"] or scene, d["ID"] or gos[g].m_Name]
        return None

    def pos(gid):
        x = y = 0.0; sx = sy = 1.0
        for g in reversed(up(gid)):
            t = tr[g2t[g]]
            x += t.m_LocalPosition.x * sx; y += t.m_LocalPosition.y * sy; sx *= t.m_LocalScale.x; sy *= t.m_LocalScale.y
        return [round(x, 2), round(y, 2)]

    def conditions(gid):
        req = []
        for g in up(gid):
            for c, o in comps.get(g, []):
                if c in ("DeactivateIfPlayerdataFalse", "DeactivateIfPlayerdataTrue"):
                    b = o.read_typetree().get("boolName")
                    if b: req.append(("" if c.endswith("False") else "!") + b)
        return sorted(set(req))

    def hints(gid):
        path = "/".join(gos[g].m_Name for g in up(gid))
        return sorted({h for rx, h in HINTS if re.search(rx, path)})

    room_abil = sorted({b for g in gos.values() for rx, b in ROOM_ABIL if rx.match(g.m_Name)})
    size, out, gates = None, [], {}
    for gid, g in gos.items():
        if gid not in g2t: continue
        names = [c for c, _ in comps.get(gid, [])]
        if "tk2dTileMap" in names and not size:
            d = comp(gid, "tk2dTileMap").read_typetree(); size = [d["width"], d["height"]]
        for c in names:
            if c in GATES and GATES[c] not in gates: gates[GATES[c]] = pos(gid)
        hit = next((c for c in COMPS if c in names), None)
        if not hit and not NAMED.match(g.m_Name): continue
        e = {"go": g.m_Name, "c": hit or "named", "pos": pos(gid), "key": save_key(gid), "req": conditions(gid), "hint": hints(gid)}
        if hit == "CollectableItemPickup":
            d = comp(gid, hit).read_typetree()
            it = idx.get(str(d["item"]["m_PathID"]))
            if not it: continue
            e["item"] = it[:2]
            if d.get("playerDataBool"): e["pd"] = d["playerDataBool"]
        out.append(e)
    return f[:-7], {"scene": scene, "size": size, "room_abil": room_abil, "gates": gates, "objs": out}


if __name__ == "__main__":
    from common import SC
    import sys
    if sys.argv[1:] == ["gates"]:  # only refresh "gates" in an existing scenes.json, from the scenes that have one
        have = json.load(open("classes_by_scene.json")); r = json.load(open("scenes.json"))
        todo = sorted(f for f, v in have.items() if set(v) & set(GATES))
        with Pool(8) as p:
            for k, v in p.map(work, todo, chunksize=2): r[k]["gates"] = v["gates"]
        json.dump(r, open("scenes.json", "w"), indent=0)
        sys.exit(print(len(todo), "scenes with gates"))
    cat = open(SC + "../../catalog.bin", "rb").read()
    real = {m.decode().lower(): m.decode() for m in re.findall(rb"([A-Za-z0-9_]+)\.unity", cat)}
    json.dump(real, open("scene_names.json", "w"))
    with Pool(8) as p: r = dict(p.map(work, sorted(os.listdir(SC)), chunksize=4))
    json.dump(r, open("scenes.json", "w"), indent=0)
    print(sum(len(v["objs"]) for v in r.values()), "objects")
