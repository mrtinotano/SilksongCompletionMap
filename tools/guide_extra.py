"""What the F11 guide needs beyond what the scenes give (wiki): items the dump misses, the steps, wishes and shops that open what counts.
Edits the mod's tsv files in place from guide_extra.json; run last (after build_data.py, i18n.py, lowpart.py and indoor.py). Running it twice changes nothing."""
import json, os
from lowpart import BOAT, island

HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, "..", "mod")
def read(n): return open(os.path.join(MOD, n), encoding="utf-8").read().rstrip("\n").split("\n")
def write(n, l): open(os.path.join(MOD, n), "w", encoding="utf-8", newline="\n").write("\n".join(l) + "\n")
E = json.load(open(os.path.join(HERE, "guide_extra.json"), encoding="utf-8"))
items, graph, texts = ([l.split("\t") for l in read(n)] for n in ("items.tsv", "graph.tsv", "texts.tsv"))
area = dict(l.split("\t") for l in read("areas.tsv") if l.count("\t") == 1)
xf = {l[1]: [float(v) for v in l[2:6]] for l in graph if l[0] == "s"}
def pos(s, x, y): return [f"{xf[s][0] + x * xf[s][2]:.3f}", f"{xf[s][1] + y * xf[s][3]:.3f}"]
langs = sorted(next(iter(E["tr"].values())))
new_text = {}  # (lang, key) -> text

# conditions of items already there
HEART = {"Hunter Heart": "CollectedHeartHunter", "Coral Heart": "CollectedHeartCoral", "Flower Heart": "CollectedHeartFlower"}  # not the Conjoined Heart: any 3 will do
for r in items:
    r += [""] * (15 - len(r))
    if r[0] == "ability" and r[6] in ("hasSuperJump", "hasSilkBossNeedle") and "blackThreadWorld" not in r[13]: r[13] = ",".join(filter(None, [r[13], "blackThreadWorld"]))
    if r[3] == "Curve Claws Upgraded": r[13] = "MottledChildNewTool,blackThreadWorld,step:MottledChildGivenTool"  # he keeps the Curveclaw meanwhile
    if r[3] == "Dazzle Bind Upgraded": r[12] = ""  # one % for both mirrors, and the first is needed for this one (wiki)
    if r[0] == "locket" and "!slots:32" not in r[13]: r[12], r[13] = "need:slots", ",".join(filter(None, [r[13], "!slots:32"]))  # until Eva has the 32 she asks for
    if r[3] == "Reserve Bind" and "bellShrineEnclave" not in r[13]: r[13] += ",step:bellShrineEnclave"  # Songclave's wishes start with its bell
    if r[3] == "Fort Cell Key": r[13] = "quest:Bay Final Treasure Final,step:BayDonation,step:GullWish,bayHugeGullChasedFromTavern,!slots:32"  # the crash shows once the gull is off the tavern
    if r[3] == "Ant Trapper Item": r[13] = "room:hasHarpoonDash,defeatedAntTrapper"  # in Gurr's den: the way in is the trap bench above (a step)
    if r[3] == "Broken SilkShot": r[12] = "need:silkshot"  # mended for nothing in Mount Fay
    if r[6] == "HasBoundCrestUpgrader": r[13] = "slots:32"
    if r[0] == "memento" and r[3] in HEART: r[6], r[12], r[13] = HEART[r[3]], "need:bloom", "blackThreadWorld,hasNeedolinMemoryPowerup,!hearts:3"

