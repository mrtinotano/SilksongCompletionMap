"""Game localisation (all languages) -> web/data/i18n/<LANG>.json, and name keys + icon files for the web's items and shops.
Run after build_data.py, shops.py, icons.py and mapimg.py:  python i18n.py <raw dir with icons.json>"""
import base64, json, os, re, sys, html
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import UnityPy
from common import G

RAW = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(__file__)
D = os.path.join(HERE, "..", "web", "data")
ICONS = set(f[:-4] for f in os.listdir(os.path.join(HERE, "..", "web", "img", "icons")))
KEY = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"  # the game's localisation files are AES-ECB encrypted with this key

loc = {}
for o in UnityPy.load(G + "Hollow Knight Silksong_Data/resources.assets").objects:
    if o.type.name != "TextAsset": continue
    d = o.read()
    m = re.match(r"^(ZH_TW|[A-Z]{2})_(.+)$", d.m_Name)
    if not m: continue
    c = Cipher(algorithms.AES(KEY), modes.ECB()).decryptor()
    raw = c.update(base64.b64decode(d.m_Script)) + c.finalize()
    raw = raw[:-raw[-1]].decode("utf-8")  # PKCS7 padding
    loc.setdefault(m.group(1), {})[m.group(2)] = {k: re.sub(r"\s*<br>\s*", " ", html.unescape(v)).strip()
                                                  for k, v in re.findall(r'<entry name="([^"]+)">(.*?)</entry>', raw, re.S)}
ui = json.load(open(os.path.join(HERE, "ui.json"), encoding="utf-8"))
assert set(ui) <= set(loc), set(ui) - set(loc)

icons = json.load(open(os.path.join(RAW, "icons.json")))
items = json.load(open(os.path.join(D, "items.json"), encoding="utf-8"))
shops = json.load(open(os.path.join(D, "shops.json"), encoding="utf-8"))
quests = json.load(open(os.path.join(D, "quests.json"), encoding="utf-8"))
gmap = json.load(open(os.path.join(D, "map.json")))
ABIL = {"hasNeedleThrow": "UI/INV_NAME_SKILL_THROW", "hasDash": "UI/INV_NAME_SKILL_SPRINT", "hasThreadSphere": "UI/INV_NAME_SKILL_SPHERE",
        "hasWalljump": "UI/INV_NAME_WALLJUMP", "hasSilkCharge": "UI/INV_NAME_SKILL_SILKDASH", "hasHarpoonDash": "UI/INV_NAME_SKILL_HARPOON",
        "hasSuperJump": "UI/INV_NAME_SKILL_ASCENT", "hasNeedolin": "UI/INV_NAME_SKILL_NEEDOLIN", "hasBrolly": "UI/INV_NAME_DRESS_BROLLY",
        "hasDoubleJump": "UI/INV_NAME_DRESS_DJ", "hasChargeSlash": "UI/INV_NAME_SKILL_CHARGESLASH", "hasParry": "UI/INV_NAME_SKILL_PARRY", "HasBoundCrestUpgrader": "UI/INV_NAME_SKILL_EVAHEAL",
        "hasNeedolinMemoryPowerup": "UI/INV_NAME_SKILL_MEMORY_MELODY", "UnlockedFastTravelTeleport": "UI/INV_NAME_SKILL_BELLBEAST_MELODY",
        "HasMelodyArchitect": "Quests/SQ_MELODY_ARCHITECT_NAME", "HasMelodyConductor": "Quests/SQ_MELODY_CONDUCTOR_NAME",
        "HasMelodyLibrarian": "Quests/SQ_MELODY_LIBRARIAN_NAME", "hasSilkBomb": "UI/INV_NAME_SKILL_SILKBOMB", "hasSilkBossNeedle": "UI/INV_NAME_SKILL_SILKBOSS_NEEDLE"}
