"""Actual closed/open mesh BVH overlap candidates incl props -> all checked art and true 15-ray face samples. No render."""
from pathlib import Path
import bpy as b,json,sys,collections,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene;j=Path(b.data.filepath).parent;inv=json.loads((j/'inventory.json').read_text())
who={part['object']:actor for actor,sp in inv['actors'].items() for part in sp['parts']}; envs=[n for n,sp in inv['art'].items() if sp['collision_check'] and s.objects[n].type=='MESH']; actors=[n for n in who if s.objects[n].type=='MESH']; props=[n for n in envs if inv['art'][n]['category']=='prop'];pairs=set((a,e) for a in actors for e in envs)|{tuple(sorted((p,e))) for p in props for e in envs if p!=e}; caches={};results=[];out=j/'quick-physical.json'
def tree(n,d):
 o=s.objects[n].evaluated_get(d);mw=o.matrix_world;key=(tuple(x for r in mw for x in r),o.hide_render)
 if n in caches and caches[n][0]==key:return caches[n][1]
 if o.hide_render: rec=None
 else:
  mesh=o.to_mesh()
  try:
   vs=[mw@v.co for v in mesh.vertices];si=[tuple(p.vertices) for p in mesh.polygons]
   if len(si):rec=([min(v[k] for v in vs) for k in range(3)]+[max(v[k] for v in vs) for k in range(3)],BVHTree.FromPolygons(vs,si))
   else:rec=None
  finally:o.to_mesh_clear()
 caches[n]=(key,rec);return rec
for f in range(1,135):
 s.frame_set(f);d=b.context.evaluated_depsgraph_get();tr={n:tree(n,d) for n in set(actors+envs)};over=[]
 for n,m in sorted(pairs):
  if not tr[n] or not tr[m]:continue
  ba,a=tr[n];bb,b2=tr[m]
  if any(ba[k]>bb[k+3]+.00001 or bb[k]>ba[k+3]+.00001 for k in range(3)):continue
  count=len(a.overlap(b2))
  if count:over.append([n,m,count])
 rec=dict(f=f,overlap=over,face={})
 eyes=s.camera.evaluated_get(d).matrix_world.translation
 for actor in (['Mom'] if f<71 else ['Redhead','Mom','Grandpa'] if f<=102 else ['Redhead','Mom','Grandpa']):
  name=actor+' | Head';ob=s.objects[name].evaluated_get(d);hits=collections.Counter()
  for x in [-.35,-.18,0,.18,.35]:
   for z in [-.2,0,.2]:
    target=ob.matrix_world@Vector((x,-.61,z));origin=eyes.copy();line=(target-eyes).normalized();first='NONE'
    for _ in range(25):
     length=(target-origin).dot(line)+.35
     if length<=0:break
     hit,p,_,_,h,_=s.ray_cast(d,origin,line,distance=length)
     if not hit:break
     if not h.evaluated_get(d).hide_render:first=h.name;break
     origin=p+line*.001
    hits[first]+=1
  rec['face'][actor]=dict(hits)
 if 47<=f<=70:
  sole=s.objects['cream felt sole'].evaluated_get(d);gx=s.objects['germ round body'].evaluated_get(d);local=sole.matrix_world.inverted()@gx.matrix_world.translation
  rec['sole_to_germ_centers']=(sole.matrix_world.translation-gx.matrix_world.translation).length
 results.append(rec)
out.write_text(json.dumps(dict(native_sha256=hashlib.sha256((j/'native.blend').read_bytes()).hexdigest(),visible_mesh_only=True,all_scene_frames=results),separators=(',',':')));print('VERIFIED',134)