flea = next(n for n, r in enumerate(items) if r[0] == "flea" and r[6].startswith("SavedFlea"))
for i in E["items"]:
    s, icon, pd = i["scene"], i.get("icon", ""), i.get("pd", "")
    row = [i["cat"], *pos(s, *i["pos"]), i["name"], *i.get("key", ["", ""]), pd, icon, "item" if icon and not pd and "key" not in i else "", "", area.get(s, "Undersea"), s, "need:flea" if i["cat"] == "flea" else "1", i.get("req", ""), s]
    n = next((n for n, r in enumerate(items) if (r[6] == pd if pd else r[4:6] == i["key"] if "key" in i else r[7] == icon and r[0] == i["cat"])), len(items))
    items[n:n + 1] = [row]
    for l in langs:
        new_text[l, f"n{n}"] = E["tr"][i["nk"]][l] + i.get("suffix", "") if "nk" in i else next(t[2] for t in texts if t[0] == l and t[1] == f"n{flea}")
    for l in langs: new_text[l, f"h{n}"] = E["hints"][pd or i["name"]][l]  # what the F9 panel says of it
    img = {"flea": "pin_flea", "crest": "Seafarer", "spool": "Silk Spool"}.get(i["cat"]) or {"Dazzle Bind": "Dazzle Bind Upgraded", "Flea Brew": "Flea Brew", "WebShot Weaver|WebShot Architect|WebShot Forge": "WebShot Architect"}.get(icon)
    if img: new_text["*", f"i{n}"] = img

# Dark Hearts: every Void Mass (void_masses.json: scene, save id, spot), not only the one build_data has
cores = [n for n, r in enumerate(items) if r[3] == "Destroy Thread Cores"]
masses = json.load(open(os.path.join(HERE, "void_masses.json")))
assert len(masses) == 47  # as many as the wiki counts
core_text = {(l, k): next(t[2] for t in texts if t[:2] == [l, k + str(cores[0])]) for l in langs for k in "nh"}
for k, (scene, key, x, y) in enumerate(masses):
    s = scene.lower(); n = cores[k] if k < len(cores) else len(items)
    if n not in cores: cores.append(n)
    items[n:n + 1] = [["misc", *pos(s, x, y), "Destroy Thread Cores", scene, key, "", "Destroy Thread Cores", "", "", area.get(s, ""), scene, "", "", s]]
    for l, c in core_text: new_text[l, c + str(n)] = core_text[l, c]
new_text["*", next(t[1] for t in texts if t[0] == "*" and t[1][:2] == "qs" and t[2] == "Destroy Thread Cores").replace("qs", "qi")] = ",".join(map(str, cores))

for n, r in enumerate(items):  # items the wiki tips (howto.json) leave out
    if r[3] in E["hints"]:
        for l in langs: new_text[l, f"h{n}"] = E["hints"][r[3]][l]

graph = [l for l in graph if not (l[0] == "b" and l[1] in E["steps"] or l[0] == "w" and l[1] in E["wishes"] or l[0] == "h" and l[1] in E["hunts"])]
for l in graph:
    if l[:2] == ["b", "DiscoveredLocation_DeepCave"]: l[6] = "defeatedBayTownAssault"  # also starts the way to the evolved Seafarer Crest
graph += [["b", k, s, *pos(s, x, y), name, req] for k, (s, x, y, name, req) in E["steps"].items()]
graph += [["w", k, s, *pos(s, x, y)] + ([kind, req] if kind else []) for k, (s, x, y, kind, req) in E["wishes"].items()]
graph += [["h", k, s, *pos(s, x, y)] for k, (s, x, y) in E["hunts"].items()]
# inside the submersible: out to every mooring you know, not only the one its scene lists
SUB = "bay_submersible"
moor = sorted({l[1] for l in graph if l[0] == "e" and l[2] == SUB})
graph = [l for l in graph if not (l[0] in "eg" and l[1] == SUB)]
# between islands you only sail: with Boatbug (his trips, from and to the bay) or from a mooring into the submersible. The other links are the scripts of
# pirates and moorings naming a place, not a way there: they put the way out in the middle of a room
def sails(a, b):
    if SUB in (a, b) or not (island(a)[0] or a == "bay_01") or not (island(b)[0] or b == "bay_01"): return True
    if island(a)[0] == island(b)[0] or {a, b} == {"bay_island", "bay_island_basement_03"}: return True
    return "bay_01" in (a, b) and a in BOAT and b in BOAT or (a, b) in {("bay_armada", "bay_ship_01"), ("bay_ship_01", "bay_armada"), ("bay_armada", "bay_treasure_island")}
