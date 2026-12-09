"""Key-locked doors -> locks.json: scene, the door's save flag (scene, id), key item, position."""
import json
from multiprocessing import Pool
SCN=["belltown","crawl_02","dock_12","dust_02","hang_06","room_forge","under_17","ward_01","ward_02","slab_03","slab_05","slab_14","slab_15","slab_16","slab_21","slab_23"]
SLAB={"HasSlabKeyA":"Slab Key A","HasSlabKeyB":"Slab Key B","HasSlabKeyC":"Slab Key C"}
def work(f):
    from common import load,cls,SC
    idx=json.load(open("asset_index.json")); real=json.load(open("scene_names.json")).get(f,f)
    env=load(SC+f+".bundle"); tr={};gos={};mb={}
    for o in env.objects:
        t=o.type.name
        if t in("Transform","RectTransform"): tr[o.path_id]=o.read(check_read=False)
        elif t=="GameObject": gos[o.path_id]=o.read(check_read=False)
        elif t=="MonoBehaviour": mb[o.path_id]=o
    g2t={t.m_GameObject.path_id:p for p,t in tr.items()}
    def up(gid):
        r,t=[],g2t.get(gid)
        while t in tr: r.append(tr[t].m_GameObject.path_id); t=tr[t].m_Father.path_id
        return r
    def pos(gid):
        x=y=0.0;sx=sy=1.0
        for g in reversed(up(gid)):
            t=tr[g2t[g]];x+=t.m_LocalPosition.x*sx;y+=t.m_LocalPosition.y*sy;sx*=t.m_LocalScale.x;sy*=t.m_LocalScale.y
        return [round(x,2),round(y,2)]
    def flag(pid):
        o=mb.get(pid)
        if not o: return None
        d=o.read_typetree()["itemData"]; g=gos[o.read(check_read=False).m_GameObject.path_id]
        return [d["SceneName"] or real, d["ID"] or g.m_Name]
    out=[]
    for pid,o in mb.items():
        c=cls(o); b=o.read(check_read=False); gid=b.m_GameObject.path_id; g=gos.get(gid)
        if not g: continue
        path="/".join(gos[x].m_Name for x in reversed(up(gid)))
        if "Demo" in path: continue
        if c=="ItemReceptacle":
            d=o.read_typetree(); key=idx.get(str(d["requiredItem"]["m_PathID"]),[None])[0]
            out.append({"go":path,"key":key,"flag":flag(d["persistent"]["m_PathID"]),"pd":d["playerDataBool"] or None,"pos":pos(gid)})
        elif c=="PlayMakerFSM" and g.m_Name.startswith("Slab Lock"):
            v=o.read_typetree()["fsm"]["variables"]["stringVariables"]
            k=next((x["value"] for x in v if x["name"]=="Required Key"),None)
            pb=next((p for p,m in mb.items() if m.read(check_read=False).m_GameObject.path_id==gid and cls(m)=="PersistentBoolItem"),None)
            out.append({"go":path,"key":SLAB.get(k,k),"flag":flag(pb),"pos":pos(gid)})
    return f,out
if __name__=="__main__":
    with Pool(8) as p: r=dict(p.map(work,SCN))
    json.dump(r,open("locks.json","w"),indent=1)
    for k,v in r.items():
        for e in v: print(k,e)
