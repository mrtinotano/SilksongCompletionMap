import os,json,re
from multiprocessing import Pool
RX=re.compile(r"^(Heart Piece|Silk Spool|Flea Rescue (?!Activation|Scene).*|Lost Flea|Giant Flea Cage|Crest Get Shrine|Shrine Weaver Ability|Silk Heart|Silk Needle Spell Get|Get Glow|Mapper.*NPC|Memento Pickup|Craft Pickup|Ladybug Craft Pickup|Needolin|Shrine Weaver HarpoonDash|Crest Upgrade Shrine|New Crest Orb|Shell Shard Collectable.*|Memory Orb)( \(\d+\))?$")
def work(f):
    from common import load,SC
    env=load(SC+f); tr={};gos={}
    for o in env.objects:
        if o.type.name in("Transform","RectTransform"): tr[o.path_id]=o.read(check_read=False)
        elif o.type.name=="GameObject": gos[o.path_id]=o.read(check_read=False)
    g2t={t.m_GameObject.path_id:p for p,t in tr.items()}
    out=[]
    for gid,g in gos.items():
        if not RX.match(g.m_Name) or gid not in g2t: continue
        c=[];t=g2t[gid]
        while t in tr: c.append(tr[t]); t=tr[t].m_Father.path_id
        x=y=0;sx=sy=1
        for q in reversed(c): x+=q.m_LocalPosition.x*sx; y+=q.m_LocalPosition.y*sy; sx*=q.m_LocalScale.x; sy*=q.m_LocalScale.y
        p="/".join(gos[q.m_GameObject.path_id].m_Name for q in reversed(c))
        out.append({"go":p,"pos":[round(x,2),round(y,2)]})
    return f[:-7],out
if __name__=="__main__":
    from common import SC
    with Pool(8) as p: r=dict(p.map(work,sorted(os.listdir(SC)),chunksize=4))
    json.dump({k:v for k,v in r.items() if v},open("named.json","w"),indent=0)