graph = [l for l in graph if not (l[0] in "eg" and not sails(l[1], l[2]))]
graph += [["e", SUB, m, *pos(SUB, 26, 8)] for m in moor] + [["g", SUB, m, ",".join(dict.fromkeys(filter(None, [*island(m)[1].split(","), "UnlockedBaySubmersible"])))] for m in moor]
# doors shut on this side by something only broken, or a lever only hit, in the next room (its saved state is that room's)
FAR = {("bay_cave_06", "bay_cave_05"): "Bay_Cave_05/BayCave05BreakWall", ("bay_fort_10", "bay_fort_13"): "Bay_Fort_13/FortRoofBreakWall",
       ("bay_mansion_interior_top", "bay_mansion_interior"): "Bay_Mansion_Interior/Hornet_pressure_plate_small_persistent Top Door",
       ("abyss_02b", "abyss_11"): "Abyss_11/Abyss_Collapse_Wall_bot", ("aspid_01", "mosstown_02"): "Mosstown_02/Breakable Wall",
       ("bone_11", "mosstown_01"): "Mosstown_01/Trapdoor Lever", ("bone_east_04", "bone_east_03"): "Bone_East_03/DockDashExplodeRock",
       ("dock_01", "bone_east_05"): "Bone_East_05/Song_lever_side", ("shadow_27", "shadow_08"): "Shadow_08/BreakableWallSwampBenchShortcut",
       ("shellwood_01", "shellwood_02"): "Shellwood_02/Hornet_pressure_plate", ("song_03", "song_04"): "Song_04/Bot Blocker",
       ("song_19_entrance", "coral_10"): "Coral_10/Coral10rightsidegate"}
for (a, b), k in FAR.items():
    g = next((l for l in graph if l[0] == "g" and l[1:3] == [a, b]), None)
    if not g: graph.append(["g", a, b, "open:" + k])
    elif k not in g[3]: g[3] += ",open:" + k
# fishing: every shore of a wide water, the mod marks the one closest to you
nth, shore = {}, json.load(open(os.path.join(HERE, "fish_shore.json")))
graph = [l for l in graph if l[0] != "f"]
for n, r in enumerate(items):
    if r[0] != "fish": continue
    nth[r[14]] = nth.get(r[14], -1) + 1
    if (r[14], nth[r[14]]) in {("peak_05e", 0), ("peak_06", 0), ("sprintmaster_cave", 0)}: r[13] = "hasSuperJump"  # Brightvein, the Frontier (wiki)
    for at in shore.get(f"{r[14]}:{nth[r[14]]}", []): graph.append(["f", str(n), *pos(r[14], *at)])
# up where the Chapel of the Seafarer fell: only a way down (tried in the game), unless with Silk Soar
graph = [l for l in graph if l[:3] != ["g", "bay_02", "bay_05"]] + [["g", "bay_02", "bay_05", "hasSuperJump"]]
graph = [l for l in graph if l[:3] != ["g", "peak_05e", "peak_06b"]] + [["g", "peak_05e", "peak_06b", "hasSuperJump"]]  # Brightvein is up a shaft (wiki)
# down to the Abyss (wiki): Ballow's diving bell, one way until he mends it (Everbloom); the shaft to the Docks' church needs Silk Soar, both ways
BELL, DEEP = "room_diving_bell", "room_diving_bell_abyss"
DIVE = {("dock_12", BELL): "BallowGivenKey", (BELL, DEEP): "BallowGivenKey,!visitedAbyss", (BELL, DEEP + "_fixed"): "CompletedRedMemory", (DEEP + "_fixed", BELL): "CompletedRedMemory",
        ("dock_06_church", "abyss_09"): "hasSuperJump", ("abyss_09", "dock_06_church"): "hasSuperJump"}
graph = [l for l in graph if not (l[0] == "g" and (l[1], l[2]) in DIVE or l[0] == "e" and BELL in l[1] and BELL in l[2])]
graph += [["g", a, b, q] for (a, b), q in DIVE.items()] + [["e", a, b, *pos(a, 21, 8)] for a, b in DIVE if BELL in a and BELL in b]
# the Dauntilus: a plate behind the lounge opens the way down to the engines; walls broken from one side only. Its other links are scripts, not doors
GLOW = "open:Bay_Ship_01/bay_ship_glow_door Plate"
SHIP = {("02", "06"): GLOW, ("06", "02"): GLOW, ("02", "07"): GLOW, ("07", "02"): GLOW, ("02", "08"): "open:Bay_Ship_02/One Way Wall (1)",
        ("01", "05"): "open:Bay_Ship_01/One Way Wall (3)", ("01", "escape"): "destroyedBayGalleonEngine"}