CAT_NAME = {"fish": "Bay/COLLECTION_HEADING_REELBUGS", "bench": "UI/KEY_BENCH", "bellway": "UI/KEY_BELLWAY", "mapper": "Titles/MAPPER_MAIN", "mask": "UI/INV_NAME_HEART_PIECE_1",
            "spool": "UI/INV_NAME_SPOOL_PIECE_HALF", "silkheart": "Prompts/MEMORY_MSG_TITLE_SILKHEART"}
NAMEKEY = {"Dead Mans Purse": "Tools/DEAD_MANS_PURSE_NAME", "Pimpilo": "Tools/PIMPILO_NAME", "Cogwork Flier": "Tools/COGWORK_FLIER_NAME", "Tool Pouch Pickup": "UI/INV_NAME_TOOLPOUCH",
           "Linecaster": "Bay/BAY_LINECASTER_NAME", "Reelbug Memento": "Bay/INV_NAME_MEMENTO_REELBUG"}  # no icon of their own in icons.json
CAT_ONE = {"rosary": "one.rosary", "craftmetal": "one.craft", "flea": "one.flea", "crest": "one.crest", "ability": "one.ability"}
ABIL_IMG = {"hasDash": "Ability Sprint", "hasWalljump": "Ability Wall Jump", "hasHarpoonDash": "Ability Harpoon Dash", "hasSuperJump": "Ability Super Jump", "hasNeedolin": "Ability Needolin", "hasDoubleJump": "Ability Faydown Cloak", "hasBrolly": "Ability Drifters Cloak", "hasChargeSlash": "Ability Needle Strike",
            "HasBoundCrestUpgrader": "Melody Sylphsong", "hasNeedolinMemoryPowerup": "Melody Elegy", "UnlockedFastTravelTeleport": "Melody Beastling Call",
            "HasMelodyArchitect": "Melody Architect", "HasMelodyConductor": "Melody Conductor", "HasMelodyLibrarian": "Melody Librarian"}
CAT_IMG = {"bench": "pin_bench", "bellway": "pin_bench_bell", "flea": "pin_flea", "rosary": "Rosary_Set_Small", "craftmetal": "Tool Metal",
           "mapper": "Abyss Map", "mask": "Heart Piece", "spool": "Silk Spool"}
VENDOR = {"Arquitecto": "ARCHITECT", "Bellhart (mobiliario)": "BELLHART", "Forja": "FORGEDAUGHTER", "Frey": "BELLHART_SHOPKEEP", "Grindle": "GRINDLE",
          "Jubilana": "CITY_MERCHANT", "Mercader de la Senda del Cazador": "ANT_MERCHANT", "Mort": "PILGRIM_REST_SHOP", "Pebb": "BB_SHOPKEEP",
          "Shakra": "MAPPER", "Escila": "BAY_SHOPKEEP"}  # Titles sheet: <KEY>_SUPER + _MAIN + _SUB
for i in items:
    ic = (i["icon"] or "").split("|")[0]  # "A|B": named and drawn as A
    i["nk"] = (NAMEKEY.get(ic) or (icons.get(ic) or {}).get("name") or ABIL.get(i["pd"]) or ("Journal/NAME_GIANT_FLEA" if i["pd"] == "uncagedGiantFlea" else None)
               or next((q["name"] for q in quests if q["id"] == i.get("quest")), None) or CAT_NAME.get(i["cat"]) or "ui:" + CAT_ONE.get(i["cat"], "cat." + i["cat"]))
    i["img"] = ic if ic in ICONS else ABIL_IMG.get(i["pd"]) or CAT_IMG.get(i["cat"])
    if i["cat"] == "fish":  # a fishing spot: named as the category; each reelbug it gives with its own name and icon
        i["nk"] = CAT_NAME["fish"]
        i["fish"] = [{"item": n, "nk": icons[n]["name"], "img": n if n in ICONS else None, "pct": p, "lure": l} for n, p, l in i["fish"]]
for s in shops:
    s["nk"] = (icons.get(s["shopItem"]) or {}).get("name") or (icons.get(s["item"]) or {}).get("name")
    s["img"] = next((n for n in (s["item"], s["shopItem"]) if n in ICONS), None)
