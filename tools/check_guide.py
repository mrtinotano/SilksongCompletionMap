"""Plays the F11 guide's data from an empty save: takes whatever it can reach, over and over, and fails if something that counts
for the % is never reachable (a step nobody guides to). Money is not an issue here; reads only the mod's tsv files.
Usage: check_guide.py [-v] [-3]  (-3: a save that went into Act 3 leaving everything else)"""
import os, sys

MOD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mod")
def read(n): return [l.rstrip("\n").split("\t") for l in open(os.path.join(MOD, n), encoding="utf-8")]
ITEMS, GRAPH, TEXTS = read("items.tsv"), read("graph.tsv"), {(t[0], t[1]): t[2] for t in read("texts.tsv")}
# what the game does by itself or on the way of something guided: flag -> what has to be so
AUTO = {"spinnerDefeated": ["hasNeedolin"], "CaravanTroupeLeaderCanLeaveGreymoor": ["MetCaravanTroupeLeaderGreymoor"], "CaravanTroupeLeaderCanLeaveJudge": ["MetCaravanTroupeLeaderJudge"],  # a rest at a bench elsewhere
        "antMerchantKilled": [], "mortKeptWeightedAnklet": ["blackThreadWorld"], # the Caretaker's wish: the ones it asks for by name, Fleatopia, Lace beaten and the Bellhome Key (and 17 of any)
        "soulSnareReady": ["quest:Soul Snare", "caravan:3", "defeatedLaceTower", "BelltownGreeterHouseFullDlg"] + ["quest:" + w for w in (
            "Brolly Get", "Building Materials", "Building Materials (Bridge)", "Crow Feathers", "Songclave Donation 1", "Songclave Donation 2",
            "Belltown House Start", "Belltown House Mid", "Shakra Final Quest", "Save Sherma")],
        "shermaInEnclave": ["quest:Songclave Donation 1"], "quest:Save Sherma": ["metShermaEnclave"],
        "HasSlabKeyC": ["own:Slab Key C"], "collectedWardBossKey": ["own:Ward Boss Key"], "MottledChildNewTool": ["MottledChildGivenTool"],
        "defeatedTormentedTrobbio": ["quest:Tormented Trobbio"], "defeatedSongChevalierBoss": ["quest:Song Knight", "songChevalierSeenInSong_04"],
        "songChevalierActiveInSong_25": [], "songChevalierActiveInSong_27": [], "songChevalierActiveInSong_04": [], "defeatedBayGull": [], "skullKingDefeated": [],
        "quest:Wood Witch Curse": ["WoodWitchGaveMandrake"], "on:Bay Final Treasure": ["DiscoveredLocation_DeepCave"], "own:Bay Wayfinder Stone": ["Lodestone"], "DiscoveredLocation_Pillars": ["quest:Bay Donation 1"],
        "quest:Bay Final Treasure 2": ["MeegoBack"], "DiscoveredLocation_Armada": ["quest:Bay Final Treasure 2"], "open:Bay_Ship_01/bay_ship_glow_door Plate": ["DauntilusPlate"], "quest:Bay Final Treasure Final": ["upgradedSeafarerCrest"]}
exits, need = {}, {}
for l in GRAPH:
    if l[0] == "e": exits.setdefault(l[1], set()).add(l[2])
    if l[0] == "g": need[l[1], l[2]] = l[3].split(",")
steps = {l[1]: (l[2], l[6].split(",") if len(l) > 6 and l[6] else []) for l in GRAPH if l[0] == "b"}
boards = {l[1]: (l[2], l[6].split(",") if len(l) > 6 and l[6] else []) for l in GRAPH if l[0] == "w"}
vendors = {l[1]: l[2] for l in GRAPH if l[0] == "v"}
wishes = {t.split("|")[-1]: [int(i) for i in TEXTS.get(("*", "qi" + k[2:]), "").split(",") if i] for (l, k), t in TEXTS.items() if l == "*" and k[:2] == "qs"}
buys = [t.split("|") for (l, k), t in TEXTS.items() if l == "*" and k[:2] == "sh"]
fleas = {n for n, r in enumerate(ITEMS) if r[0] == "flea"}


