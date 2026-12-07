import json
from common import *
import os; SP=AA+"atlases_assets_assets/sprites/"; env=load(AA+"maps_assets_all.bundle",*[SP+x for x in os.listdir(SP)])
tr={};gos={};srs={};gms=set()
for o in env.objects:
    t=o.type.name
    if t in("Transform","RectTransform"): tr[o.path_id]=o.read(check_read=False)
    elif t=="GameObject": gos[o.path_id]=o.read(check_read=False)
    elif t=="SpriteRenderer":
        d=o.read(check_read=False); srs[d.m_GameObject.path_id]=d
    elif t=="MonoBehaviour" and cls(o)=="GameMapScene": gms.add(o.read(check_read=False).m_GameObject.path_id)
go2tr={t.m_GameObject.path_id:p for p,t in tr.items()}
def chain(trid):
    c=[]
    while trid in tr: c.append(trid); trid=tr[trid].m_Father.path_id
    return c
def world(trid):
    x=y=0;sx=sy=1
    for t in reversed([tr[i] for i in chain(trid)]):
        x+=t.m_LocalPosition.x*sx; y+=t.m_LocalPosition.y*sy; sx*=t.m_LocalScale.x; sy*=t.m_LocalScale.y
    return x,y,sx,sy
out={}
for g in gms:
    trid=go2tr[g]; name=gos[g].m_Name
    path=[gos[tr[i].m_GameObject.path_id].m_Name for i in reversed(chain(trid))]
    x,y,sx,sy=world(trid); b=None
    sr=srs.get(g)
    if sr and sr.m_Sprite.path_id:
        try:
            sp=sr.m_Sprite.read(); r=sp.m_Rect; ppu=sp.m_PixelsToUnits; pv=sp.m_Pivot
            w=r.width/ppu*abs(sx); h=r.height/ppu*abs(sy)
            b=[round(x-pv.x*w,3),round(y-pv.y*h,3),round(w,3),round(h,3)]
        except Exception as e: b=str(e)
    out[name]={"path":path,"pos":[round(x,3),round(y,3)],"b":b}
json.dump(out,open("map.json","w"),indent=0)
import collections
print(len(out), sum(1 for v in out.values() if isinstance(v["b"],list)))
print(collections.Counter(v["path"][1] if len(v["path"])>1 else "-" for v in out.values()))
print(list(out.items())[:3])