for q in quests:  # objectives and reward: name key and icon of each item
    for t in q["targets"] + [q["reward"] or {}]:
        if "item" in t: t["nk"], t["img"] = NAMEKEY.get(t["item"]) or (icons.get(t["item"]) or {}).get("name"), t["item"] if t["item"] in ICONS else None
# Internal save flags used as conditions -> (template if set, template if not set, names filled into {x}/{y}); "vendor:" = Titles name
COND = {"defeatedGreyWarrior": ("req.defeated", "req.beforeDefeat", ["Journal/NAME_CORAL_WARRIOR_GREY"]),
        "defeatedLastJudge": ("req.defeated", "req.beforeDefeat", ["Journal/NAME_LAST_JUDGE"]),
        "defeatedSongChevalierBoss": ("req.defeated", "req.beforeDefeat", ["Journal/NAME_SONG_KNIGHT"]),
        "defeatedZapCoreEnemy": ("req.defeated", "req.beforeDefeat", ["Journal/NAME_ZAP_CORE_ENEMY"]),
        "defeatedBayGull": ("req.defeated", "req.beforeDefeat", ["Bay/NAME_GULL_BOSS"]),
        "defeatedKelpPirateCrew": ("req.defeated", "req.beforeDefeat", ["Bay/NAME_PIRATE_BOSS_KELP"]),
        "skullKingDefeated": ("req.defeated", "req.beforeDefeat", ["Journal/NAME_SKULL_KING"]),
        "skullKingInvaded": ("c.appeared", "c.beforeAppeared", ["Journal/NAME_SKULL_KING"]),
        "skullKingWillInvade": ("c.appeared", "c.beforeAppeared", ["Journal/NAME_SKULL_KING"]),
        "coralKingHeartAppeared": ("c.appeared", "c.beforeAppeared", ["UI/INV_NAME_HEART_CORAL"]),
        "tinyBroodMotherAppeared": ("c.appeared", "c.beforeAppeared", ["Journal/NAME_SLAB_FLY_BROODMOTHER"]),
        "antMerchantKilled": ("req.defeated", "req.beforeDefeat", ["vendor:ANT_MERCHANT"]),
        "MottledChildNewTool": ("c.newTool", "c.newTool", ["vendor:ANT_MERCHANT"]),
        "mortKeptWeightedAnklet": ("c.kept", "c.kept", ["Titles/PILGRIM_REST_SHOP_MAIN", "Tools/WEIGHTED_ANKLET_NAME"]),
        "CollectedDustCageKey": ("c.beforeCageKey", "c.beforeCageKey", ["Map Zones/DUSTPENS"]),
        "gotPickledRoachEgg": ("req.before", "req.before", ["UI/INV_NAME_PICKLEDEGG"]),
        "HasSlabKeyC": ("req.needs", "req.before", ["UI/INV_NAME_SLAB_KEY_C"]),
        "HasCradleMap": ("req.needs", "req.before", ["Inspect/CRADLE_MAP_GET_MSG"]),
        # when a shop item shows up (shops.py "need")
        "ArchitectMentionedWebShot": ("c.mentioned", "c.mentioned", ["vendor:ARCHITECT"]),
        "ForgeDaughterMentionedWebShot": ("c.mentioned", "c.mentioned", ["vendor:FORGEDAUGHTER"]),
        "quest:Save Courier Short": ("c.questDone", "c.questBefore", ["Quests/QUEST_SAVE_COURIER_SHORT_NAME"]),
        "quest:Save City Merchant": ("c.questDone", "c.questBefore", ["Quests/QUEST_SAVE_CITYMERCHANT_NAME"]),
        "quest:Save City Merchant Bridge": ("c.questDone", "c.questBefore", ["Quests/QUEST_SAVE_CITYMERCHANT_BRIDGE_NAME"])}