SHIP = {("bay_ship_" + a, "bay_ship_" + b): q for (a, b), q in SHIP.items()}
script = {("bay_ship_01", "bay_ship_04"), ("bay_ship_04", "bay_ship_01"), ("bay_ship_01", "bay_ship_06"), ("bay_ship_06", "bay_ship_01")}
lower = [pos("bay_ship_02", 235.5, 42), pos("bay_ship_04", 217.5, 42)]  # the doors below into the same rooms: behind the plate's too
graph = [l for l in graph if not (l[0] in "eg" and (l[1], l[2]) in script or l[0] == "g" and (l[1], l[2]) in SHIP or l[0] == "e" and l[3:5] in lower)]
graph += [["g", a, b, q] for (a, b), q in SHIP.items()]
# the fleas' spa: out to where the caravan is
SPA = "room_caravan_spa"
graph = [l for l in graph if not (l[0] in "eg" and l[1] == SPA and l[2] != "[dynamic]")]
spa = next(l for l in graph if l[0] == "e" and l[1] == SPA)
for m, at in (("bone_10", 0), ("coral_judge_arena", 2)): graph += [["e", SPA, m, *spa[3:]], ["g", SPA, m, f"caravan:{at}"]]
for l in langs:
    for k, key in (("DauntilusPlate", "zGalleon"), ("destroyedBayGalleonEngine", "zGalleon"), ("BayDonation", "q58"), ("GullWish", "q57"), ("bayHugeGullChasedFromTavern", "q57")):
        new_text[l, "nb" + k] = next(t[2] for t in texts if t[0] == l and t[1] == key)
for k, key in E["names"].items():
    for l in langs: new_text[l, "nb" + k] = E["tr"][key][l]
for l in langs:
    new_text[l, "stuck"] = {"ES": "Nada a tu alcance ahora. Queda", "FR": "Rien d'accessible pour l'instant. Il reste", "DE": "Gerade nichts erreichbar. Es fehlt", "IT": "Niente di raggiungibile ora. Manca", "PT": "Nada ao alcance agora. Falta"}.get(l, "Nothing within reach right now. Left")

# shops: who is gone in Act 3 (or dead), and the keys they sell
GONE = {"Bonetown": "!blackThreadWorld", "Wilds": "!blackThreadWorld", "Ant": "!antMerchantKilled"}
shops = {t[1]: t for t in texts if t[0] == "*" and t[1].startswith("sh")}
for t in shops.values():
    p = t[2].split("|")
    if p[0] in GONE and GONE[p[0]] not in p[4]: p[4] = ",".join(filter(None, [p[4], GONE[p[0]]])); t[2] = "|".join(p)
rosary = {l: next(t[2] for t in texts if t[0] == l and t[1] == "s4").split(" · ")[-1].split(" ", 1)[1] for l in langs}
n = len(shops)
for zone, _, title, cat, pd, item, need, cost in E["shops"]:
    k = next((k for k, t in shops.items() if t[2].split("|")[2] == pd), None)
    if not k: k = f"sh{n}"; n += 1
    new_text["*", k] = f"{zone}|{cat}|{pd}|{item}|{need}|{cost}|0"
    key = "UI/INV_NAME_ARCHITECT_KEY" if cat == "archkey" else "UI/INV_NAME_TOKEN_FAITH"
    for l in langs: new_text[l, "s" + k[2:]] = f"{E['tr'][key][l]} · {E['tr']['vendor:' + title][l]} · {cost} {rosary[l]}"
texts = [t for t in texts if (t[0], t[1]) not in new_text] + [[l, k, v] for (l, k), v in new_text.items()]

for name, rows in (("items.tsv", items), ("graph.tsv", graph), ("texts.tsv", texts)): write(name, ["\t".join(r) for r in rows])
print(len(items), "items")
