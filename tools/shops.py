"""Dumps every ShopItem (vendor, item, cost) to data/shops.json."""
import json,os,re,sys
sys.path.insert(0,os.path.dirname(__file__))
from common import *
RAW=sys.argv[1] if len(sys.argv)>1 else "."
idx=json.load(open(os.path.join(RAW,"asset_index.json")))
VEND={"Grindle":"Grindle","City Merchant":"Jubilana","Forge":"Forja","Architect":"Arquitecto","Mapper":"Shakra","Bonebottom":"Pebb","Belltown":"Frey","Bellhart":"Bellhart (mobiliario)","Pilgrims Rest":"Mort","Ant Merchant":"Mercader de la Senda del Cazador","Bay":"Escila"}
CAT={"Heart Piece":"mask","Silk Spool":"spool","Crest Socket Unlocker":"locket","Tool Pouch Pickup":"pouch","Tool Kit Pickup":"kit","Tool Metal":"craftmetal","Spool Extender":"misc"}
# a CostReference, when the item has one, is the price; its own "cost" is then a leftover
COST={o.path_id:o.read_typetree()["value"] for o in load(AA+"dataassets_assets_assets/dataassets/costs.bundle").objects if o.type.name=="MonoBehaviour" and cls(o)=="CostReference"}
out=[]
for f in set(v[2] for v in idx.values() if v[1]=="ShopItem"):
    env=load(*[AA+d+"/"+f for d in os.listdir(AA) if os.path.isdir(AA+d) and os.path.exists(AA+d+"/"+f)] or [AA+f])
    for o in env.objects:
        if o.type.name=="MonoBehaviour" and cls(o)=="ShopItem":
            d=o.read_typetree(); n=d["m_Name"]; it=idx.get(str((d.get("savedItem") or d.get("item") or {}).get("m_PathID")),[None,None])
            v=next((k for k in VEND if n.startswith(k)),None)
            cat="tool" if (it[1] or "").startswith("ToolItem") else CAT.get(it[0],"map" if v=="Mapper" or n.endswith(" Map") else "misc")
            # when it shows up in the shop: save bools that must be set ("!" = unset) and wishes that must be (or not yet be) completed
            need=[("" if t["BoolValue"] else "!")+t["FieldName"] for g in d["extraAppearConditions"]["TestGroups"] if len(d["extraAppearConditions"]["TestGroups"])==1 for t in g["Tests"] if t["Type"]==0]
            need+=[("" if q["IsCompleted"] else "!")+"quest:"+idx[str(q["Quest"]["m_PathID"])][0] for q in d["questsAppearConditions"] if q["CheckCompleted"]]
            out.append({"vendor":VEND.get(v,"?"),"shopItem":n,"item":it[0] or n.split(" ",1)[1],"cat":cat,"cost":COST.get((d.get("costReference") or {}).get("m_PathID"),d.get("cost")),"metal":d.get("requiredItemAmount",0) if idx.get(str((d.get("requiredItem") or {}).get("m_PathID")),[None])[0]=="Tool Metal" else 0,"pd":d.get("playerDataBoolName") or None,"need":need})
# only what a stock list holds: some ShopItems are never sold (Forge Tacks, Grindle Reserve Bind...). Vendors with no list
# (Skarr links his wares in the scene) keep all theirs.
stock=set()
for f in set(v[2] for v in idx.values() if v[1]=="ShopItemList"):
    env=load(*[AA+d+"/"+f for d in os.listdir(AA) if os.path.isdir(AA+d) and os.path.exists(AA+d+"/"+f)] or [AA+f])
    for o in env.objects:
        if o.type.name=="MonoBehaviour" and cls(o)=="ShopItemList":
            stock|={idx[i][0] for i in re.findall(r"'m_PathID': (-?\d+)",str(o.read_typetree())) if i in idx and idx[i][1]=="ShopItem"}
listed={n.split(" ")[0] for n in stock}
out=[e for e in out if e["shopItem"] in stock or e["shopItem"].split(" ")[0] not in listed]
# a vendor who only sells once found: Jubilana opens her Songclave shop after The Wandering Merchant
VEND_NEED={"Jubilana":["quest:Save City Merchant"],
           "Arquitecto":["hasHarpoonDash"]}  # his floor is 10 units above the corridor, only harpoon rings go up
for e in out: e["need"]=VEND_NEED.get(e["vendor"],[])+[n for n in e["need"] if n not in VEND_NEED.get(e["vendor"],[])]
out.sort(key=lambda x:(x["vendor"],x["cost"] or 0))
json.dump(out,open(os.path.join(os.path.dirname(__file__),"..","web","data","shops.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=0)
print(len(out))
