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
           ("greymoor_24", "Caravan Lech Strung Up", [76.09, 15.68], "CaravanLechSaved", [], "flea", None, "Pulga perdida"),  # Kratt, a flea for the wiki's count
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
# Pickups in a room with Clawline anchors that are reached without them (players got them without the Clawline)
ROOM_ABIL_UNUSED = {"dock_03:Collectable Item Pickup"}  # Craftmetal chest in the Deep Docks
MANUAL_REQ = {"greymoor_24:Caravan Lech Strung Up": ["hasWalljump"],  # above Halfway Home (wiki)
              "ward_01:Silk Spool": ["pre:collectedWardKey"],  # under the lift the Ward Key opens
              "ward_02:Silk Heart": ["pre:collectedWardBossKey"],  # the Unravelled, down the sluice the Surgeon's Key opens (wiki)
              "song_09:Heart Piece": ["pre:defeatedCogworkDancers", "via:cog_05"],  # after the Cogwork Dancers (wiki), its gate opens from the cog_05 side
              "library_13:Dazzle Bind Upgraded": ["pre:defeatedTormentedTrobbio"],  # second mirror: Tormented Trobbio, Act 3 (wiki)
              "song_11:Flea Rescue Sleeping": ["hasDoubleJump"],  # past the breakable wall it is a double-jump climb (players)
              "dock_08:Heart Piece": ["hasWalljump"],  # the wiki says "recommended" only
              "bone_east_22:Collectable Item Pickup": ["blackThreadWorld"],  # Curveclaw upgrade: Act 3 only
              "tut_04:Crest Get Shrine": ["blackThreadWorld", "hasSuperJump"],  # Shaman Crest: Act 3, up with Silk Soar (wiki)
              "belltown_shrine:Boss Scene": ["hasWalljump"]}  # the Widow's shrine is up through Bellhart, Cling Grip first
# Only the mod's F11 guide reads these, the hints already tell: pre:<flag> = met somewhere else first (buying is the shop route's), quest:<wish> = wish completed, via:<room> = reached coming in from that room, metal:<n> = crafted here, own:<item> = carried
# items in a walled-off part of a room (lowpart.py): the route goes to that part
ITEM_NODE = {"arborium_09:Silk Spool": "arborium_09_spool", "dock_03c:Silk Spool": "dock_03c_spool", "peak_01:Silk Spool": "peak_01_spool"}
MANUAL_PRE = {"bay_cave_10:Pickup Return": ["pre:DiscoveredLocation_Blue", "step:DiscoveredLocation_Raft", "pre:pickedUpLightningBulb", "pre:UnlockedBaySubmersible", "pre:DiscoveredLocation_DeepCave", "pre:BayMansionAttendantGaveKey", "pre:HasLocketLure"],
              "bay_island_test:Collectable Item Pickup Brig Key": ["quest:Bay Final Treasure Final"],  # in the wreck left once Captain Blueblood is beaten (wiki)
              "bay_fort_08:One Way Wall": ["pre:DiscoveredLocation_Reef", "pre:DiscoveredLocation_Fort"],
              "bay_fort_11:Collectable Item Pickup": ["pre:DiscoveredLocation_Reef", "pre:DiscoveredLocation_Fort"],
              "bay_mansion_interior:Bay Mansion Attendant": ["pre:DiscoveredLocation_Reef", "pre:DiscoveredLocation_Fort", "pre:DiscoveredLocation_Mansion"],
              "slab_17:Heart Piece": ["HasSlabKeyC"],  # behind a lock of the Key of Apostate (wiki)
              "tube_hub:Collectable Item Pickup": ["blackThreadWorld"],  # the Cradle's map lies here in Act 3 only; before, a machine sells it (wiki)
              "library_08:Librarian": ["own:Librarian Melody Cylinder"],  # the Sacred Cylinder first (wiki)
              "under_20:Crest Get Shrine": ["own:Architect Key"],  # sold by the Architect at 25 tools (wiki)
              "slab_10b:Shrine First Weaver NPC": ["HasSlabKeyC"],  # the First Sinner's door needs the Key of Apostate first (wiki)
              "weave_10:Eva (Crest Upgrade Shrine)": ["pre:CrestUpgraderOfferedFinal"],  # Eva asks to be bound only at 32 crest slots
              "bone_12:Ladybug Craft Pickup": ["pre:spinnerDefeated"],
              "wisp_03:door1": ["quest:Wood Witch Curse", "step:WoodWitchGaveMandrake", "step:SteelSpines", "fetched:Doctor Curse Cure/Extractor Machine Pins"],  # Witch Crest: cured by Yarnaby after the Grey Root's curse
              "shellwood_10:Shrine Weaver Ability": ["pre:defeatedSplinterQueen"],  # Cling Grip's shrine opens once Sister Splinter is beaten
              "tut_04:Snail Shamans Set": ["pre:completedAbyssAscent"],  # the shamans teach it once you are back from the Abyss  # Loddie moves to the Marrow after the Widow
              "ant_merchant:Collectable Item Pickup": ["pre:antMerchantKilled"], "ant_21:Collectable Item Pickup": ["pre:antMerchantKilled"],  # dropped if Skarr dies
              "bone_east_07:Collectable Item Pickup": ["pre:mortKeptWeightedAnklet"], "bone_east_22:Collectable Item Pickup": ["own:Curve Claws"],  # Act 3, by Mort's body
              "hang_09:Craft Pickup": ["metal:1"], "wisp_06:Craft Pickup": ["metal:1"]}  # crafting benches: metal:<n> = Craftmetal it takes
