"""Joins the raw extraction (scenes.json, map.json) into web/data/items.json + rooms.json and mod/items.tsv."""
import json, math, re, sys, os
RAW = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "..", "web", "data")
scenes = json.load(open(os.path.join(RAW, "scenes.json")))
gmap = json.load(open(os.path.join(RAW, "map.json")))
sizes = {k: v["size"] for k, v in scenes.items()}

AREA = {"Abyss":"El Abismo","Ant":"Marcha del Cazador","Aqueduct":"Conductos Putrefactos","Arborium":"Memorium","Belltown":"Campanilla","Blasted_Steps":"Escalones Ajados","Bone":"La Médula","Bonetown":"Valle Óseo","Clover":"Verdania","Cog":"Núcleo Mecánico","Coral_Caves":"Arenas de Karak","Cradle":"La Cuna","Crawl":"Gusaneras","Dock":"Muelles Profundos","Dust":"Camino del Pecador","Dust Maze":"Camino del Pecador (laberinto)","Greymoor":"Páramo Gris","Hang":"Altos Salones","Library":"Bóvedas Susurrantes","Peak":"Monte Fay","Shellwood":"Bosque Coraza","Slab":"La Losa","Song":"Cámaras Corales","Song_Gate":"Gran Vía Campana","Surface":"Superficie","Swamp":"Aguas Biliares","Tut":"Gruta de Musgo","Under":"Talleres Inferiores","Ward":"Ala Blanca","Weavehome":"Nido de Tejedora Atla","Wilds":"Campos Lejanos","Wisp":"Espesura de Fuegos Fatuos",
        # Sea of Sorrow (DLC)
        "Pharloom_Bay":"Bahía de Telalejana","Bay_Fort":"Fortaleza de los saqueadores","BlueIsland":"Gamorga","Galleon":"Bravilus",
        "Kelp_Forest":"Profundidades Ahogadas","Undersea":"Sotomar"}

ABIL_NAME = {"hasNeedleThrow": "Silkspear", "hasDash": "Swift Step (carrera)", "hasThreadSphere": "Thread Storm", "hasWalljump": "Cling Grip (agarre a paredes)",
             "hasSilkCharge": "Sharpdart", "hasHarpoonDash": "Clawline (garfio)", "hasSuperJump": "Silk Soar (supersalto)", "hasNeedolin": "Needolin",
             "hasBrolly": "Capa (planear)", "hasDoubleJump": "Faydown Cloak (doble salto)", "hasSilkBossNeedle": "Pale Nails", "hasChargeSlash": "Needle Strike (golpe de aguja)",
             "hasParry": "Cross Stitch (puntada cruzada)", "hasSilkBomb": "Rune Rage (furia rúnica)"}
# Things the game grants without a pickup (an NPC, a boss, a cutscene), placed where it grants them; read from each scene's FSMs:
# (scene, object that sets the flag, its position in the scene, PlayerData flag, hints, category, unlocked item (icon), name).
# Crests/skills carry their item, which the mod checks like a pickup. The Witch crest is given by the doctor behind Wisp_03's
# door, whose room the game map does not draw: the marker goes on that door. Sylphsong comes from Eva, next to her crest upgrade.
GRANTED = [("organ_01", "Phantom", [77.44, 104.24], "hasParry", ["boss"], "ability", "Parry", None),
           ("slab_10b", "Shrine First Weaver NPC", [38.49, 9.52], "hasSilkBomb", [], "ability", "Silk Bomb", None),
           ("wisp_03", "door1", [50.79, 5.92], None, ["reward"], "crest", "Witch", "Emblema de la Bruja"),
           ("peak_08b", "DJ Get Sequence", [279.5, 105.53], "hasDoubleJump", [], "ability", None, None),
           ("bone_east_umbrella", "Seamstress", [27.63, 8.37], "hasBrolly", [], "ability", None, None),
           ("room_pinstress", "Pinstress", [30.7, 7.31], "hasChargeSlash", [], "ability", None, None),
           ("belltown_shrine", "Boss Scene", [60.82, 17.69], "hasNeedolin", ["boss"], "ability", None, None),
           ("weave_10", "Eva (Crest Upgrade Shrine)", [92.0, 10.93], "HasBoundCrestUpgrader", [], "melody", None, "Canto de las sílfides"),
           ("tut_04", "Snail Shamans Set", [47.96, 6.74], "hasNeedolinMemoryPowerup", [], "melody", None, "Elegía de lo profundo"),
           ("belltown_basement", "Bone Beast NPC", [17.73, 95.22], "UnlockedFastTravelTeleport", ["bellEater"], "melody", None, "Llamada bestial"),
           ("cog_09", "puzzle cylinders", [29.86, 68.62], "HasMelodyArchitect", [], "melody", None, "Melodía de la Arquitecta"),
           ("hang_12", "Last Conductor NPC", [12.17, 8.1], "HasMelodyConductor", [], "melody", None, "Melodía del Director"),
           ("library_08", "Librarian", [29.49, 11.73], "HasMelodyLibrarian", [], "melody", None, "Melodía de la Guardiana"),
           # Saltservant Scratch (Saltbreak Manor, lower room) gives the Linecaster, and the memento once every reelbug is caught
           ("bay_mansion_interior", "Bay Mansion Attendant", [361.08, 42.62], None, [], "tool", "Linecaster", "Linecaster"),
           ("bay_mansion_interior", "Reelbug Board Groups", [355.73, 50.44], None, ["reward"], "memento", "Reelbug Memento", "Reelbug Memento")]
