"""Measure true evaluated head and story-prop mesh framing, not object-origin proxies."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy as b
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
S=b.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
def mesh_leaf(o):
 return [q for q in (o,*o.children_recursive) if q.type=='MESH' and not q.hide_render]
def bounds(cam,dep,meshes):
 frame=cam.data.view_frame(scene=S)
 xmin,xmax=min(t.x for t in frame),max(t.x for t in frame)
 ymin,ymax=min(t.y for t in frame),max(t.y for t in frame)
 front=-frame[0].z
 raw=[]
 for o in meshes:
  z=o.evaluated_get(dep);m=z.to_mesh()
  try:
   v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
   if not v.size:continue
   W=np.asarray((cam.matrix_world.inverted()@z.matrix_world),dtype=np.float64)
   q=v@W[:3,:3].T+W[:3,3]
   remaining=-q[:,2]
   if cam.data.type=='PERSP':
    s=q.copy();s[:,:2]*=(front/remaining)[:,None]
   else:s=q
   r=np.column_stack([(s[:,0]-xmin)/(xmax-xmin),(s[:,1]-ymin)/(ymax-ymin),remaining])
   sample=world_to_camera_view(S,cam,z.matrix_world@m.vertices[0].co)
   assert np.max(np.abs(r[0]-np.asarray(sample,dtype=float)))<3e-5
   raw.append(r)
  finally:z.to_mesh_clear()
 if not raw:return None
 V=np.concatenate(raw,axis=0)
 return [float(V[:,0].min()),float(V[:,1].min()),float(V[:,0].max()),float(V[:,1].max()),float(V[:,2].min())]
hero={
 '01A':['Fridge lower functional pull'],
 '01A2':['Fridge lower functional pull'],
 '01B':[],
 '01C':['Single real blue toothbrush'],
 '01D':['Two-sided ivory sign plate'],
 '01E':['Fridge empty blue glass shelf'],
}
rows=[]
a0=S.frame_start;a1=S.frame_end
for f in range(a0,a1+1):
 S.frame_set(f)
 dep=b.context.evaluated_depsgraph_get()
 c=S.camera
 k=c.name.split()[0]
 assert k in hero
 dad=k!='01E'
 H=[S.objects[p] for p in (['R6 | Head','Pal Hair | 63690008'] if dad else ['Redhead | Head','Redhead hair'])]
 props={p:bounds(c,dep,mesh_leaf(S.objects[p])) for p in hero[k] if p in S.objects}
 rows.append({'output_ordinal':f-1,'camera':c.name,'raw_head_hair_xyxy_depth':bounds(c,dep,H),'props':props})
d={'method':'actual evaluated vertex framing; complete all-frame subject and key prop bounds no render',
   'native_sha256': hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows}
out.write_text(json.dumps(d,indent=2)+'\n')
for key in hero:
 sub=[r for r in rows if r['camera'].split()[0]==key]
 q=[r['raw_head_hair_xyxy_depth'] for r in sub]
 if q:
  print(key,'HEAD_HAIR',
     round(min(v[0] for v in q),5),round(min(v[1] for v in q),5),
     round(max(v[2] for v in q),5),round(max(v[3] for v in q),5),
     'edge_clip_count',sum(any((x<0,y<0,X>1,Y>1)) for x,y,X,Y,z in q),
     'prop',[(n,[round(min(z['props'][n][0] for z in sub),4),round(min(z['props'][n][1] for z in sub),4),round(max(z['props'][n][2] for z in sub),4),round(max(z['props'][n][3] for z in sub),4)]) for n in hero[key] if n in sub[0]['props']])
for i in (13,47,63,90,125):
 r=next(z for z in rows if z['output_ordinal']==i)
 print(i,r['raw_head_hair_xyxy_depth'],r['props'])