# Doors that only open from the other side: the guide never goes through them this way
# ponytail: blocked even once opened; the guide takes another way round. Add the door's save flag if routes get long.
# one of several exits to the same room that only opens from the other side: (from, to, y of the exit in scene units)
SHUT_EXIT = {("arborium_01", "arborium_09", 13)}  # ground floor window, broken from inside (arborium_09_oneWay, wiki)
ONE_WAY = {("dock_03", "dock_02b"),  # Flintslate room, players found it shut from Dock_03
           ("bonegrave", "crawl_07"),  # no way into the Wormways from Bonegrave (players)
           ("under_08", "ward_02"), ("under_17", "ward_06"),  # the Whiteward drops into the Underworks, no way back up (wiki)
           ("song_01b", "song_03"),  # behind a Citadel gate whose lever is on the song_03 side
           ("song_20b", "cog_06"), ("song_20b", "library_02"),  # rotating passage: the levers that turn it level are on the side corridors (players)
           ("song_09", "cog_05"),  # behind a Citadel gate that opens from the cog_05 side (players)
           ("under_10", "under_13"), ("under_11", "under_13"),  # west and east Underworks: the bridge is lowered from the east (wiki)
           ("under_13", "under_18"), ("under_17", "under_18"),  # the Cauldron's Clawline room is entered from the east, Under_19c (wiki)
           ("greymoor_06", "greymoor_11"),  # the tower's top is reached from Greymoor_11, not climbing from below
           ("shellwood_19", "bellshrine_03"),  # door that opens from the bell shrine side
           ("belltown_06", "belltown_shrine"),  # the Widow's shrine is entered from above, through Belltown_04
           ("bone_11", "bone_11b"),  # a drop from Bone_11b, its way in is elsewhere
           ("bone_08", "belltown_basement_03"),  # Bellhart is only reached from Greymoor or Shellwood (wiki)
           ("mosstown_03", "shellwood_25"), ("mosstown_03", "shellwood_03"), ("shellwood_03", "mosstown_03"), ("aspid_01", "shellwood_08c"),  # Shellwood from below only through the Wormways (wiki)
           ("crawl_02", "crawl_01")}  # the Wormways' hatch opens from above
# Ways between rooms that need abilities or an opened door, both directions ("g" lines: the guide skips them until the save flags are set)
# ponytail: by hand; gate markers sit anywhere in their room, so they are not turned into these automatically
PASS_REQ = {("slab_03", "slab_17"): "HasSlabKeyC", ("slab_03", "slab_05"): "HasSlabKeyC",  # locks of the Key of Apostate (wiki)
            ("dock_03", "dock_03c"): "hasHarpoonDash",  # the southeast gate opens with the Clawline
            ("shadow_22", "library_07"): "hasHarpoonDash",  # Bilewater <-> Whispering Vaults: opened with the Clawline (wiki)
            ("song_25", "arborium_01"): "hasDoubleJump",  # the Memorium needs the Faydown Cloak (wiki)
            ("ward_01", "ward_02"): "collectedWardKey",  # Whiteward: down the lift, opened with the Ward Key (wiki)
            ("ward_01", "ward_02b"): "collectedWardKey",  # Whiteward: down the lift, opened with the Ward Key (wiki)
            ("ward_01", "ward_03"): "collectedWardKey",  # Whiteward: down the lift, opened with the Ward Key (wiki)
            ("ward_01", "ward_04"): "collectedWardKey",  # Whiteward: down the lift, opened with the Ward Key (wiki)
            ("ward_01", "ward_05"): "collectedWardKey",  # Whiteward: down the lift, opened with the Ward Key (wiki)
            ("bone_east_09b", "bone_east_10_church"): "hasBrolly,hasWalljump",  # secret way into the Pilgrim's Rest chapel
            ("dock_08", "bone_09"): "hasWalljump",  # the Marrow - Deep Docks passage (its mask shard needs it too)
            ("tut_03", "tut_04"): "blackThreadWorld",
            ("bone_east_11", "greymoor_01"): "hasBrolly",
            ("belltown_04", "belltown_shrine"): "hasWalljump",  # up to the Widow's shrine
            ("dock_06_church", "abyss_09"): "blackThreadWorld", ("room_diving_bell_abyss", "abyss_03"): "blackThreadWorld", ("room_diving_bell_abyss_fixed", "abyss_03"): "blackThreadWorld",  # the Abyss: diving bell in Act 3 (wiki)
            ("greymoor_15b", "clover_01"): "blackThreadWorld", ("cog_dancers", "clover_06"): "blackThreadWorld",  # Verdania: Act 3 only (wiki)
            ("greymoor_06", "wisp_03"): "hasDoubleJump", ("greymoor_06", "wisp_04"): "hasDoubleJump",  # Wisp Thicket: invisible wall until Faydown Cloak (wiki)
            ("belltown_08", "wisp_02"): "hasDoubleJump", ("belltown_room_doctor", "wisp_03"): "hasDoubleJump",
            ("greymoor_03", "dust_01"): "hasWalljump", ("greymoor_17", "dust_11"): "hasWalljump"}  # Sinner's Road needs Cling Grip (wiki)  # the long updraft up to Greymoor (its hatch below, from Bone_East_07, opens from above)  # the Ruined Chapel's closed part opens in Act 3 (wiki)