# Weaver shrine "Ability" enum (GlobalEnums.WeaverSpireAbility) read from each scene's FSM -> PlayerData bool + icon item.
SHRINE = {"mosstown_02": ("hasNeedleThrow", "Silk Spear"), "bone_east_05": ("hasDash", None), "greymoor_22": ("hasThreadSphere", "Thread Sphere"),
          "shellwood_10": ("hasWalljump", None), "crawl_05": ("hasSilkCharge", "Silk Charge"), "under_18": ("hasHarpoonDash", None),
          "abyss_08": ("hasSuperJump", None)}
CREST = {"chapel_wanderer": ("Wanderer", "Emblema del Errante"), "greymoor_20c": ("Reaper", "Emblema del Segador"), "ant_19": ("Warrior", "Emblema de la Bestia"),
         "under_20": ("Toolmaster", "Emblema del Arquitecto"), "tut_04": ("Spell", "Emblema del Chamán"), "tut_05": ("Spell", "Emblema del Chamán"),
         # Seafarer: its shell is in Bay_02's chapel until the pirate captain steals it (Bay_01_Boss); you bind it back in the fort.
         # (The Hatchery Rock shrine, Bay_Treasure_Island, is its upgrade: that rock has no room on the game map.)
         "bay_fort_08": ("Seafarer", "Emblema del Navegante")}
# Abilities a pickup needs that no object in its room tells (the wiki only says "recommended", but the F11 guide sent players there without it)
MANUAL_REQ = {"dock_08:Heart Piece": ["hasWalljump"]}
# Save flags met somewhere else before a pickup shows up: only the mod's F11 guide reads them (written as pre:<flag>), the hints already tell
MANUAL_PRE = {"bone_12:Ladybug Craft Pickup": ["spinnerDefeated"]}  # Loddie moves to the Marrow after the Widow
# only 3 Silk Hearts exist (wiki); the object in Bone_East_08 is never given, so it is skipped
CRAFT = {"wisp_06": ("tool", "Pimpillo", "Pimpilo"), "hang_09": ("tool", "Cogfly", "Cogwork Flier"), "bone_12": ("misc", "Tool Pouch", "Tool Pouch Pickup")}
SILK_HEART = {"bone_05": "defeatedBellBeast", "bone_05_boss": "defeatedBellBeast", "song_tower_01": "defeatedLaceTower", "ward_02": "wardBossDefeated"}
MAP_PD = {"Abyss Map": "HasAbyssMap", "Aqueduct Map": "HasAqueductMap", "Clover Map": "HasCloverMap", "Cog Map": "HasCogMap",
          "Cradle Map": "HasCradleMap", "Slab Map": "HasSlabMap", "Understore Map": "HasCitadelUnderstoreMap", "Weavehome Map": "HasWeavehomeMap",
          "Bay Kelp Cave Map": "HasBayKelpForestMap", "Bay Fort Map": "HasBayFortMap", "Blue Island Map": "HasBlueIslandMap", "BayGalleonMap": "HasBayGalleonMap"}
