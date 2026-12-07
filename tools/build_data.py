"""Joins the raw extraction (scenes.json, named.json, map.json) into data/items.json + data/rooms.json."""
import json,re,sys,os
RAW=sys.argv[1] if len(sys.argv)>1 else "."
OUT=os.path.join(os.path.dirname(__file__),"..","web","data")
scenes=json.load(open(os.path.join(RAW,"scenes.json")))
named=json.load(open(os.path.join(RAW,"named.json")))
gmap=json.load(open(os.path.join(RAW,"map.json")))

AREA={"Abyss":"El Abismo","Ant":"Senda del Cazador","Aqueduct":"Conductos Putrefactos","Arborium":"Memorium","Belltown":"Bellhart","Blasted_Steps":"Escalones Arrasados","Bone":"Los Tuétanos","Bonetown":"Bonebottom","Clover":"Verdania","Cog":"Núcleo de Engranajes","Coral_Caves":"Arenas de Karak","Cradle":"La Cuna","Crawl":"Gusaneras","Dock":"Muelles Profundos","Dust":"Camino del Pecador","Dust Maze":"Laberinto de Polvo","Greymoor":"Greymoor","Hang":"Salones Altos","Library":"Bóvedas Susurrantes","Peak":"Monte Fay","Shellwood":"Shellwood","Slab":"La Losa","Song":"Ciudadela: Cámaras Corales","Song_Gate":"Gran Puerta","Surface":"Superficie","Swamp":"Aguabilis","Tut":"Gruta de Musgo","Under":"Subterráneos","Ward":"Blancasala","Weavehome":"Nido Tejedor","Wilds":"Campos Lejanos","Wisp":"Espesura de Fuegos Fatuos"}

rooms={}
for name,v in gmap.items():
    if isinstance(v["b"],list) and v["b"][2]>0.05: rooms[name]={"area":v["path"][1],"b":v["b"]}
    else:
        # no map sprite (shrines, small rooms): estimate from scene size; median map scale is 1/60.5 units, centred pivot
        sz=scenes.get(name.lower(),{}).get("size")
        if sz and sz[0]:
            w,h=sz[0]/60.5,sz[1]/60.5
            rooms[name]={"area":v["path"][1],"b":[round(v["pos"][0]-w/2,3),round(v["pos"][1]-h/2,3),round(w,3),round(h,3)],"est":1}
lower={k.lower():k for k in rooms}

def room_for(scene):
    if scene in lower: return lower[scene], rooms[lower[scene]]["b"]
    parts=[k for k in rooms if k.lower().startswith(scene+"_")]
    if not parts: return None,None
    xs=[rooms[p]["b"] for p in parts]
    x0=min(b[0] for b in xs); y0=min(b[1] for b in xs); x1=max(b[0]+b[2] for b in xs); y1=max(b[1]+b[3] for b in xs)
    return parts[0],[x0,y0,x1-x0,y1-y0]

CREST={"chapel_wanderer":"Emblema del Errante (Wanderer)","greymoor_20c":"Emblema del Segador (Reaper)","ant_19":"Emblema de la Bestia (Beast)","under_20":"Emblema del Arquitecto (Architect)","tut_04":"Emblema del Chamán (Shaman)"}
ABIL={"mosstown_02":"Silkspear","shellwood_10":"Cling Grip (agarre a paredes)","under_18":"Clawline (garfio)"}

def cat_from_item(name,klass):
    if klass.startswith("ToolItem"): return "tool"
    if klass=="CollectableRelic": return "relic"
    if klass=="CollectableItemMemento": return "memento"
    if name=="Crest Socket Unlocker": return "locket"
    if name.endswith(" Map") and klass=="PlayerDataCollectable": return "map"
    if name=="Cog Heart Pieces": return "mask"
    if name in("Tool Metal",): return "craftmetal"
    if name=="Pale_Oil": return "paleoil"
    if name.startswith("Rosary_Set"): return "rosary"
    if name in("Shard Pouch","Great Shard"): return "shards"
    if "Key" in name: return "key"
    return "misc"