# Same, one direction only: exits high up a wall, a drop on the way back
# shortcuts shut from this side until opened from the other: the gate, wall or lever that says so in the save
SHORTCUT = {("aqueduct_04", "aqueduct_02"): "open:Aqueduct_04/One Way Wall",
            ("shadow_23", "bay_04"): "open:Bay_04/BayReturnOnewayWall",  # broken from the bay only; first way in: the Pale Lake (wiki)
            ("aqueduct_02", "aqueduct_08"): "open:Aqueduct_08/Breakable Wall_Silhouette",
            ("dock_04", "dock_10"): "open:Dock_10/dock_pressure_plate_lock",
            ("song_20b", "song_25"): "open:Song_20b/Song_lever_side",
            ("bone_east_10", "bone_east_10_church"): "open:Bone_East_10_Church/Song_Gate_small (1)",
            ("slab_03", "slab_02"): "open:Slab_02/slab_jail_lever",
            ("song_enclave", "library_04"): "open:Library_04/Top Shortcut",
            ("under_07b", "under_07c"): "open:Under_07c/Bot Blocker",
            ("hang_07", "hang_06"): "open:Hang_06/Bot Blocker",
            ("song_05", "song_27"): "open:Song_27/Song_lever_side",
            ("hang_07", "song_11"): "open:Song_11/Plug_Gate",
            ("song_20", "library_13"): "open:Library_13/Song_Gate_small",
            ("bone_10", "bone_15"): "open:Bone_10/Song_lever_side",
            ("bellway_city", "library_11_vent"): "open:Bellway_City/Understore Lever",
            ("coral_32", "coral_38"): "open:Coral_32/Coral Crust Wall Tall",
            ("coral_35", "coral_35b"): "open:Coral_35b/Coral Crust Wall Tall (1)",
            ("bone_06", "mosstown_03"): "open:Mosstown_03/explode_wall",
            # the Far Fields' Act 3 part: its way in is Karmelita's statue in Hunter's March (wiki), the rest opens from inside
            ("bone_east_10", "bone_east_18c"): "open:Bone_East_18c/explode_wall",
            ("ant_05b", "ant_14"): "act:Ant_05b/ant_lever_persistent|Ant_05b/One Way Wall",  # Act 3 shuts it again: round by the Marrow (wiki)
            ("bone_east_24", "bone_east_27"): "open:Bone_East_24/ant_lever_persistent (1)",
            ("dust_11", "greymoor_17"): "hasWalljump,open:Dust_11/One Way Wall (2)",
            ("crawl_02", "crawl_03"): "open:Crawl_03/Breakable Wall (1)"}
