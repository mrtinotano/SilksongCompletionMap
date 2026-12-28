# a room cut in two by a gate: below y (scene units) the hero is in "<scene>_low", which only the listed neighbours
# reach through doors below y; the gate opens from above (drop through) or, with up, from below (climb through)
# scene: (y, neighbours, gate spot, x or None: the low part ends there on the right, up)
LOW_PART = {"song_11": (61.0, ["song_05", "song_10", "song_13"], (24.0, 61.0), None, False),  # trapdoor, lever above it
            "library_03": (38.0, ["song_20"], (16.0, 40.0), 25.0, False),  # the Pale Oil is on the floor above, reached from library_01
            "greymoor_06": (137.0, ["greymoor_05", "greymoor_07", "greymoor_10", "wisp_03"], (14.5, 137.0), None, False),  # the tower's
            # hatch, lever above it: its top (flea, way to Wisp Thicket) is reached from greymoor_11
            "arborium_01": (55.0, ["song_25", "arborium_04", "arborium_02", "arborium_09"], (24.0, 55.0), None, False),  # vines cut from above
            "shadow_01": (135.5, ["shadow_14", "shadow_15", "shadow_16", "shadow_26"], (50.0, 135.5), None, False),  # plank hatch, rope above
            "coral_35b": (106.3, ["coral_23", "coral_24", "coral_35", "coral_40", "coral_41"], (9.0, 106.0), None, False),  # bridge, broken
            # by a stalactite hit from above it: the first way up is round by coral_24, coral_26 and coral_44
            "library_12": (95.5, ["library_11", "library_12b"], (28.0, 96.0), None, True),  # floor that breaks from below only
            "library_02": (22.0, ["song_20b", "library_01", "cog_06"], (87.8, 22.4), None, True)}  # gate whose levers are below it
GATE_OPEN = {"coral_35b": "open:Coral_35b/Stalactite Group Top",
             "library_12": "open:Library_12/One Way Wall",
             "shadow_01": "open:Shadow_01/drop_planks",
             "arborium_01": "open:Arborium_01/Moss Vine Cluster",
             "greymoor_06": "open:Greymoor_06/belltown_lever_drop_plat"}  # once its lever is hit, the gate can be passed the other way too
# node -> a part of a room that walls shut off: the room, the part's neighbours, boxes (scene units) where the hero is in it, and
# neighbours that only lead in, with what that takes
WALLED = {"under_13_west": ("under_13", ["under_10", "under_11", "under_22", "under_18"],  # behind the shaft's walls; its bridge
                       [(-5, 22, 13.4, 105), (-5, 72, 17.5, 88), (36.3, 62, 60, 90)],  # is lowered from the Clawline room's side
                       {"under_18": "hasHarpoonDash"}),
          # passages either side of the Far Fields' tall shaft, their gates and the bridge between them worked from the passages
          "bone_east_11_cross": ("bone_east_11", ["ant_09", "bone_east_24"], [(-5, 112, 8, 122), (31.5, 112, 46, 122)], {}),
          "peak_01_spool": ("peak_01", ["slab_13"], [(89, 140, 101, 189), (78.5, 189.5, 95, 197)], {}),  # nook shut off from
          "shadow_20_low": ("shadow_20", ["shadow_04"], [(100, -5, 180, 10.2), (-5, -5, 100, 17.5), (-5, 17.5, 28, 35)], {}),  # under a plank hatch
          "library_08_nook": ("library_08", ["library_07"], [(92.9, 14, 117, 25.5), (104, 25.5, 117, 39)], {}),  # solid wall, only from library_07
          # the way across from the Grand Bellway: its lever puts a bridge through the lift shaft, never a way into it
          "library_11_vent": ("library_11", ["bellway_city", "library_12"], [(-5, 232.5, 45, 242), (22.5, 150, 45, 245)], {}),
          # the shaft beside the Terminus, from the Threefold Melody's lift up to the Cradle; its top hatch only lets you drop in
          "tube_hub_shaft": ("tube_hub", ["song_tower_01", "cradle_01", "cradle_03"], [(-5, -40, 37, 145)], {"cradle_03": "hasNeedolin"}),
          "arborium_04_bench": ("arborium_04", ["arborium_01_low"], [(-5, -5, 21, 25)], {}),  # behind vines cut from the right
          "peak_01_upper": ("peak_01", ["slab_15", "slab_16"], [(89.2, 207, 101, 290)], {})}  # the mountain, only the Slab leads in