HINT = {"boss": "Aparece al derrotar al jefe de la sala", "arena": "Supera la arena de combate", "cage": "Está en una jaula: rómpela",
        "reward": "Recompensa de un evento o personaje", "hanging": "Cuelga de un hilo: golpéalo para que caiga", "sleeping": "Pulga dormida: despiértala",
        "barrel": "Dentro de un barril: rómpelo", "branches": "Atrapada entre ramas: córtalas", "blackthread": "Envuelta en seda negra", "sleepingAct3": "Pulga dormida: despiértala (en el Acto 3, envuelta en seda negra)",
        "chest": "Dentro de un cofre", "bellEater": "Derrota a la criatura que ataca la Vía Campana al viajar", "wall": "Tras una pared o suelo rompible"}


def words(s):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", s).lower()


def readable(cond):
    if cond.startswith("room:"): return "En esta sala se usa " + ABIL_NAME[cond[5:]]
    neg, b = cond.startswith("!"), cond.lstrip("!")
    if b == "blackThreadWorld": return "Antes del Acto 3" if neg else "Solo en el Acto 3"
    if b in ABIL_NAME: return ("Antes de conseguir " if neg else "Requiere ") + ABIL_NAME[b]
    m = re.match(r"(?i)defeated(.+)", b)
    if m: return ("Antes de derrotar a " if neg else "Tras derrotar a ") + words(m.group(1))
    return ("No: " if neg else "Condición: ") + words(b)


rooms = {}
for name, v in gmap.items():
    if isinstance(v["b"], list) and v["b"][2] > 0.05: rooms[name] = {"area": v["path"][1], "b": v["b"]}
    else:
        # no map sprite (shrines, small rooms): estimate from scene size; median map scale is 1/60.5 units, centred pivot
        sz = sizes.get(name.lower())
        if sz and sz[0]:
            w, h = sz[0] / 60.5, sz[1] / 60.5
            rooms[name] = {"area": v["path"][1], "b": [round(v["pos"][0] - w / 2, 3), round(v["pos"][1] - h / 2, 3), round(w, 3), round(h, 3)], "est": 1}
lower = {k.lower(): k for k in rooms}


def room_for(scene):
    if scene in lower: return lower[scene], rooms[lower[scene]]["b"]
    parts = [k for k in rooms if k.lower().startswith(scene + "_")]
    if not parts: return None, None
    xs = [rooms[p]["b"] for p in parts]
    x0 = min(b[0] for b in xs); y0 = min(b[1] for b in xs); x1 = max(b[0] + b[2] for b in xs); y1 = max(b[1] + b[3] for b in xs)
    return parts[0], [x0, y0, x1 - x0, y1 - y0]


def cat_from_item(name, klass):
    if klass.startswith("ToolItem"): return "tool"
    if klass == "CollectableRelic": return "relic"
    if klass == "CollectableItemMemento": return "memento"
    if name == "Crest Socket Unlocker": return "locket"
    if name.endswith("Map") and klass == "PlayerDataCollectable": return "map"  # also BayGalleonMap
    if name == "Tool Metal": return "craftmetal"
    if name == "Pale_Oil": return "paleoil"
    if name.startswith("Rosary_Set"): return "rosary"
    if name in ("Shard Pouch", "Great Shard"): return "shards"
    if "Key" in name: return "key"
    return "misc"


