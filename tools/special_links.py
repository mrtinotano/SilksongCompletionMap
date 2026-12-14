"""Run after transitions.py. Scene changes made by scripts (boats, lifts, tubes, memories...), not by TransitionPoints: scenes whose components name
another scene -> special_links.json {scene: [other scenes]} (raw, for build_data.py). Only scenes cut off by plain exits are looked for."""
import os, sys, json, re
from multiprocessing import Pool

def cut_off():
    """Real names of the scenes plain exits (transitions.json) do not reach from the first room."""
    tr = json.load(open("transitions.json"))
    real = {e["to"].lower(): e["to"] for v in tr.values() for e in v}
    seen, todo = {"tut_01"}, ["tut_01"]
    while todo:
        for e in tr.get(todo.pop(), []):
            t = e["to"].lower()
            if t not in seen: seen.add(t); todo.append(t)
    return [real.get(s, s) for s in sorted((set(tr) | set(real)) - seen)]


WANT = cut_off()
RX = re.compile(rb"(?<![A-Za-z0-9_])(" + b"|".join(re.escape(w.encode()) for w in sorted(WANT, key=len, reverse=True)) + rb")(?![A-Za-z0-9_])")


def work(f):
    from common import load, SC
    env = load(SC + f)
    hits = set()
    for o in env.objects:
        if o.type.name != "MonoBehaviour": continue
        try: raw = o.get_raw_data()
        except Exception: continue
        hits.update(m.decode() for m in RX.findall(raw))
    return f[:-7], sorted(hits)


if __name__ == "__main__":
    from common import SC
    with Pool(8) as p: r = {k: v for k, v in p.map(work, sorted(os.listdir(SC)), chunksize=4) if v}
    json.dump(r, open("special_links.json", "w"), indent=0)
    print(len(r), "scenes name a cut-off scene")