# node -> the spot of the hatch between it and the rest of its room: free to go in, out only once it is open
HATCH = {"tube_hub_shaft": ((36.3, 43.8), "open:Tube_Hub/Understore Lever", True),  # True: the lever is on the node's side, free to go out
         "bone_east_11_cross": ((20, 116), "open:Bone_East_11/Bone East 11 Cross Over Group", True),
         "arborium_04_bench": ((20.5, 8), "open:Arborium_04/Moss Vine Cluster"),
         "shadow_20_low": ((157.5, 10.5), "open:Shadow_20/drop_planks_horizontal")}  # its rope is cut from above

# the way round inside one room, for the dots to follow it: node -> room, boxes where the hero is in it, and the ways on
# (node or room, spots in scene units). The Deep Docks spool is behind a door that only opens from its side (wiki)
INNER = {"dock_03c_in1": ("dock_03c", [(62, -10, 98, 52), (98, -10, 121, 15)],  # lava cavern
                          [("dock_03c", [(97, 55), (75, 8)]), ("dock_03c_in2", [(117, 16)])]),
         "dock_03c_in2": ("dock_03c", [(111, 15, 136, 46)], [("dock_03c_in1", [(117, 16)]), ("dock_03c_in3", [(127, 18)])]),
         "dock_03c_in3": ("dock_03c", [(125, -10, 157, 15), (136, 15, 157, 22)], [("dock_03c_in2", [(127, 18)]), ("dock_03c_in4", [(153, 23)])]),
         "dock_03c_in4": ("dock_03c", [(146, 22, 160, 46)], [("dock_03c_in3", [(153, 23)]), ("dock_03c_spool", [(153, 47)])]),
         "dock_03c_spool": ("dock_03c", [(125.5, 46, 162, 66)], [("dock_03c_in4", [(153, 47)]), ("dock_03c", [(125, 55)])]),
         # the vaults' piston shaft: shut until a plate at the bottom is pressed, the whole way round; then an updraft leads up it
         "library_07_in1": ("library_07", [(26.5, 87, 71, 124)], [("library_07", [(38.7, 124.5)]), ("library_07_in2", [(67, 88)])]),
         "library_07_in2": ("library_07", [(52, 52, 78, 87)], [("library_07_in1", [(67, 88)]), ("library_07_in3", [(69, 51)])]),
         "library_07_in3": ("library_07", [(41, -5, 78, 52)], [("library_07_in2", [(69, 51)]), ("library_07_in4", [(41.5, 61)]), ("shadow_22", [(59, 0), (67.5, 0), (75, 0)])]),
         "library_07_in4": ("library_07", [(26.5, 57, 42, 85)], [("library_07_in3", [(41.5, 61)]), ("library_07_in5", [(16, 78.5)])]),
         "library_07_in5": ("library_07", [(5, 40, 16, 88), (16, 40, 39, 51)], [("library_07_in4", [(16, 78.5)]), ("library_07_plate", [(34.5, 44)]), ("library_09", [(24, 171.6)])]),
         "library_07_plate": ("library_07", [], [("library_09", [(24, 171.6)])]),
         # outside the Organ, under its roof: up there (flea) the way is through the Organ (wiki)
         "dust_09_low": ("dust_09", [(-5, -5, 190, 22)], [("organ_01", [(105.1, 7.2)]), ("shadow_04", [(180, 8)])]),
         # the Memorium spool: down the shaft on the left, right, and back left underneath
         "arborium_09_in1": ("arborium_09", [(20.5, 55, 27, 97)], [("arborium_09", [(24, 98)]), ("arborium_09_in2", [(24.5, 52)])]),
         "arborium_09_in2": ("arborium_09", [(16, 41, 66, 55)], [("arborium_09_in1", [(24.5, 52)]), ("arborium_09_in3", [(56, 41)])]),
         "arborium_09_in3": ("arborium_09", [(51, 25, 66, 41)], [("arborium_09_in2", [(56, 41)]), ("arborium_09_spool", [(48, 32.5)])]),
         "arborium_09_spool": ("arborium_09", [(15, 29.5, 51, 37)], [("arborium_09_in3", [(48, 32.5)]), ("arborium_09", [(23.5, 28)])])}
INNER_IN = {"library_07": ("library_07_in1", [(38.7, 124.5)]), "arborium_09": ("arborium_09_in1", [(24, 98)]), "dock_03c": ("dock_03c_in1", [(97, 55), (75, 8)])}  # room -> its first inner node