ONE_OFF = {"tool", "relic", "memento", "map", "crest", "ability", "melody"}  # unique items: "collected" = the game no longer offers it
items = []
for scene, sv in scenes.items():
    real = sv["scene"]
    granted = [{"c": "Granted", "go": go, "pos": p, "key": None, "req": ["blackThreadWorld"] if "bellEater" in h else [], "hint": h, "pd": pd, "cat": c, "icon": ic, "name": n}
               for s, go, p, pd, h, c, ic, n in GRANTED if s == scene]
    for e in sv["objs"] + granted:
        c, go = e["c"], re.sub(r" \(\d+\)$", "", e["go"])
        icon = pd = None
        if c == "CollectableItemPickup":
            n, k = e["item"]
            if k == "Quest": continue
            cat, name, icon, pd = cat_from_item(n, k), n.replace("_", " "), n, e.get("pd")
            if cat == "map": pd = MAP_PD.get(n, pd)
        elif c == "RestBench": cat, name = "bench", "Banco"
        elif c == "BellBench": cat, name = "bellway", "Estación de Vía Campana"
        elif c.startswith("RosaryCache"): cat, name = "rosary", "Alijo de rosarios"
        elif go == "Heart Piece": cat, name, icon = "mask", "Fragmento de máscara", "Heart Piece"
        elif go == "Silk Spool": cat, name, icon = "spool", "Fragmento de carrete", "Silk Spool"
        elif go == "Giant Flea Cage": cat, name, pd = "flea", "Pulga gigante", "uncagedGiantFlea"
        elif go.startswith(("Flea Rescue", "Lost Flea")): cat, name, pd = "flea", "Pulga perdida", "SavedFlea_" + real
        elif go == "Crest Get Shrine":
            icon, name = CREST.get(scene, (None, "Emblema")); cat = "crest"
        elif go == "Crest Upgrade Shrine": cat, name, icon = "crest", "Mejora del Emblema del Cazador", "Hunter_v3"
        elif go == "Shrine Weaver Ability":
            pd, icon = SHRINE.get(scene, (None, None)); cat = "ability"
            name = "Santuario: " + ABIL_NAME[pd] if pd else "Santuario tejedor"
        elif c == "Granted": cat, pd, icon, name = e["cat"], e["pd"], e["icon"], e["name"] or ABIL_NAME[e["pd"]]
        elif go == "Silk Needle Spell Get": cat, name, pd, icon = "ability", "Pale Nails", "hasSilkBossNeedle", "Silk Boss Needle"
        elif go == "Silk Heart" and scene != "bone_east_08": cat, name, pd, icon = "silkheart", "Corazón de seda", SILK_HEART.get(scene), "Silk Heart"
        elif go.startswith("Mapper"): cat, name = "mapper", "Shakra (mapas)"
        # crafting benches (Pimpillo, Cogfly) and Loddie's Tool Pouch prize, not Craftmetal
        elif go in ("Craft Pickup", "Ladybug Craft Pickup"): cat, name, icon = CRAFT[scene]
        else: continue
        size = sv["size"]; room, b = room_for(scene)
        if not size or not room or not size[0] or "IsDemoMode" in e["req"]: continue
        u, v = e["pos"][0] / size[0], e["pos"][1] / size[1]
        req = e["req"] + ["room:" + a for a in sv["room_abil"]]  # raw conditions; the web localises them, the mod gets readable()
        req += MANUAL_REQ.get(f'{scene}:{e["go"]}', [])
        items.append({"id": f'{scene}:{e["go"]}', "cat": cat, "name": name, "scene": real, "room": room, "area": rooms[room]["area"],
                      "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3),
                      "key": e["key"], "pd": pd, "icon": icon, "check": "item" if cat in ONE_OFF else None,
                      "req": req, "pre": MANUAL_PRE.get(f'{scene}:{e["go"]}', []), "hint": e["hint"]})

# Pickups that only exist until you own them: "before you get <this item>" tells the player nothing.
# (UnlockedBaySubmersible: Boatbug's moorings are a bench until the submersible replaces the boat.)
SELF = {"gotPickledRoachEgg", "HasSlabKeyC", "HasCradleMap", "collectedBayKelpPsalmCylinder", "UnlockedBaySubmersible"}
out = []
for i in items:
    # The game places one collectible as several objects, one per state (before/after a boss, Act 3, a re-entry copy...).
    # Same item at the same spot = one entry; only conditions shared by every copy are real requirements.
    twin = next((o for o in out if (o["scene"], o["cat"]) == (i["scene"], i["cat"]) and (
        (round(o["u"], 2), round(o["v"], 2)) == (round(i["u"], 2), round(i["v"], 2))
        or o["name"] == i["name"] and math.hypot(o["x"] - i["x"], o["y"] - i["y"]) < .6 and i["icon"] != "Bay Gull Egg")), None)  # 6 eggs, two side by side
    if twin:
        twin["req"] = [r for r in twin["req"] if r in i["req"]]
        twin["hint"] += [h for h in i["hint"] if h not in twin["hint"]]
    else: out.append(i)
for i in out:
    opp = lambda r: r[1:] if r[0] == "!" else "!" + r  # "x" and "!x" on one entry: true either way
    i["req"] = [r for r in i["req"] if opp(r) not in i["req"] and not (r[0] == "!" and r[1:] in SELF) and r != "room:" + str(i["pd"])]
    if {"sleeping", "blackthread"} <= set(i["hint"]):  # one flea, asleep until Act 3 wraps it in black silk
        i["hint"] = ["sleepingAct3" if h == "sleeping" else h for h in i["hint"] if h != "blackthread"]
    if any(re.search(r"(?i)defeated|killed", r) and r[0] != "!" for r in i["req"] + [i["pd"] or ""]):  # "after defeating X" already says it
        i["hint"] = [h for h in i["hint"] if h != "boss"]