CLIMB = {("ant_05c", "ant_09"): "hasSuperJump",  # up from Karmelita's statue (wiki)
         ("aspid_01", "crawl_01"): "hasWalljump,hasDoubleJump",  # the Wormways' north door, high up the shaft
         ("tube_hub", "song_tower_01"): "open:Tube_Hub/Understore Lever",  # the Terminus is a dead end until its way is cleared from the Cradle
         ("tube_hub", "cradle_01"): "open:Tube_Hub/Understore Lever", ("tube_hub", "cradle_03"): "open:Tube_Hub/Understore Lever",  # (wiki)
         ("aqueduct_04", "shadow_01"): "open:Aqueduct_04/drop_planks",  # plank bridge, its rope is below: broken coming up from Bilewater
         ("library_07", "library_09"): "open:Library_07/Plate", ("library_07_in5", "library_09"): "open:Library_07/Plate",  # piston shaft
         ("library_07_plate", "library_09"): "hasBrolly", ("library_07", "library_07_in1"): "hasHarpoonDash",  # its way round (lowpart.py)
         ("shadow_04", "dust_09_low"): "hasNeedolin", ("dust_05", "dust_09_low"): "hasNeedolin",  # the Mist cannot be crossed without it (wiki)
         ("library_12", "organ_01"): "open:Library_12/Plug_Gate",  # lever on the Organ's side: the way in is the Mist
         ("library_04", "library_09"): "open:Library_09/Song_lever_side",  # secret wall, lever behind it; the way in is library_07
         ("dust_04", "dust_chef"): "open:Dust_Chef/greymoor_lever_simple",  # lever inside the kitchen; the way in is from below, dust_03
         ("arborium_01", "arborium_08"): "arborium_08_oneWay",  # wall broken from inside; the way in is arborium_07
         ("under_05", "under_23"): "open:Under_05/cog_05_shortcut",  # floor of cogs across the shaft, broken from below (wiki: from Wisp Thicket)
         ("library_11b", "library_11"): "open:Library_11/Understore Big Plate Gate",
         ("under_02", "under_01b"): "open:Under_01b/Understore Big Plate Gate",
         ("under_05", "under_04"): "open:Under_04/Understore Big Plate Gate",  # big plate gates, lever on the far side
         ("cog_dancers", "cog_08"): "hasHarpoonDash",  # up the harpoon ring above the arena
         ("ward_02", "under_08"): "wardBossHatchOpened",  # through the Unravelled's pit, the Surgeon's Key opens it (wiki)
         ("cog_dancers", "song_tower_01"): "HasMelodyArchitect,HasMelodyLibrarian,HasMelodyConductor,!blackThreadWorld",  # up to the Cradle: the Threefold Melody (wiki)
         ("song_25", "cog_10_destroyed"): "blackThreadWorld,hasSuperJump", ("hang_08", "cog_11_destroyed"): "blackThreadWorld",  # the ruined Core: Act 3, up with Silk Soar (wiki)
         ("under_18", "under_17"): "hasHarpoonDash", ("under_17", "library_11b"): "hasHarpoonDash", ("under_17", "under_20"): "hasHarpoonDash",  # out of the Cauldron and further east (wiki)
         ("bone_east_17", "bone_east_15"): "open:Bone_East_17/ant_lever_persistent",  # secret passage above the ceiling, its trapdoor opens from inside
         ("bone_16", "bone_15"): "hasWalljump",  # the other way into Bone_15 (its Bone_10 gate opens from inside)
         ("bonetown", "bonegrave"): "hasWalljump",  # the floor way west is shut from Bone Bottom; the other door is high up
         ("crawl_02", "crawl_06"): "hasWalljump",  # Wormways' first shaft, exits up its walls
         ("shellwood_04b", "shellwood_04c"): "hasWalljump", ("shellwood_04c", "shellwood_08"): "hasWalljump",  # Shellwood's west shaft up
         ("aspid_01", "coral_19"): "hasWalljump", ("shellwood_08", "coral_19"): "hasWalljump",  # Blasted Steps needs Cling Grip (wiki)
         ("shellwood_10", "shellwood_18"): "hasWalljump", ("shellwood_10", "shellwood_26"): "hasWalljump",  # Shellwood_10's top exits (Sister Splinter) are up the walls
         ("shellwood_02", "shellwood_01b"): "hasWalljump",  # no way up there from Shellwood_02
         ("greymoor_11", "greymoor_06"): "hasDoubleJump",  # over to the top of Greymoor's tower (its flea)
         ("shadow_02", "shadow_23"): "hasDoubleJump", ("shadow_02", "shadow_26"): "hasDoubleJump", ("shadow_02", "shadow_14"): "hasDoubleJump",  # Shadow_02's upper exits
         ("coral_judge_arena", "coral_10"): "defeatedLastJudge",  # the Citadel's gate opens once the Last Judge is beaten
         ("peak_01", "peak_02"): "hasHarpoonDash", ("peak_01", "peak_07"): "hasHarpoonDash",  # Mount Fay past the Slab needs the Clawline
         ("coral_34", "coral_25"): "hasHarpoonDash"}  # into the Sands of Karak: the rings by Pinstress's house (wiki)