# The Undersea: Boatbug's boat links the islands (its spot in each, the ferry's GameObject), but only sails to those already seen
# through a telescope, for a fare (geo) each; the way back to the bay is free and there is none between islands. The Seaswimmer takes over later (wiki, and the game's DiscoveredLocation_* flags)
BOAT = {"bay_01": (149.7, 11.9), "bay_island_twins": (139.5, 8.1), "bay_island_clam": (285.2, 8.1), "bay_island_tavern": (244.5, 8.1),
        "bay_island_test": (247.2, 8.1), "bay_fort_01": (328.4, 8.1), "bay_mansion": (301.8, 8.1), "bay_raft": (316.9, 8.1), "bay_island": (196.5, 8.0)}
SEA = [("bay_fort_", "DiscoveredLocation_Fort"), ("bay_mansion", "DiscoveredLocation_Mansion"), ("bay_island_test", "DiscoveredLocation_Reef"),
       ("bay_raft", "DiscoveredLocation_Raft"), ("bay_island_pillars", "UnlockedBaySubmersible,DiscoveredLocation_Pillars"),
       ("bay_island_twins", ""), ("bay_island_clam", ""), ("bay_island_tavern", ""),
       ("bay_island", "DiscoveredLocation_Blue,pickedUpLightningBulb"), ("bay_armada", "DiscoveredLocation_Armada"), ("bay_ship_", "DiscoveredLocation_Armada"),
       ("bay_cave_", "UnlockedBaySubmersible,DiscoveredLocation_DeepCave"), ("bay_submersible", "UnlockedBaySubmersible"), ("bay_treasure_island", "UnlockedBaySubmersible")]

FARE = {"bay_island_twins": 25, "bay_island_clam": 30, "bay_island_tavern": 15, "bay_island_test": 30, "bay_raft": 20, "bay_fort_01": 60, "bay_mansion": 45, "bay_island": 70}  # (wiki)


def island(scene): return next(((k, need) for k, need in SEA if scene.startswith(k)), ("", ""))


def sea(lines, xf):
    """The boat's trips, and what each island asks for before you can land on it."""
    links = {(a, b) for a in BOAT for b in BOAT if a != b}
    trips = {(a, b) for a, b in links if "bay_01" in (a, b)}
    lines = [l for l in lines if not (l[0] in "eg" and tuple(l.split("\t")[1:3]) in links)
             and not (l.startswith("g\tbay_") and l.split("\t")[2].startswith("bay_") and (island(l.split("\t")[1])[0] != island(l.split("\t")[2])[0] or l.startswith("g\tbay_island\tbay_island_basement_03\t")))]
    # gulls name Bay_Fort_12 in their scripts, that is no way there: only its real doors stay
    lines = [l for l in lines if not (l[0] in "eg" and "bay_fort_12" in l.split("\t")[1:3] and not {"bay_fort_06", "bay_fort_08"} & set(l.split("\t")[1:3]))]
    for a, b in sorted(trips):
        (x, y), (x0, y0, sx, sy) = BOAT[a], xf[a]
        lines.append(f"e\t{a}\t{b}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}")
    ways = sorted({tuple(l.split("\t")[1:3]) for l in lines if l.startswith("e\t")})
    # any other crossing is the Seaswimmer's
    need = {(a, b): ",".join(dict.fromkeys(filter(None, [*island(b)[1].split(","), f"fare:{FARE[b]}" if (a, b) in trips and b in FARE else "" if (a, b) in trips else "UnlockedBaySubmersible"])))
            for a, b in ways if island(b)[0] and island(a)[0] != island(b)[0] or (a, b) == ("bay_island", "bay_island_basement_03")}
    lines += [f"g\t{a}\t{b}\t{q}" for (a, b), q in need.items() if q]
    return [l for l in lines if not l.startswith("g\tbay_fort_08\tbay_fort_15\t")] + ["g\tbay_fort_08\tbay_fort_15\tlock:Bay_Fort_08/bay_simple_key_gate"]  # the door to the Manor's telescope


