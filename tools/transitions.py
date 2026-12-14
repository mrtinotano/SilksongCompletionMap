"""Room connections: every TransitionPoint (exit to another scene) with its position -> transitions.json (raw, for build_data.py)."""
import os, json
from multiprocessing import Pool


def work(f):
    from common import load, cls, SC
    env = load(SC + f)
    tr, out = {}, []
    tps = []
    for o in env.objects:
        if o.type.name == "Transform": tr[o.path_id] = o.read(check_read=False)
        elif o.type.name == "MonoBehaviour" and cls(o) == "TransitionPoint": tps.append(o)
    g2t = {t.m_GameObject.path_id: p for p, t in tr.items()}
    for o in tps:
        d = o.read_typetree()
        if not d.get("targetScene"): continue
        x = y = 0.0; sx = sy = 1.0; chain, t = [], g2t.get(d["m_GameObject"]["m_PathID"])
        while t in tr: chain.append(tr[t]); t = tr[t].m_Father.path_id
        for t in reversed(chain):
            x += t.m_LocalPosition.x * sx; y += t.m_LocalPosition.y * sy; sx *= t.m_LocalScale.x; sy *= t.m_LocalScale.y
        out.append({"pos": [round(x, 2), round(y, 2)], "to": d["targetScene"], "entry": d["entryPoint"], "off": d["isInactive"]})
    return f[:-7], out


if __name__ == "__main__":
    from common import SC
    with Pool(8) as p: r = {k: v for k, v in p.map(work, sorted(os.listdir(SC)), chunksize=4) if v}
    json.dump(r, open("transitions.json", "w"), indent=0)
    print(len(r), "scenes,", sum(map(len, r.values())), "exits")