# Bosses that set a MANUAL_PRE flag (or end Act 1): save flag -> scene, spot in the scene (its GameObject), English name; the F11 guide leads there
BOSS = {"defeatedSplinterQueen": ("shellwood_18", 45.96, 16.88, "Sister Splinter"),
        "defeatedCogworkDancers": ("cog_dancers", 40.0, 12.0, "Cogwork Dancers"),  # they open the way to Song_09's Mask Shard
        "DiscoveredLocation_Reef": ("bay_island_twins", 263.7, 95.5, "Telescope"),  # each telescope opens the boat trip to the next island (wiki)
        "DiscoveredLocation_Fort": ("bay_island_test", 739.5, 13.7, "Telescope"),
        "DiscoveredLocation_Mansion": ("bay_fort_15", 40.9, 41.3, "Telescope"),
        # the Deep Pearl: Gamorga's telescope, the wish that gives the bulb to sail there, and the Seaswimmer under it (wiki)
        "DiscoveredLocation_Blue": ("bay_island_clam", 290.4, 184.4, "Telescope"),
        "DiscoveredLocation_Raft": ("bay_island_tavern", 284.5, 73.4, "Tavern lookout\t!pickedUpLightningBulb"),
        "DiscoveredLocation_DeepCave": ("bay_fort_12", 47.3, 54.8, "Meego\tdefeatedBayTownAssault,own:Linecaster"),  # its boss only comes to the lure of the 36 reelbugs (wiki)
        "pickedUpLightningBulb": ("bay_raft", 367.9, 9.1, "Lightning Bulb"),
        "UnlockedBaySubmersible": ("bay_island_basement_03", 40.7, 12.8, "Seaswimmer"),
        "WoodWitchGaveMandrake": ("room_witch", 16.8, 8.4, "Greyroot\town:Wood Witch Item,quest:Shell Flowers"),  # takes the Twisted Bud: the Witch crest starts here (wiki)
        "SteelSpines": ("dust_shack", 25.1, 6.2, "Crull & Benjin\t!fetched:Doctor Curse Cure/Extractor Machine Pins"),  # not a save flag: they sell what Yarnaby asks for, 160 rosaries (wiki)
        "wokeSongChevalier": ("cog_10", 62.4, 47.2, "Second Sentinel\thave:3:Cog Heart Pieces"),
        # met twice (a bench between), then its wish shows up in Songclave (wiki)
        **{"songChevalierSeenInSong_" + n: ("song_" + n, x, y, "Second Sentinel\twokeSongChevalier,songChevalierActiveInSong_" + n + ",!songChevalierEncounterCooldown,!songChevalierQuestReady")
           for n, x, y in (("25", 176.7, 8.0), ("27", 161.2, 5.9), ("04", 58.0, 4.9))},
        "defeatedLastJudge": ("coral_judge_arena", 52.34, 30.05, "Last Judge")}  # the Grand Gate: the mod leads there once the 5 Bellshrines are rung
# Sharpshoal Reef's chimes, in the order its HitSequence wants (2, 3, 1 and 1 hits), before its telescope
CHIME = [(308.8, 64.5), (535.7, 57.0), (401.4, 37.0), (737.9, 17.5)]
# wishes taken at a board whose reward counts for the % (a Mask Shard): the mod leads to the board to take them and hand them in
# (board spots: QuestBoardInteractable in belltown / song_enclave / bonetown / bay_01)
BOARD_WISH = {"Beastfly Hunt": ("belltown", 49.8, 6.7), "Destroy Thread Cores": ("belltown", 49.8, 6.7),
              "Retrieve Fishing Hooks": ("bay_01", 122.4, 12.6),  # the Salt Satchel
              "Song Knight": ("song_enclave", 73.5, 9.1)}  # Reserve Bind
# what a wish asks for is hunted here: the craws on the Halfway Home's roof (wiki)
HUNT = {"Crow Feathers": ("greymoor_03", 60.0, 38.7)}
# wishes a character gives and takes back, whose reward counts (Tool Pouch, Crafting Kit, tools, Drifter's Cloak): spot, when they are there (wiki)
NPC_WISH = {"Journal": ("halfway_01", 25.1, 20.9, ""),
            "Crow Feathers": ("halfway_01", 31.3, 6.0, "spinnerDefeated"),
            "Mossberry Collection 1": ("mosstown_02c", 45.7, 5.7, ""),
            "Brolly Get": ("bone_east_umbrella", 27.6, 8.4, ""),
            "Shell Flowers": ("room_witch", 16.8, 8.4, ""),
            "Extractor Blue": ("crawl_08", 52.9, 10.2, "!blackThreadWorld"),
            "Huntress Quest": ("room_huntress", 2.3, 10.4, "!blackThreadWorld"),
            "Huntress Quest Runt": ("room_huntress", 4.9, 9.0, "blackThreadWorld,!quest:Huntress Quest"),  # only if his mother's was left undone (wiki)
            "Roach Killing": ("dust_shack", 25.1, 6.2, "!blackThreadWorld")}