def split(path):
    own = {f"s\t{sc}_low" for sc in LOW_PART} | {f"e\t{sc}\t{sc}_low" for sc in LOW_PART} | {f"e\t{sc}_low\t{sc}" for sc in LOW_PART} | {f"g\t{a}\t{b}" for sc in GATE_OPEN for a, b in ((sc, sc + "_low"), (sc + "_low", sc))}
    own |= {f"{k}\t{a}\t{b}" for n in HATCH for a, b in ((n, WALLED[n][0]), (WALLED[n][0], n)) for k in "eg"}
    own |= {f"s\t{n}" for n in WALLED} | {f"g\t{a}\t{n}" for n, w in WALLED.items() for a in w[3]}
    ways = [(n, w[0], to, at) for n, w in INNER.items() for to, at in w[2]] + [(sc, sc, to, at) for sc, (to, at) in INNER_IN.items()]
    own |= {f"s\t{n}" for n in INNER} | {f"e\t{a}\t{b}" for a, _, b, _ in ways}
    lines = [l for l in open(path, encoding="utf-8").read().splitlines()  # idempotent: drop an earlier split's own lines
             if not l.startswith(("l\t", "r\t")) and "\t".join(l.split("\t")[:3 if l[0] in "eg" else 2]) not in own]
    xf = {p[1]: list(map(float, p[2:6])) for p in (l.split("\t") for l in lines) if p[0] == "s"}
    out = []
    for l in lines:
        p = l.split("\t")
        for sc, (y, nb, _, _x, _u) in LOW_PART.items():
            if p[0] == "e" and ((p[1] == sc and p[2] in nb) or (p[2] == sc and p[1] in nb)) and float(p[4]) < xf[sc][1] + y * xf[sc][3]:
                p[1 if p[1] == sc else 2] = sc + "_low"
        for sc, (_, nb, *_r) in LOW_PART.items():  # what a door needs, it needs from the low part too
            if p[0] == "g" and ((p[1] == sc and p[2] in nb) or (p[2] == sc and p[1] in nb)):
                g = "\t".join(x + "_low" if x == sc else x for x in p)
                if g not in lines: out.append(g)
        for node, (sc, nb, _, only_in) in WALLED.items():
            if p[0] == "e" and p[1] == sc and p[2] in nb: p[1] = node
            if p[0] == "e" and p[2] == sc and p[1] in nb: p[2] = node
            if p[0] == "e" and p[1] == node and p[2] in only_in: p = []; break
        if p: out.append("\t".join(p))
    for sc, (y, nb, (gx, gy), xm, up) in LOW_PART.items():
        x0, y0, sx, sy = xf[sc]
        out.append(f"s\t{sc}_low\t{x0:.3f}\t{y0:.3f}\t{sx:.5f}\t{sy:.5f}")
        out.append(f"l\t{sc}\t{y}\t{sc}_low" + (f"\t{xm}" if xm else ""))
        a, b = (sc + "_low", sc) if up else (sc, sc + "_low")
        out.append(f"e\t{a}\t{b}\t{x0 + gx * sx:.3f}\t{y0 + gy * sy:.3f}")
        if sc in GATE_OPEN: out += [f"e\t{b}\t{a}\t{x0 + gx * sx:.3f}\t{y0 + gy * sy:.3f}", f"g\t{b}\t{a}\t{GATE_OPEN[sc]}"]
    for node, (sc, _, boxes, only_in) in WALLED.items():
        out.append("\t".join([f"s\t{node}"] + next(l for l in lines if l.startswith(f"s\t{sc}\t")).split("\t")[2:]))
        out += [f"r\t{sc}\t{node}\t" + "\t".join(map(str, b)) for b in boxes] + [f"g\t{a}\t{node}\t{q}" for a, q in only_in.items()]
        if node in HATCH:
            ((gx, gy), flag, *back), (x0, y0, sx, sy) = HATCH[node], xf[sc]
            out += [f"e\t{a}\t{b}\t{x0 + gx * sx:.3f}\t{y0 + gy * sy:.3f}" for a, b in ((sc, node), (node, sc))] + [f"g\t{sc}\t{node}\t{flag}" if back else f"g\t{node}\t{sc}\t{flag}"]
    for node, (sc, boxes, _) in INNER.items():
        out.append("\t".join([f"s\t{node}"] + next(l for l in lines if l.startswith(f"s\t{sc}\t")).split("\t")[2:]))
        out += [f"r\t{sc}\t{node}\t" + "\t".join(map(str, b)) for b in boxes]
    for a, sc, b, at in ways:
        x0, y0, sx, sy = xf[sc]
        out += [f"e\t{a}\t{b}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}" for x, y in at]
    out = sea(out, xf)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")


if __name__ == "__main__":
    import os, sys
    split(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "mod", "graph.tsv"))