unknown = {c.lstrip("!") for i in items for c in i["req"] if not c.startswith("room:")} - set(COND) - set(ABIL) - {"blackThreadWorld"}
assert not unknown, f"conditions without a translation: {unknown}"
# zone of each map folder: its main on-map label (a sub-label if it has none)
area_key = {"Dust Maze": "DUST_MAZE", "Bonetown": "BONETOWN", "Surface": "SURFACE", "Undersea": "UNDERSEA", "Cog": "COG_CORE", "Hang": "HANG"}  # Cog/Hang: one map folder since the DLC  # Undersea: no label on the map
for sub in (False, True):
    for l in gmap["labels"]:
        if l["sub"] == sub: area_key.setdefault(l["area"], l["key"])
gmap["areaKey"] = area_key

# How to get each item, from the wiki (tools/howto.json): {NAME} / {MAP_ZONE} become the game's own names in each language ("title:X" = an NPC title)
HOW = json.load(open(os.path.join(HERE, "howto.json"), encoding="utf-8"))
HOWN = HOW.pop("_names")
WISH = json.load(open(os.path.join(HERE, "wishes.json"), encoding="utf-8"))  # wish tips, same format
HOWN.update(WISH.pop("_names"))
assert set(HOW) <= {i["id"] for i in items}, set(HOW) - {i["id"] for i in items}
keys = ({i["nk"] for i in items} | {s["nk"] for s in shops if s["nk"]} | {q[k] for q in quests for k in ("name", "giver", "type", "desc") if q[k]}
        | {t["nk"] for q in quests for t in q["targets"] + [q["reward"] or {}] if t.get("nk")}
        | {f["nk"] for i in items for f in i.get("fish", [])} | {"Bay/" + i["region"] for i in items if i.get("region")})
