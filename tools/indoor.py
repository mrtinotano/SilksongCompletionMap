"""Run after build_data.py and lowpart.py. A room the game's map does not draw (a hut, a cell) only has a guessed spot there ("est"):
move it, and all that is in it, so its door falls on the door of the drawn room it opens to. Idempotent."""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AT = {"s": (1, 2), "e": (1, 3), "w": (2, 3), "b": (2, 3), "v": (2, 3), "n": (2, 3), "t": (3, 4), "m": (3, 4)}  # line -> its scene, its x (y next)


def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def write(p, t): open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="\n").write(t)
def move(p, i, d): p[i], p[i + 1] = f"{float(p[i]) + d[0]:.3f}", f"{float(p[i + 1]) + d[1]:.3f}"


def shifts(graph, est):
    doors = {}
    for p in graph:
        if p[0] == "e": doors.setdefault(p[1], {}).setdefault(p[2], []).append((float(p[3]), float(p[4])))
    out = {}
    for a in est:
        if len(doors.get(a, ())) != 1: continue  # two ways out cannot both be matched
        (b, own), = doors[a].items()
        there = doors.get(b, {}).get(a)
        if b in est or not there or len(own) != 1 or len(there) != 1: continue
        d = there[0][0] - own[0][0], there[0][1] - own[0][1]
        if max(map(abs, d)) > 0.0015: out[a] = d
    return out


if __name__ == "__main__":
    rooms = json.loads(read("web/data/rooms.json"))
    graph = [l.split("\t") for l in read("mod/graph.tsv").splitlines()]
    d = shifts(graph, {k.lower() for k, v in rooms["rooms"].items() if "est" in v})
    for p in graph:
        i, x = AT.get(p[0], (0, 0))
        if i and p[i] in d: move(p, x, d[p[i]])
    assert not shifts(graph, set(d)), "doors still apart"
    write("mod/graph.tsv", "\n".join(map("\t".join, graph)) + "\n")
    rows = [l.split("\t") for l in read("mod/items.tsv").splitlines()]
    for p in rows:
        if p[14] in d: move(p, 1, d[p[14]])
    write("mod/items.tsv", "\n".join(map("\t".join, rows)) + "\n")
    items = json.loads(read("web/data/items.json"))
    for i in items:
        if i["scene"].lower() in d: i["x"], i["y"] = (round(i[k] + v, 3) for k, v in zip("xy", d[i["scene"].lower()]))
    write("web/data/items.json", json.dumps(items, ensure_ascii=False, indent=0))
    for k, v in rooms["rooms"].items():
        if k.lower() in d: v["b"][:2] = [round(v["b"][n] + d[k.lower()][n], 3) for n in (0, 1)]
    write("web/data/rooms.json", json.dumps(rooms, ensure_ascii=False, separators=(",", ":")))
    print(len(d), "rooms moved:", ", ".join(sorted(d)))