# Citadel map machines: zone -> save flag, scene, spot (its "Map Machine"), price (wiki)
MAP_MACHINE = {"Pharloom_Bay": ("HasBayTownMap", "bay_shop", 18.39, 8.52, 80),  # sold by Squill, not a machine; same rule: always there (wiki)
               "Undersea": ("HasBaySeaMap", "bay_shop", 18.39, 8.52, 120),
               "Song_Gate": ("HasSongGateMap", "song_19_entrance", 40.1, 7.0, 40),
               "Song": ("HasHallsMap", "song_01b", 102.7, 2.9, 70),
               "Library": ("HasLibraryMap", "library_04", 10.3, 205.8, 70),
               "Ward": ("HasWardMap", "ward_01", 54.5, 20.0, 70),
               "Hang": ("HasHangMap", "hang_06b", 51.0, 3.1, 70),
               "Arborium": ("HasArboriumMap", "arborium_11", 13.4, 11.2, 70),
               "Cradle": ("HasCradleMap", "cradle_02", 54.1, 67.2, 70)}  # wrecked in Act 3: the map lies in the Terminus then (wiki)
# who the needle upgrades go through: Plinney, and the givers of the Pale Oil wishes (NPC spot in scene units)
NPC = {"Plinney": ("belltown_room_pinsmith", 25.8, 8.4),
       "Mergwin": ("song_09b", 109.6, 132.8),
       "Druid": ("mosstown_02c", 45.7, 5.7),
       "Couriers": ("belltown", 46.3, 23.2),
       "Board": ("belltown", 49.8, 6.7),  # Bellhart's wish board
       "Creige": ("halfway_01", 31.3, 6.0),
       "FleaGames": ("aqueduct_05", 62.5, 11.4)}
# Cogwork Core <-> Whispering Vaults: straight across Song_20b's rotating passage, a lever on each side turns it level (wiki)
ACROSS = [("shadow_04", "dust_09_low", "[dynamic]"), ("dust_05", "dust_09_low", "[dynamic]"),  # the Mist, whose rooms change: from door to door
          ("cog_06", "library_02", "song_20b"), ("library_02", "cog_06", "song_20b")]  # from, to, exit used
# Bellway and Ventrica stations: save flag, scene (the game's FastTravelScenes), spot (its door_fastTravelExit / door_tubeEnter), toll (wiki)
STATION = [("bell", "defeatedBellBeast", "bellway_01", 73.2, 8.9, 0),
           ("bell", "defeatedBellBeast", "bone_05", 104.7, 5.8, 0),
           ("bell", "UnlockedDocksStation", "bellway_02", 81.8, 17.1, 40),
           ("bell", "UnlockedBoneforestEastStation", "bellway_03", 70.8, 8.9, 40),
           ("bell", "UnlockedGreymoorStation", "bellway_04", 71.0, 8.9, 60),
           ("bell", "UnlockedBelltownStation", "belltown_basement", 27.6, 95.8, 60),
           ("bell", "UnlockedCoralTowerStation", "bellway_08", 93.2, 12.6, 60),
           ("bell", "UnlockedCityStation", "bellway_city", 41.3, 10.6, 80),
           ("bell", "UnlockedPeakStation", "slab_06", 44.6, 5.9, 40),
           ("bell", "UnlockedShellwoodStation", "shellwood_19", 58.5, 6.3, 40),
           ("bell", "UnlockedShadowStation", "bellway_shadow", 53.0, 22.5, 80),
           ("bell", "UnlockedAqueductStation", "bellway_aqueduct", 53.0, 22.5, 80),
           ("tube", "any", "tube_hub", 75.9, 39.2, 0),
           ("tube", "UnlockedSongTube", "song_01b", 48.0, 4.2, 80),
           ("tube", "UnlockedUnderTube", "under_22", 66.2, 4.3, 80),
           ("tube", "UnlockedCityBellwayTube", "bellway_city", 81.7, 11.3, 80),
           ("tube", "UnlockedHangTube", "hang_06b", 31.5, 4.3, 80),
           ("tube", "UnlockedEnclaveTube", "song_enclave_tube", 16.1, 6.2, 80),
           ("tube", "UnlockedArboriumTube", "arborium_tube", 16.1, 6.2, 80)]
