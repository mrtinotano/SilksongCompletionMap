"""Where to stand to fish: the water's middle can be the open sea, so wide waters are marked at the dry ground by their edge
that is closest to a door of the room -> fish_shore.json (read by build_data.py and guide_extra.py) and mod/items.tsv. The mod uses the shore closest to you."""
import os, sys, json, math
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, "..", "mod")
WIDE, UP, STEP = 16, 9, .5  # narrower waters stay as they are; a shore up to UP above the water; columns checked every STEP


def read(f): return [l.rstrip("\n").split("\t") for l in open(os.path.join(MOD, f), encoding="utf-8")]


def segments(env):
    tr = {o.path_id: o.read(check_read=False) for o in env.objects if o.type.name == "Transform"}
    go = {o.path_id: o.read(check_read=False) for o in env.objects if o.type.name == "GameObject"}
    g2t = {t.m_GameObject.path_id: t for t in tr.values()}
    def world(t, pts):
        while t:
            if not go[t.m_GameObject.path_id].m_IsActive: return None
            p, q, s = t.m_LocalPosition, t.m_LocalRotation, t.m_LocalScale
            a = 2 * math.atan2(q.z, q.w); c, n = math.cos(a), math.sin(a)
            pts = [(x * s.x * c - y * s.y * n + p.x, x * s.x * n + y * s.y * c + p.y) for x, y in pts]
            t = tr.get(t.m_Father.path_id)
        return pts
    segs, doors = [], []
    for o in env.objects:
        n = o.type.name
        if n not in ("BoxCollider2D", "EdgeCollider2D", "PolygonCollider2D"): continue
        t = o.read_typetree(); gid = t["m_GameObject"]["m_PathID"]
        if t.get("m_IsTrigger") or not t.get("m_Enabled", 1) or go[gid].m_Layer not in (8, 25): continue
        ox, oy = t["m_Offset"]["x"], t["m_Offset"]["y"]
        if n == "BoxCollider2D":
            w, h = t["m_Size"]["x"] / 2, t["m_Size"]["y"] / 2; ps = [[(-w, -h), (w, -h), (w, h), (-w, h), (-w, -h)]]
        elif n == "EdgeCollider2D": ps = [[(p["x"], p["y"]) for p in t["m_Points"]]]
        else: ps = [[(p["x"], p["y"]) for p in q + q[:1]] for q in t["m_Points"]["m_Paths"]]
        for q in ps:
            q = world(g2t[gid], [(x + ox, y + oy) for x, y in q])
            if q: segs += zip(q, q[1:])
    return segs


def shores(w, segs, doors):
    """Dry ground by the edge of that water, the one closest to a door first."""
    top, x0, x1 = w["pos"][1] + w["h"] / 2, w["pos"][0] - w["w"] / 2, w["pos"][0] + w["w"] / 2
    cols = []
    for i in range(int((x1 - x0 + 8) / STEP)):
        cx = x0 - 4 + i * STEP + .013
        hit = [a[1] + (b[1] - a[1]) * (cx - a[0]) / (b[0] - a[0]) for a, b in segs if min(a[0], b[0]) <= cx < max(a[0], b[0])]
        hit = [h for h in hit if top - .5 < h < top + UP]
        cols.append((cx, max(hit) if hit else None))
    k, best = int(4 / STEP), set()
    for i in range(k, len(cols) - k):
        if cols[i][1] is None or cols[i][0] < 1: continue  # none, or outside the room
        for side in (cols[i - k:i], cols[i + 1:i + 1 + k]):
            if all(h is None and x0 < cx < x1 for cx, h in side): best.add((min([math.hypot(cols[i][0] - a, cols[i][1] - b) for a, b in doors] or [0]), cols[i][0], cols[i][1]))
    return [[round(x, 1), round(y + 1, 1)] for _, x, y in sorted(best)]


def work(job):
    scene, spots, doors = job
    from common import load, SC
    import fishing
    f = next(x for x in os.listdir(SC) if x.lower() == scene + ".bundle")
    waters = [w for w in fishing.work(f)[1] if w["w"] >= WIDE]
    if not waters: return []
    segs = segments(load(SC + f)); out = []
    all_shores = [(w, shores(w, segs, doors)) for w in waters]
    for n, x, y in spots:
        # its water: the one with a shore there (marked already), or whose surface has its middle there, or reaches there
        mine = [s for w, s in all_shores if any(abs(a - x) < .2 and abs(b - y) < .2 for a, b in s)]
        if not mine:
            level = [(w, s) for w, s in all_shores if abs(w["pos"][1] + w["h"] / 2 - y) < 1]
            mine = [s for w, s in level if abs(w["pos"][0] - x) < 1.5] or [s for w, s in level if abs(w["pos"][0] - x) <= w["w"] / 2]
        if mine and max(mine, key=len): out.append((scene, n, max(mine, key=len)))
    return out


if __name__ == "__main__":
    items, graph = read("items.tsv"), read("graph.tsv")
    xf = {g[1]: [float(v) for v in g[2:6]] for g in graph if g[0] == "s"}
    P = os.path.join(HERE, "fish_shore.json"); old = {}
    jobs, rows = {}, {}
    for r in items:
        if r[0] != "fish" or r[14] not in xf: continue
        s = r[14]; x = xf[s]; l = rows.setdefault(s, []); l.append(r)
        jobs.setdefault(s, []).append((len(l) - 1, (float(r[1]) - x[0]) / x[2], (float(r[2]) - x[1]) / x[3]))
    doors = {s: [((float(g[3]) - xf[s][0]) / xf[s][2], (float(g[4]) - xf[s][1]) / xf[s][3]) for g in graph if g[0] == "e" and g[1] == s] for s in jobs}
    for s in jobs:  # the bay's islands: where the boat leaves you
        boat = [((float(g[3]) - xf[s][0]) / xf[s][2], (float(g[4]) - xf[s][1]) / xf[s][3]) for g in graph if g[0] == "e" and g[1] == s and g[2] in ("bay_submersible", "bay_01")]
        if boat and s != "bay_submersible": doors[s] = boat
    with Pool(6) as p:
        for res in p.imap_unordered(work, [(s, v, doors[s]) for s, v in jobs.items()]):
            for s, n, at in res:
                old[f"{s}:{n}"] = at; r = rows[s][n]; x = xf[s]; r[1], r[2] = f"{x[0] + at[0][0] * x[2]:.3f}", f"{x[1] + at[0][1] * x[3]:.3f}"
    json.dump(old, open(P, "w"), sort_keys=True); print(len(old), "waters,", sum(map(len, old.values())), "shores")
    open(os.path.join(MOD, "items.tsv"), "w", encoding="utf-8", newline="").write("\n".join("\t".join(r) for r in items) + "\n")