os.makedirs(os.path.join(D, "i18n"), exist_ok=True)
out = {}
for lang, u in ui.items():
    L = loc[lang]; get = lambda k: L.get(k.split("/")[0], {}).get(k.split("/")[1])
    u = dict(u, **{"cat.mapper": get("Titles/MAPPER_MAIN"), "cat.bellway": get("UI/KEY_BELLWAY"), "reward": get("Quests/UI_BOARD_REWARD_TITLE"),
                   "act.steel": get("MainMenu/MODE_STEEL"),
                   "cat.fish": get(CAT_NAME["fish"]), "lure.1": get("Bay/INV_NAME_LAVA_LURE"), "lure.2": get("Bay/INV_NAME_LOCKET_LURE")}, **{f"act.{n}": get(f"General/ACT_{n}_SUPER") for n in "123"})
    title = lambda k: " ".join(filter(None, (get(f"Titles/{k}_{p}") for p in ("SUPER", "MAIN", "SUB"))))
    vendors = {v: title(k) for v, k in VENDOR.items()}
    nm = lambda k: title(k[7:]) if k.startswith("vendor:") else get(k)
    conds = {}
    for f, (pos, neg, ks) in COND.items():
        a = dict(zip("xy", map(nm, ks)))
        conds[f], conds["!" + f] = (u[t].replace("{x}", a["x"]).replace("{y}", a.get("y", "")) for t in (pos, neg))
    zones = dict(L["Bay"], **L["Map Zones"], SURFACE=get("MainMenu/UI_MENU_STYLE_SURFACE"))
    names = {k: get(k) for k in keys if not k.startswith("ui:") and get(k)}
    name = lambda k: title(k[6:]) if k.startswith("title:") else get(k)
    fill = lambda m: name(HOWN[m[1]]) if m[1] in HOWN else zones[m[1]]
    how = {k: re.sub(r"\{(\w+)\}", fill, v[lang]) for k, v in HOW.items()}
    wish = {k: re.sub(r"\{(\w+)\}", fill, v["how"][lang]) for k, v in WISH.items()}
    out[lang] = {"ui": u, "names": names, "how": how, "wish": wish, "abil": {b: get(k) for b, k in ABIL.items()}, "vendors": vendors, "conds": conds, "zones": zones}
    json.dump(out[lang], open(os.path.join(D, "i18n", lang + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# Mod texts: lang, key, text. n<i> / h<i> = name / hints of line i of items.tsv (same order as items.json).
# Shop items that count for 100%, with the zone(s) their vendor is in
SHOP_AREA = {"Pebb": "Bonetown", "Frey": "Belltown", "Bellhart (mobiliario)": "Belltown", "Jubilana": "Song", "Forja": "Dock", "Arquitecto": "Under",
             "Grindle": "Blasted_Steps", "Mort": "Wilds", "Mercader de la Senda del Cazador": "Ant", "Escila": "Pharloom_Bay",
             # Shakra: every zone with a spot of hers (scenes with her "MAPPER CALL" FSM)
             "Shakra": "Ant,Belltown,Bonetown,Bone,Dock,Blasted_Steps,Crawl,Greymoor,Peak,Shellwood"}
buy = [e for e in shops if e["vendor"] in SHOP_AREA and (e["cat"] in ("mask", "spool", "tool", "locket", "craftmetal", "kit", "pouch")
                                                   or e["item"].startswith(("Psalm Cylinder", "Seal Chit")))]  # relics sold in shops
for e in shops:  # only the 100% ones say when they show up: the rest (maps, pins...) hang on flags with no wording
    if e not in buy: e["need"] = []
unknown = {c.lstrip("!") for e in buy for c in e["need"]} - set(COND) - set(ABIL) - {"blackThreadWorld"}
assert not unknown, f"shop conditions without a translation: {unknown}"
with open(os.path.join(HERE, "..", "mod", "texts.tsv"), "w", encoding="utf-8", newline="\n") as mod:
    for lang, d in out.items():
        T = d["ui"]

        def cond(c):
            if c in d["conds"]: return d["conds"][c]
            if c.startswith("room:"): return T["req.room"].replace("{x}", d["abil"][c[5:]])
            neg, b = c.startswith("!"), c.lstrip("!")
            if b == "blackThreadWorld": return T["req.act3before" if neg else "req.act3only"]
            return T["req.before" if neg else "req.needs"].replace("{x}", d["abil"][b])
        rows = [("pending", T["mod.pending"])] + [("c" + c, T["cat." + c]) for c in sorted({i["cat"] for i in items})]
        rows += [("z" + a, d["zones"][k]) for a, k in area_key.items()]
        for n, i in enumerate(items):
            rows += [(f"n{n}", T[i["nk"][3:]] if i["nk"].startswith("ui:") else d["names"][i["nk"]]),
                     (f"h{n}", d["names"].get("Bay/" + str(i.get("region")), "") if i["cat"] == "fish" else " · ".join(dict.fromkeys([d["how"].get(i["id"])] * (i["id"] in d["how"]) + [T["hint." + h] for h in i["hint"]] + [cond(c) for c in i["req"]])))]
        # q<i> / qh<i> = name / tip and reward of wish i of quests.json
        for n, q in enumerate(quests):
            r = q["reward"] and d["names"].get(q["reward"]["nk"])
            rows += [(f"q{n}", d["names"][q["name"]]), (f"qh{n}", " · ".join(filter(None, [d["wish"].get(q["id"]), r and f"{T['reward']}: {r}"])))]
        # s<i> = name · vendor · cost of buyable 100% item i (same order as the "*\tsh<i>" rows below)
        rows += [(f"s{n}", f"{d['names'].get(e['nk']) or e['item']} · {d['vendors'][e['vendor']]} · {e['cost']} {T['cat.rosary'] if lang == 'DE' else T['cat.rosary'].lower()}") for n, e in enumerate(buy)]
        rows += [(f"sn{n}", " · ".join(cond(c) for c in e["need"])) for n, e in enumerate(buy) if e["need"]]  # shown while not yet in the shop
        rows += [("progress", T["mod.progress"]), ("shop", T["mod.shop"]), ("wishes", T["mod.wishes"]), ("f10on", T["mod.f10on"]), ("f10off", T["mod.f10off"]), ("kofi", T["mod.kofi"]), ("no107", T["mod.no107"]), ("only107on", T["mod.only107on"]), ("only107off", T["mod.only107off"]), ("next", T["mod.next"]), ("lure1", T["lure.1"]), ("lure2", T["lure.2"])]
        rows += [("nbdefeatedSplinterQueen", {"ES": "Hermana Vastiguera"}.get(lang, "Sister Splinter")),  # build_data.py's BOSS, the F11 guide's targets
                 ("nbdefeatedLastJudge", {"ES": "Última Jueza"}.get(lang, "Last Judge")), ("nbell", {"ES": "Santuario de Campana"}.get(lang, "Bellshrine")),
                 ("nbdefeatedCogworkDancers", {"ES": "Bailarines Mecánicos"}.get(lang, "Cogwork Dancers")),
                 *((f"nbDiscoveredLocation_{x}", {"ES": "Telescopio"}.get(lang, "Telescope")) for x in ("Reef", "Fort", "Mansion")),
                 *((f"nb{k}", {"ES": es}.get(lang, en)) for k, en, es in [("DiscoveredLocation_Blue", "Telescope", "Telescopio"), ("DiscoveredLocation_Raft", "Tavern lookout", "Vigía de la taberna"), ("pickedUpLightningBulb", "Lightning Bulb", "Bombilla de rayos"), ("UnlockedBaySubmersible", "Seaswimmer", "Nadamares")]),
                 *((f"nchime{i}", {"ES": f"Campana ({n})"}.get(lang, f"Chime ({n})")) for i, n in ((1, "×2"), (2, "×3"), (3, "×1"), (4, "×1"))),
                 ("board", {"ES": "Tablón de encargos"}.get(lang, "Wish board")),
                 ("tube", {"IT": "Ventricoli", "PT": "Ventrícula", "RU": "Артерио", "JA": "聖脈行路", "KO": "벤트리카", "ZH": "圣脉枢管", "ZH_TW": "聖脈樞管"}.get(lang, "Ventrica"))]
        rows += [("rb:" + n, d["names"][k]) for n, k in sorted({(f["item"], f["nk"]) for i in items for f in i.get("fish", [])})]  # reelbug names, for the F9 panel
        mod.writelines(f"{lang}\t{k}\t{v}\n" for k, v in rows)
    # i<i> = the web's icon for line i (icons/<name>.png in the mod folder), for markers whose item has no sprite in the game
    mod.writelines(f"*\ti{n}\t{i['img']}\n" for n, i in enumerate(items) if i["img"])
    # sh<i> = zone|cat|save bool set on purchase, or the tool to check if there is none|when it shows up ("!" = not; "quest:" = wish completed)
    mod.writelines(f"*\tsh{n}\t{SHOP_AREA[e['vendor']]}|{e['cat']}|{e['pd'] or ''}|{'WebShot Architect,WebShot Forge,WebShot Weaver' if e['item'].startswith('WebShot') else e['item']}|{','.join(e['need'])}|{e['cost'] or 0}|{e.get('metal', 0)}\n" for n, e in enumerate(buy))
    # qs<i> = save names of wish i's steps; qi<i> = lines of items.tsv that are its objectives (shown while it is in progress)
    row = {i["id"]: n for n, i in enumerate(items)}
    for n, q in enumerate(quests):
        mod.write(f"*\tqs{n}\t{'|'.join(q['steps'])}\n" + (f"*\tqi{n}\t{','.join(str(row[i]) for i in q['items'])}\n" if q["items"] else ""))
json.dump(items, open(os.path.join(D, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(shops, open(os.path.join(D, "shops.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(quests, open(os.path.join(D, "quests.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
json.dump(gmap, open(os.path.join(D, "map.json"), "w"), separators=(",", ":"))
miss = sorted({k for k in keys if not k.startswith("ui:") and not loc["EN"].get(k.split("/")[0], {}).get(k.split("/")[1])})
print(len(ui), "languages;", sum(1 for i in items if i["img"]), "/", len(items), "items with icon; keys missing in EN:", miss)
