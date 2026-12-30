"""Validate canonical editable R6 role identities using actual stored rest mesh and pivots."""
import bpy as b,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from guard import mesh_identity
j=json.load(open(Path(__file__).resolve().parent.parent/'cast/registry.json'));P=b.data.objects;parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];rows=[]
for roleid,x in j['identities'].items():
 r=P.get(x['role_object'])
 if r is None or not all(P.get(r.name+' '+n) and P.get(r.name+' | '+n) for n in parts):continue
 got=mesh_identity(r,[(P[r.name+' '+n],P[r.name+' | '+n]) for n in parts]);assert got==x['rig_sha256'],roleid;rows.append(roleid)
print('Verified original R6 role identities:',rows)