# Shop zone (as i18n.py's SHOP_AREA) -> the vendor's scene and spot; Frey stands with Bellhart's furnishings
VENDOR = {"Ant": ("ant_merchant", 15.37, 16.87), "Pharloom_Bay": ("bay_shop", 18.39, 8.52), "Belltown": ("belltown", 55.43, 7.88), "Wilds": ("bone_east_10_room", 44.1, 13.85), "Bonetown": ("bonetown", 277.1, 8.04), "Blasted_Steps": ("coral_42", 24.99, 21.43), "Song": ("song_enclave", 78.99, 8.14), "Dock": ("room_forge", 114.19, 34.54), "Under": ("under_17", 76.82, 27.17)}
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
        req = e["req"] + ["room:" + a for a in sv["room_abil"] if f'{scene}:{e["go"]}' not in ROOM_ABIL_UNUSED]  # raw conditions; the web localises them, the mod gets readable()
        req += MANUAL_REQ.get(f'{scene}:{e["go"]}', [])
        items.append({"id": f'{scene}:{e["go"]}', "cat": cat, "name": name, "scene": real, "room": room, "area": rooms[room]["area"],
                      "u": round(u, 4), "v": round(v, 4), "x": round(b[0] + u * b[2], 3), "y": round(b[1] + v * b[3], 3),
                      "key": e["key"], "pd": pd, "icon": icon, "check": "item" if cat in ONE_OFF else None,
                      "req": req, "hint": e["hint"]})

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
                "key": None if e.get("nokey") else [e.get("keyscene", sv["scene"]), e["go"]], "pd": e.get("pd"), "icon": e["item"], "check": e.get("check"), "req": [], "hint": [], **({"quest": e["quest"]} if "quest" in e else {})})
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
SHORE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fish_shore.json")))  # fish_shore.py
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
        fid = f"{sv['scene'].lower()}:{len([i for i in out if i['cat'] == 'fish' and i['scene'] == sv['scene']])}"
        if fid in SHORE: u, v = SHORE[fid][0][0] / sv["size"][0], SHORE[fid][0][1] / sv["size"][1]  # stand there, not in the open sea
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
    if i["icon"] == "Librarian Melody Cylinder": return "cradle"  # the Sacred Cylinder, for the Vaultkeeper's Melody
    return None


for i in out: i["pct"] = counts(i); i["need"] = None if i["pct"] else need(i)
for i in out:  # Volt Filament: its boss is in that very room; Reserve Bind: the Second Sentinel, woken with the 3 Cogheart Pieces (wiki)
    if i["req"] == ["defeatedZapCoreEnemy"]: i["req"] = []
    if i["req"] == ["defeatedSongChevalierBoss"]: i["req"] = ["step:wokeSongChevalier"] + ["step:songChevalierSeenInSong_" + n for n in ("25", "27", "04")] + i["req"]
    if i["name"] == "Cog Heart Pieces": i["need"] = "cogheart"
# Abilities the wiki's how-to (howto.json) says a pickup needs ("Needs {CLING} and {FAY}"), for the mod's F11 guide only:
# the hint already says it. Not the ones in brackets ("{SOAR} lets you skip it") nor "x or y"; keys and tools have their own markers.
HOW_ABIL = {"CLAW": "hasHarpoonDash", "CLING": "hasWalljump", "FAY": "hasDoubleJump", "DRIFT": "hasBrolly", "NEEDOLIN": "hasNeedolin",
            "SOAR": "hasSuperJump", "SWIFT": "hasDash", "SILKSPEAR": "hasNeedleThrow"}
HOW = json.load(open(os.path.join(HERE, "howto.json"), encoding="utf-8"))
def how_req(i):
    out = []
    for need in re.findall(r"Needs? ([^.]*)", (HOW.get(i["id"]) or {}).get("EN", "")):
        need = re.sub(r"\(.*?\)", "", need)
        if " or " not in need: out += [HOW_ABIL[k] for k in re.findall(r"\{(\w+)\}", need) if k in HOW_ABIL]
    return [r for r in dict.fromkeys(out) if r not in i["req"] and "room:" + r not in i["req"]]