items=[]
def add(scene,cat,name,pos,src):
    size=scenes.get(scene,{}).get("size")
    room,b=room_for(scene)
    if not size or not room or not size[0]: return
    u=pos[0]/size[0]; v=pos[1]/size[1]
    items.append({"id":f"{scene}:{src}","cat":cat,"name":name,"scene":scene,"room":room,"area":rooms[room]["area"],
                  "u":round(u,4),"v":round(v,4),"x":round(b[0]+u*b[2],3),"y":round(b[1]+v*b[3],3)})

for scene,v in scenes.items():
    for e in v["objs"]:
        c=e["c"]; leaf=e["go"].split("/")[-1]
        if c=="CollectableItemPickup" and "item" in e and len(e["item"])==2:
            n,k=e["item"]
            if k=="Quest": continue
            add(scene,cat_from_item(n,k),n.replace("_"," "),e["pos"],e["go"])
        elif c=="RestBench": add(scene,"bench","Banco",e["pos"],e["go"])
        elif c=="BellBench": add(scene,"bellway","Estación de Campanovía",e["pos"],e["go"])
        elif c in("RosaryCache","RosaryCacheShrine"): add(scene,"rosary","Alijo de rosarios",e["pos"],e["go"])
for scene,lst in named.items():
    if scene=="menu_title": continue
    for e in lst:
        leaf=re.sub(r" \(\d+\)$","",e["go"].split("/")[-1]); go=e["go"]
        if leaf=="Get Glow": continue
        if leaf=="Heart Piece": add(scene,"mask","Fragmento de máscara",e["pos"],go)
        elif leaf=="Silk Spool": add(scene,"spool","Fragmento de carrete",e["pos"],go)
        elif leaf.startswith(("Flea Rescue","Lost Flea","Giant Flea Cage")): add(scene,"flea","Pulga perdida",e["pos"],go)
        elif leaf=="Crest Get Shrine": add(scene,"crest",CREST.get(scene,"Emblema"),e["pos"],go)
        elif leaf=="Crest Upgrade Shrine": add(scene,"crest","Mejora del Emblema del Cazador",e["pos"],go)
        elif leaf=="Shrine Weaver Ability": add(scene,"ability",ABIL.get(scene,"Santuario tejedor (habilidad / hechizo de seda)"),e["pos"],go)
        elif leaf=="Silk Needle Spell Get": add(scene,"ability","Pale Nails (hechizo de seda)",e["pos"],go)
        elif leaf=="Silk Heart": add(scene,"silkheart","Corazón de seda",e["pos"],go)
        elif leaf.startswith("Mapper") and "NPC" in leaf: add(scene,"mapper","Shakra (mapas)",e["pos"],go)
        elif leaf in("Craft Pickup","Ladybug Craft Pickup"): add(scene,"craftmetal","Material de fabricación",e["pos"],go)
# dedupe identical scene/cat/position (variants of same scene object)
seen=set(); out=[]
for i in items:
    k=(i["scene"],i["cat"],round(i["u"],2),round(i["v"],2))
    if k not in seen: seen.add(k); out.append(i)
json.dump({"areas":AREA,"rooms":rooms},open(os.path.join(OUT,"rooms.json"),"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
json.dump(out,open(os.path.join(OUT,"items.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=0)
import collections; print(len(rooms),"rooms",len(out),"items",collections.Counter(i["cat"] for i in out))
# Mod data: positions local to the Game_Map_Hornet root (its prefab position is subtracted).
RX,RY=-394.048,66.756
with open(os.path.join(os.path.dirname(__file__),"..","mod","items.tsv"),"w",encoding="utf-8",newline="\n") as f:
    for i in out: f.write(f'{i["cat"]}\t{i["x"]-RX:.3f}\t{i["y"]-RY:.3f}\t{i["name"]}\n')