def play(verbose, act3=False):
    """act3: straight into Act 3 with only what it asks for; what can only be had before is then lost for good."""
    flags, own, got, done, caravan, seen = set(), set(), set(), set(), 0, set()
    if act3:
        flags |= {"blackThreadWorld", "hasDash", "hasBrolly", "hasWalljump", "hasNeedolin", "hasHarpoonDash", "hasDoubleJump", "defeatedLastJudge", "defeatedLaceTower",
                  "BelltownGreeterHouseFullDlg", "bellShrineEnclave", "SeenFleatopiaEmpty", "HasMelodyArchitect", "HasMelodyConductor", "HasMelodyLibrarian"}
        done |= {w[6:] for w in AUTO["soulSnareReady"] if w.startswith("quest:")}; caravan = 3
        # had on the way: Lace's Silk Heart, Mooshka's fragment; Grishkin still gives the Flea Brew in Fleatopia (a step, not the item's spot)
        got |= {n for n, r in enumerate(ITEMS) if r[6] in ("defeatedLaceTower", "MetCaravanTroupeLeaderJudge") or r[7] == "Flea Brew"}
    def met(c):
        if act3 and c == "!blackThreadWorld": return False
        if c[0] == "!": return True if c.startswith(("!slots", "!hearts", "!fetched", "!int")) or (c[1:] in ("blackThreadWorld", "antMerchantKilled") or c.startswith("!taken")) else not met(c[1:])
        if c in AUTO: return all(map(met, AUTO[c]))
        k, _, v = c.partition(":")
        if not _: return c in flags
        if k == "room": return met(v)
        if k == "pre": return met(v)
        if k in ("via", "step", "late", "story", "avail", "relic", "int", "fetched", "metal", "bugs", "fare", "lock", "taken", "money", "points"): return True
        if k in ("quest", "on"): return v in done
        if k == "own": return v in own
        if k == "wishes": return sum(w in done for w in v.split(":")[1].split("/")) >= int(v.split(":")[0])
        if k == "have": return v.split(":")[1] in own
        if k == "caravan": return (caravan == int(v) if act3 else caravan >= int(v))
        if k == "fleas": return len(got & fleas) >= (len(fleas) if v == "all" else int(v))
        if k == "hearts": return sum("CollectedHeart" + h in flags for h in ("Flower", "Coral", "Hunter", "Clover")) >= int(v)
        if k == "tools": return sum(ITEMS[n][0] == "tool" for n in got) >= int(v)
        if k == "slots": return True
        if k in ("open", "act"): return False
        raise SystemExit("unknown condition: " + c)
    def rooms():
        todo, out = ["tut_01"], {"tut_01"}
        while todo:
            a = todo.pop()
            for b in exits.get(a, ()):
                if b not in out and all(map(met, need.get((a, b), []))): out.add(b); todo.append(b)
        return out
    turn = 0
    while True:
        turn += 1; new = []; here = rooms()
        for n, r in enumerate(ITEMS):
            if n in got or r[0] in ("gate", "lock") and not r[6].startswith("bellShrine") or r[14] not in here or not all(map(met, filter(None, r[13].split(",")))): continue
            got.add(n); own |= set(r[7].split("|")) - {""}; new.append(r[3])
            if r[6]: flags.add(r[6])
        for f, (s, c) in steps.items():
            if f not in flags and s in here and all(map(met, c)):
                flags.add(f); new.append("> " + f)
                if f.startswith("quest:"): done.add(f[6:])
                if f.startswith("CaravanTo"): caravan += 1 if f != "CaravanToAqueduct" or caravan == 2 else 0
        for w, (s, c) in boards.items():
            if w not in done and s in here and all(map(met, c)) and all(i in got for i in wishes[w]): done.add(w); new.append("wish " + w)
        for a, cat, pd, tools, c, *_ in buys:
            key = (pd, tools)
            if "," in a: a = next((r[10] for r in ITEMS if r[0] == "mapper" and r[14] in here), "")  # Shakra
            if key in seen or "WebShot" in tools or not a or (vendors.get(a) or next(r[14] for r in ITEMS if r[0] == "mapper" and r[10] == a)) not in here or not all(map(met, filter(None, c.split(",")))): continue
            seen.add(key); own |= set(tools.split(",")); new.append("shop " + (pd or tools))
            if pd: flags.add(pd)
        if not new: break
        if verbose: print(turn, len(here), "rooms:", ", ".join(new))
    here = rooms()
    shut = [a for a in here if exits.get(a) and "_maze_" not in a and all(b not in here or not all(map(met, need.get((a, b), []))) for b in exits[a] if b != a) and a != "tut_01"]
    if shut: print("NO WAY OUT (F11 would be empty there)", shut)
    left = [r for n, r in enumerate(ITEMS) if n not in got and (r[12] == "1" or r[12].startswith("need:"))]
    for r in left: print("NEVER", r[0], r[3], "|", r[14], "| room", r[14] in here, "| lacks", [c for c in filter(None, r[13].split(",")) if not met(c)])
    for f, (s, c) in steps.items():
        if f not in flags: print("NEVER step", f, s, s in here, [x for x in c if not met(x)])
    for w, (s, c) in boards.items():
        if w not in done: print("NEVER wish", w, s, s in here, [x for x in c if not met(x)], [ITEMS[i][3] for i in wishes[w] if i not in got])
    for b in buys:
        if (b[2], b[3]) not in seen and "WebShot" not in b[3]: print("NEVER shop", b)
    return not left


# F11 sends you fishing only where a reelbug bites at 12% or more: enough kinds for Scratch's 36 without a special lure
assert len({f.split("=")[0] for r in ITEMS if r[0] == "fish" for f in r[8][5:].split(",") if int(f.split("=")[1]) >= 12 and f.split("=")[2] == "0"}) >= 36

if __name__ == "__main__": sys.exit(0 if play("-v" in sys.argv, "-3" in sys.argv) else 1)