json.dump({"areas": AREA, "rooms": rooms}, open(os.path.join(OUT, "rooms.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# Hero's Memento has a pickup in 4 Blasted Steps rooms, but Lost Garmond is fought (and drops it) in the one west of the Bellway
out = [i for i in out if i["name"] != "Memento Garmond" or i["id"].startswith("coral_43:")]
# the wiki has the Key of Apostate only in the Putrified Ducts; the copy in the Slab gauntlet room is a leftover
out = [i for i in out if i["id"] != "slab_16b:Collectable Item Pickup"]
# Seafarer: only the fort's shrine gives the crest (see CREST); the Dauntilus map is one map lying in three rooms: the first one counts
out = [i for i in out if i["id"] not in ("bay_02:Crest Get Shrine", "bay_ship_06:Map Inspect", "bay_ship_08:Map Inspect")
       and (i["id"], i["cat"]) != ("bay_fort_07:Collectable Item Pickup", "locket")]  # the fort's locket: saved as Bay_Fort_Sub's, where it lies
# this spot gives Dead Man's Purse, or the Shell Satchel in Steel Soul mode: either one counts
for i in out:
    if i["id"] == "crawl_01:Collectable Item Pickup - Satchel": i["name"], i["icon"] = "Dead Mans Purse", "Dead Mans Purse|Shell Satchel"
# Ability gates: one marker per room and ability, at its centre (Clawline anchors, Needolin weaver doors, Drifter's Cloak updrafts), from extract.py.
# Not part of the 100%: they tell you which ability a room asks for, and hide in the mod once you have it.
for scene, sv in scenes.items():
    base = scene  # state copies of a room (aqueduct_05_caravan, _festival, _pre): the room without the suffix
    while not room_for(base)[0] and "_" in base: base = base.rsplit("_", 1)[0]
    room, b = room_for(base)
    if not room: continue
    gates = {k: v for k, v in sv.get("gates", {}).items() if k != "hasHarpoonDash"}  # old scenes.json: HarpoonHook was flies and pods too
    if "hasHarpoonDash" in sv.get("room_abil", []): gates["hasHarpoonDash"] = None  # Clawline anchors ("Harpoon Ring")
    for pd in gates:
        if any(i["cat"] == "gate" and i["room"] == room and i["pd"] == pd for i in out): continue
        u = v = 0.5  # the room's centre: Clawline anchors and updrafts are all over the room (one anchor's place read as "use it here")
        if pd == "hasNeedolin" and sv["size"] and room_for(scene)[0]:  # a weaver door is one door: mark it where it is
            u, v = sv["gates"][pd][0] / sv["size"][0], sv["gates"][pd][1] / sv["size"][1]
            x, y = b[0] + u * b[2], b[1] + v * b[3]  # a door between two rooms is in both scenes: one ring
            if any(i["cat"] == "gate" and i["pd"] == pd and abs(i["x"] - x) < 0.5 and abs(i["y"] - y) < 0.5 for i in out): continue
        out.append({"id": f"{scene}:gate:{pd}", "cat": "gate", "name": ABIL_NAME[pd], "scene": sv["scene"], "room": room, "area": rooms[room]["area"],
                    "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3),
                    "key": None, "pd": pd, "icon": None, "check": None, "req": [pd], "hint": []})
# Bell shrines: rung with the Needolin (bsscan.py found each one's PlayerData bool). Needolin gates that hide once that shrine is rung.
SHRINES = {"bellshrine": "bellShrineBoneForest", "bellshrine_02": "bellShrineGreymoor", "bellshrine_03": "bellShrineShellwood",
           "bellshrine_05": "bellShrineWilds", "belltown_shrine": "bellShrineBellhart", "bellshrine_enclave": "bellShrineEnclave"}
for scene, pd in SHRINES.items():
    room, b = room_for(scene)
    if not room: print("no room for", scene); continue
    out.append({"id": f"{scene}:gate:{pd}", "cat": "gate", "name": ABIL_NAME["hasNeedolin"], "scene": scenes[scene]["scene"], "room": room, "area": rooms[room]["area"],
                "u": 0.5, "v": 0.5, "x": round(b[0] + 0.5 * b[2], 3), "y": round(b[1] + 0.5 * b[3], 3),
                "key": None, "pd": pd, "icon": "Ability Needolin", "check": None, "req": ["hasNeedolin"], "hint": []})
# Gates with no object to find (a wall too high without Cling Grip, a gap without the double jump...): spots the player
# reported with F8 (it logs scene and hero position), in manual_gates.json. A marker at that exact spot.
for e in json.load(open(os.path.join(HERE, "manual_gates.json"))):
    sv = scenes[e["scene"]]; room, b = room_for(e["scene"]); size = sv["size"]
    u, v = e["pos"][0] / size[0], e["pos"][1] / size[1]
    out.append({"id": f'{e["scene"]}:gate:{e["pd"]}:{e["pos"][0]:.0f}', "cat": "gate", "name": ABIL_NAME[e["pd"]], "scene": sv["scene"], "room": room,
                "area": rooms[room]["area"], "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3),
                "key": None, "pd": e["pd"], "icon": None, "check": None, "req": [e["pd"]], "hint": []})
# Bone_04's Rock Roller moves to Bone_06 once the Bone_03 trapdoor is open: one bug, two spots, one "pd" for both.
# Wish targets that lie in the world (Rock Rollers, Shell Flowers): "misc", so shown only while the wish is in progress
# (quests.py links them to it by icon) or with F7; hidden once killed or picked up (their PersistentBoolItem; "nokey": NPCs
# and berry-carrying aspids save nothing, so they show until the wish is done).
for e in json.load(open(os.path.join(HERE, "quest_spots.json"))):
    sv = scenes[e["scene"]]; room, b = room_for(e["scene"]); size = sv["size"]
    u, v = e["pos"][0] / size[0], e["pos"][1] / size[1]
    out.append({"id": f'{e.get("keyscene", e["scene"]).lower()}:{e["go"]}', "cat": "misc", "name": e["item"], "scene": sv["scene"], "room": room,
                "area": rooms[room]["area"], "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3),
                "key": None if e.get("nokey") else [e.get("keyscene", sv["scene"]), e["go"]], "pd": e.get("pd"), "icon": e["item"], "check": None, "req": [], "hint": [], **({"quest": e["quest"]} if "quest" in e else {})})
# Key-locked doors (lockscan.py): one marker per door, on the lock. Not part of the 100%; hidden once the door is open
# (its scene save flag, or the PlayerData bool when the door has no flag of its own).
for scene, locks in json.load(open(os.path.join(RAW, "locks.json"))).items():
    sv = scenes[scene]; room, b = room_for(scene); size = sv["size"]
    for e in locks:
        if not e["flag"] and not e.get("pd"): continue  # the boss-arena hatch's way back: same lock as the way in
        if any(i["cat"] == "lock" and i["scene"] == sv["scene"] and abs(i["pos"][0] - e["pos"][0]) < 6 and abs(i["pos"][1] - e["pos"][1]) < 6 for i in out): continue  # a cell door with a lock on each side
        u, v = e["pos"][0] / size[0], e["pos"][1] / size[1]
        out.append({"id": f'{scene}:lock:{e["go"].split("/")[-1]}', "cat": "lock", "name": e["key"], "scene": sv["scene"], "room": room, "area": rooms[room]["area"],
                    "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3), "pos": e["pos"],
                    "key": e["flag"], "pd": e.get("pd"), "icon": e["key"], "check": None, "req": [], "hint": []})
for i in out: i.pop("pos", None)
# Bone_10's locket only appears in Act 3 when Rock Rollers was never done: it is that wish's reward, not a locket of its own
# A weaver door saves nothing when opened: hide it once the room behind it was visited (the nearest exit to the door, tpscan.py).
# Doors in the middle of a room (Abyss_12, Aqueduct_05, Mosstown_02, Peak_08b, Shellwood_10, Greymoor_15b) have no such room: they stay.
BEHIND = {"Abyss_05": "Abyss_08", "Bone_East_14b": "Bone_East_Weavehome", "Crawl_03": "Crawl_05", "Shadow_09": "Shadow_Weavehome",
          "Tut_01b": "Weave_04", "Weave_02": "Weave_04", "Weave_12": "Weave_02"}
for i in out:
    if i["cat"] == "gate" and i["pd"] == "hasNeedolin" and i["scene"] in BEHIND: i["check"] = "visited:" + BEHIND[i["scene"]]
out = [i for i in out if i["id"] not in ("bone_10:Collectable Item Pickup Locket", "peak_10:gate:hasNeedolin")]  # peak_10: inactive song gate (Song_Gate_set off), not in the wiki
# Fishing spots (fishing.py): one marker per room and catch list, on the water's surface. Not part of the 100%; "fish" = each
# reelbug the spot can give: [item, % chance, lure needed (1 lava, 2 lifeblood, 0 none)]. Lava pools need the Lava Lure.
F = json.load(open(os.path.join(RAW, "fishing.json")))
FG, FB, FI = F["groups"], F["bugs"], F["items"]


def catches(e):
    out = {}
    for gid, share in ((e["group"], 1 - (e["chance"] if e["persist"] else 0)), (e["persist"], e["chance"])):
        g = FG.get(str(gid))
        if not g or not share or g["name"].startswith("Test"): continue
        lava = g["name"].startswith("Lava")
        tot = sum(p for p, _ in g["bugs"]) or 1
        for p, b in g["bugs"]:
            if b in FB and FB[b]["item"] in FI:
                n = FI[FB[b]["item"]]["name"]; o = out.setdefault(n, [n, 0, 1 if lava else max(FB[b]["lure"], 0)])
                o[1] += 100 * share * p / tot
    return sorted(([n, max(1, round(p)), l] for n, p, l in out.values()), key=lambda c: -c[1])


for scene, spots in sorted(F["spots"].items()):
    base = scene
    while not room_for(base)[0] and "_" in base: base = base.rsplit("_", 1)[0]
    room, b = room_for(base); sv = scenes.get(scene)
    if not room or not sv or not sv["size"] or not sv["size"][0]: continue
    for e in spots:
        c = catches(e)
        if not c or any(i["cat"] == "fish" and i["room"] == room and i["fish"] == c for i in out): continue
        u, v = e["pos"][0] / sv["size"][0], (e["pos"][1] + e["h"] / 2) / sv["size"][1]
        u, v = min(max(u, 0), 1), min(max(v, 0), 1)
        region = F["regions"].get(FI[next(k for k, x in FI.items() if x["name"] == c[0][0])]["region"], {}).get("hint")
        out.append({"id": f"{scene}:fish:{len([i for i in out if i['cat'] == 'fish' and i['scene'] == sv['scene']])}", "cat": "fish", "name": "Reelbugs",
                    "scene": sv["scene"], "room": room, "area": rooms[room]["area"], "u": round(u, 4), "v": round(v, 4),
                    "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3), "key": None, "pd": None, "icon": c[0][0],
                    "check": "fish:" + ",".join(f"{n}={p}={l}" for n, p, l in c), "req": [], "hint": [], "fish": c, "region": region})
# two pickups can share a scene and object name (Weavenest Cindril): the later ones get "#2"... so saved progress stays apart
seen = {}
for i in out:
    n = seen[i["id"]] = seen.get(i["id"], 0) + 1
    if n > 1: i["id"] += f"#{n}"
# Counts for the game's completion % (107% with Sea of Sorrow; hollowknight.wiki "Completion (Silksong)"): tools, silk skills,
# abilities (not the two cloaks), crests (not the Hunter crest upgrades), mask shards, spool fragments, silk hearts, needle upgrades
# (pale oil), Sylphsong, Loddie's Tool Pouch. Not: fleas, lockets, relics, mementos, maps, craftmetal, keys, fishing, wish objectives.
def counts(i):
    c = i["cat"]
    if c == "ability": return i["pd"] not in ("hasBrolly", "hasDoubleJump")
    if c == "crest": return i["icon"] != "Hunter_v3"
    if c == "melody": return i["pd"] == "HasBoundCrestUpgrader"
    if c == "misc": return i["icon"] == "Tool Pouch Pickup"
    return c in ("mask", "spool", "tool", "silkheart", "paleoil")


# Not in the % but needed for something that is (hollowknight.wiki): all fleas -> the Flea Caravan's Pale Oil (last needle upgrade);
# craftmetal -> tools; keys -> doors with items behind; both cloaks -> getting around; Elegy of the Deep -> memories (Everbloom...);
# the Architect, Conductor and Librarian melodies -> the Cradle (Act 3). Kept by F11 and tagged with why.
def need(i):
    if i["cat"] in ("gate", "lock"): return None  # map hints, not items
    if i["cat"] in ("flea", "craftmetal", "key"): return i["cat"]
    if i["pd"] in ("hasBrolly", "hasDoubleJump"): return "move"
    if i["pd"] == "hasNeedolinMemoryPowerup": return "elegy"
    if i["pd"] in ("HasMelodyArchitect", "HasMelodyConductor", "HasMelodyLibrarian"): return "cradle"
    return None


for i in out: i["pct"] = counts(i); i["need"] = None if i["pct"] else need(i)
json.dump(out, open(os.path.join(OUT, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# Mod data: positions local to the Game_Map_Hornet root (its prefab position is subtracted).
RX, RY = -394.048, 66.756
with open(os.path.join(HERE, "..", "mod", "items.tsv"), "w", encoding="utf-8", newline="\n") as f:
    for i in out:
        key = i["key"] or ["", ""]
        f.write("\t".join([i["cat"], f'{i["x"] - RX:.3f}', f'{i["y"] - RY:.3f}', i["name"], key[0], key[1], i["pd"] or "",
                           i["icon"] or "", i["check"] or "", " · ".join(dict.fromkeys([HINT[h] for h in i["hint"]] + [readable(x) for x in i["req"]])), i["area"], i["room"], "1" if i["pct"] else "need:" + i["need"] if i["need"] else "", ",".join(i["req"] + ["pre:" + x for x in i.get("pre", [])]), i["scene"].lower()]) + "\n")
# Room graph for the F11 guide (transitions.py): "s" scene -> map position of scene point (0,0) and units per scene unit,
# "e" exit from a scene to another, with the exit's map position.
TR = json.load(open(os.path.join(RAW, "transitions.json")))
with open(os.path.join(HERE, "..", "mod", "graph.tsv"), "w", encoding="utf-8", newline="\n") as f:
    xf = {}
    for scene in sorted(set(TR) | {e["to"].lower() for v in TR.values() for e in v}):
        base = scene
        while not room_for(base)[0] and "_" in base: base = base.rsplit("_", 1)[0]
        room, b = room_for(base); sz = (scenes.get(scene) or {}).get("size")
        if not room or not sz or not sz[0] or not sz[1]: continue
        xf[scene] = (b[0] - RX, b[1] - RY, b[2] / sz[0], b[3] / sz[1])
        f.write(f"s\t{scene}\t{xf[scene][0]:.3f}\t{xf[scene][1]:.3f}\t{xf[scene][2]:.5f}\t{xf[scene][3]:.5f}\n")
    for scene, exits in sorted(TR.items()):
        if scene not in xf: continue
        x0, y0, sx, sy = xf[scene]
        for e in exits:
            if e["to"].lower() != scene: f.write(f'e\t{scene}\t{e["to"].lower()}\t{x0 + e["pos"][0] * sx:.3f}\t{y0 + e["pos"][1] * sy:.3f}\n')
    # scene changes made by scripts (boats, lifts, the Sinner's Road maze, memories: special_links.py), both ways, from the room's centre
    SL = json.load(open(os.path.join(RAW, "special_links.json"))) if os.path.exists(os.path.join(RAW, "special_links.json")) else {}
    have = {(a, e["to"].lower()) for a, v in TR.items() for e in v}
    for a, tos in sorted(SL.items()):
        for b in {t.lower() for t in tos} - {a}:
            for u, w in ((a, b), (b, a)):
                if (u, w) in have or u not in xf or w not in xf: continue
                have.add((u, w)); x0, y0, sx, sy = xf[u]; sz = scenes[u]["size"]
                f.write(f"e\t{u}\t{w}\t{x0 + sz[0] / 2 * sx:.3f}\t{y0 + sz[1] / 2 * sy:.3f}\n")
with open(os.path.join(HERE, "..", "mod", "areas.tsv"), "w", encoding="utf-8", newline="\n") as f:  # map room -> zone folder, for the F9 panel
    for n, r in sorted(rooms.items()): f.write(f'{n.lower()}\t{r["area"]}\n')
import collections
print(len(rooms), "rooms", len(out), "items", collections.Counter(i["cat"] for i in out))
print("sin forma de detectar recogido:", collections.Counter(i["cat"] for i in out if not (i["key"] or i["pd"] or i["check"])))
