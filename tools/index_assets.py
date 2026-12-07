import os,json
from common import *
fs=[]
for n in os.listdir(AA):
    p=AA+n
    if n.startswith(("dataassets","herocollections","globalsettings","heartpiece","silkspool","maps","inventory","globalpool")):
        fs+= [p+"/"+x for x in os.listdir(p)] if os.path.isdir(p) else [p]
print(len(fs))
idx={}
for f in fs:
    env=load(f)
    for o in env.objects:
        if o.type.name=="MonoBehaviour":
            try:
                d=o.read(check_read=False); idx[str(o.path_id)]=[d.m_Name, cls(o), os.path.basename(f)]
            except Exception as e: pass
json.dump(idx,open("asset_index.json","w"))
print(len(idx))