json.dump(out, open(os.path.join(OUT, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# Mod data: positions local to the Game_Map_Hornet root (its prefab position is subtracted).
RX, RY = -394.048, 66.756
with open(os.path.join(HERE, "..", "mod", "items.tsv"), "w", encoding="utf-8", newline="\n") as f:
    for i in out:
        key = i["key"] or ["", ""]
        f.write("\t".join([i["cat"], f'{i["x"] - RX:.3f}', f'{i["y"] - RY:.3f}', i["name"], key[0], key[1], i["pd"] or "",
                           i["icon"] or "", i["check"] or "", " · ".join(dict.fromkeys([HINT[h] for h in i["hint"]] + [readable(x) for x in i["req"]])), i["area"], i["room"], "1" if i["pct"] else "need:" + i["need"] if i["need"] else "", ",".join(i["req"] + how_req(i) + MANUAL_PRE.get(i["id"], [])), ITEM_NODE.get(i["id"], i["scene"].lower())]) + "\n")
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
            if e["to"].lower() != scene and (scene, e["to"].lower()) not in ONE_WAY and (scene, e["to"].lower(), round(e["pos"][1])) not in SHUT_EXIT: f.write(f'e\t{scene}\t{e["to"].lower()}\t{x0 + e["pos"][0] * sx:.3f}\t{y0 + e["pos"][1] * sy:.3f}\n')
    # weaver doors (Needolin gates) stand in the doorway itself: the way through them needs the Needolin
    pass_req = dict(PASS_REQ)
    for i in out:
        if i["cat"] != "gate" or i["pd"] != "hasNeedolin" or i["scene"].lower() not in xf: continue
        x0, y0, sx, sy = xf[i["scene"].lower()]
        d, to = min(((math.hypot(x0 + e["pos"][0] * sx - (i["x"] - RX), y0 + e["pos"][1] * sy - (i["y"] - RY)), e["to"].lower())
                     for e in TR.get(i["scene"].lower(), []) if e["to"].lower() != i["scene"].lower()), default=(9, None))
        if d < .15: pass_req[(i["scene"].lower(), to)] = "hasNeedolin"
    # Simple Key doors in a doorway: open, or a key in your pocket ("lock:" + its scene flag or PlayerData bool)
    for i in out:
        if i["cat"] != "lock" or i["name"] != "Simple Key" or i["scene"].lower() not in xf: continue
        x0, y0, sx, sy = xf[i["scene"].lower()]
        d, to = min(((math.hypot(x0 + e["pos"][0] * sx - (i["x"] - RX), y0 + e["pos"][1] * sy - (i["y"] - RY)), e["to"].lower())
                     for e in TR.get(i["scene"].lower(), []) if e["to"].lower() != i["scene"].lower()), default=(9, None))
        if d < .15: pass_req[(i["scene"].lower(), to)] = "lock:" + ((i["key"] or ["", ""])[1] or i["pd"])
    for (a, b), pd in pass_req.items(): f.write(f"g\t{a}\t{b}\t{pd}\ng\t{b}\t{a}\t{pd}\n")
    for (a, b), pd in {**CLIMB, **SHORTCUT}.items(): f.write(f"g\t{a}\t{b}\t{pd}\n")
    # where each shop's vendor stands (ShopOwner in the scene), for the F11 guide; Shakra moves around and is left out
    for a, (scene, x, y) in VENDOR.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"v\t{a}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\n")
    for flag, (scene, x, y, name) in BOSS.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"b\t{flag}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\t{name}\n")
    for x, y in CHIME:
        x0, y0, sx, sy = xf["bay_island_test"]
        f.write(f"c\tDiscoveredLocation_Fort\tbay_island_test\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\n")
    for wish, (scene, x, y) in HUNT.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"h\t{wish}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\n")
    for wish, (scene, x, y) in BOARD_WISH.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"w\t{wish}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\n")
    for wish, (scene, x, y, when) in NPC_WISH.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"w\t{wish}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\tnpc\t{when}\n")
    for npc, (scene, x, y) in NPC.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"n\t{npc}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\n")
    for a, b, by in ACROSS:
        x0, y0, sx, sy = xf[a]
        ex = min((e["pos"] for e in TR[a] if e["to"].lower() == by), key=lambda p: p[1])
        f.write(f"e\t{a}\t{b}\t{x0 + ex[0] * sx:.3f}\t{y0 + ex[1] * sy:.3f}\n")
    for kind, flag, scene, x, y, cost in STATION:
        x0, y0, sx, sy = xf[scene]
        f.write(f"t\t{kind}\t{flag}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\t{cost}\n")
    for area, (flag, scene, x, y, cost) in MAP_MACHINE.items():
        x0, y0, sx, sy = xf[scene]
        f.write(f"m\t{area}\t{flag}\t{scene}\t{x0 + x * sx:.3f}\t{y0 + y * sy:.3f}\t{cost}\n")
    # scene changes made by scripts (boats, lifts, the Sinner's Road maze, memories: special_links.py), both ways, from the room's centre
    SL = json.load(open(os.path.join(RAW, "special_links.json"))) if os.path.exists(os.path.join(RAW, "special_links.json")) else {}
    have = {(a, e["to"].lower()) for a, v in TR.items() for e in v}
    for a, tos in sorted(SL.items()):
        for b in {t.lower() for t in tos} - {a}:
            for u, w in ((a, b), (b, a)):
                if (u, w) in have or u not in xf or w not in xf: continue
                have.add((u, w)); x0, y0, sx, sy = xf[u]; sz = scenes[u]["size"]
                f.write(f"e\t{u}\t{w}\t{x0 + sz[0] / 2 * sx:.3f}\t{y0 + sz[1] / 2 * sy:.3f}\n")
import lowpart; lowpart.split(os.path.join(HERE, "..", "mod", "graph.tsv"))  # rooms cut by a gate
# then, by hand: i18n.py, shops.py, indoor.py, guide_extra.py and check_guide.py
with open(os.path.join(HERE, "..", "mod", "areas.tsv"), "w", encoding="utf-8", newline="\n") as f:  # map room -> zone folder, for the F9 panel
    for n, r in sorted(rooms.items()): f.write(f'{n.lower()}\t{r["area"]}\n')
import collections
print(len(rooms), "rooms", len(out), "items", collections.Counter(i["cat"] for i in out))
print("sin forma de detectar recogido:", collections.Counter(i["cat"] for i in out if not (i["key"] or i["pd"] or i["check"])))
