import os,json,re
from multiprocessing import Pool
def work(f):
    from common import load,cls,SC
    import json
    idx=json.load(open("asset_index.json"))
    env=load(SC+f); objs={}
    for o in env.objects:
        if o.assets_file.name.endswith(".sharedAssets") : pass
        objs[(o.assets_file.name,o.path_id)]=o
    tr={}; gos={}
    for o in env.objects:
        t=o.type.name
        if t=="Transform" or t=="RectTransform":
            d=o.read(check_read=False); tr[o.path_id]=d
        elif t=="GameObject":
            d=o.read(check_read=False); gos[o.path_id]=d
    go2tr={}
    for pid,t in tr.items(): go2tr[t.m_GameObject.path_id]=pid
    def wpos(trid):
        x=y=0.0; sx=sy=1.0; n=0
        chain=[]
        while trid and trid in tr and n<50:
            chain.append(tr[trid]); trid=tr[trid].m_Father.path_id; n+=1
        for t in reversed(chain):
            lp=t.m_LocalPosition; ls=t.m_LocalScale
            x+=lp.x*sx; y+=lp.y*sy; sx*=ls.x; sy*=ls.y
        return round(x,2),round(y,2)
    def path(trid):
        names=[];n=0
        while trid and trid in tr and n<50:
            g=gos.get(tr[trid].m_GameObject.path_id); names.append(g.m_Name if g else "?"); trid=tr[trid].m_Father.path_id; n+=1
        return "/".join(reversed(names))
    out=[]
    for o in env.objects:
        if o.type.name!="MonoBehaviour": continue
        c=cls(o)
        if c not in ("CollectableItemPickup","PersistentBoolItem","PersistentIntItem","RestBench","BellBench","SavedFleaActivator","ShellShard","SilkSpool","RosaryCache","RosaryCacheShrine","RosaryCacheHanging","TransitionPoint","MemoryOrbSceneMap","QuestBoardInteractable","SteelSoulQuestSpot","ItemReceptacle","CollectableRelicBoard","GenericPickup","PersistentEnemyItemDrop","SavedItemTrackerMarker"): continue
        try: d=o.read_typetree()
        except Exception: continue
        gid=d["m_GameObject"]["m_PathID"]; trid=go2tr.get(gid)
        e={"c":c,"go":path(trid),"pos":wpos(trid)}
        if c in ("CollectableItemPickup","PersistentEnemyItemDrop","GenericPickup","SavedItemTrackerMarker"):
            for k in ("item","Item","itemDrop","savedItem"):
                if isinstance(d.get(k),dict) and "m_PathID" in d[k]:
                    e["item"]=idx.get(str(d[k]["m_PathID"]),[str(d[k]["m_PathID"])])[:2]
        if c in ("PersistentBoolItem","PersistentIntItem"):
            e["data"]={k:v for k,v in d.get("itemData",{}).items()} if isinstance(d.get("itemData"),dict) else None
        if c=="TransitionPoint":
            e["to"]=d.get("targetScene"); e["gate"]=d.get("entryPoint")
        out.append(e)
    # scene size from tk2dTileMap
    size=None
    for o in env.objects:
        if o.type.name=="MonoBehaviour" and cls(o)=="tk2dTileMap":
            try: d=o.read_typetree(); size=[d.get("width"),d.get("height")]; break
            except Exception: pass
    return f[:-7],{"size":size,"objs":out}
if __name__=="__main__":
    from common import SC
    fs=sorted(os.listdir(SC))
    with Pool(8) as p: r=dict(p.map(work,fs,chunksize=4))
    json.dump(r,open("scenes.json","w"),indent=0)
