"""Direct metric supplement to the stock collector. No rendering, approvals, or raw assets.
Load the identical provider native stage, retain source ordinals when summarizing.
All passes here describe measured geometry only, not role semantics or picture approval.
"""
import bpy as b, json, sys, hashlib, collections
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

def active_pairs():
 S=b.context.scene;O=b.data.objects
 actors=['DAD | R6','BabySister','Redhead']
 props=['P01 unique carry-size fire engine','First claim sign','First gate sign','Entry maple floor','Entry rug']
 def geo(a):return [x for x in [O[a],*O[a].children_recursive] if x.type=='MESH']
 def box(o):
  v=[o.matrix_world@V(q) for q in o.bound_box]
  return [(min(q[i] for q in v),max(q[i] for q in v)) for i in range(3)]
 def meet(a,d):return all(l<j and q<h for (l,h),(q,j) in zip(a,d))
 def tree(o):
  g=o.to_mesh()
  try:return BVHTree.FromPolygons([o.matrix_world@v.co for v in g.vertices],[tuple(p.vertices) for p in g.polygons])
  finally:o.to_mesh_clear()
 def pose(names,ev):
  r={}
  for group in names:
   for x in geo(group):
    o=x.evaluated_get(ev)
    if not o.hide_render:r[x.name]=(group,o,box(o))
  return r
 events=collections.defaultdict(list)
 for f in range(1,221):
  S.frame_set(f);e=b.context.evaluated_depsgraph_get()
  p=pose(actors,e);q=pose(props,e);T={}
  for a,(g,o,B) in p.items():
   for k,(gg,d,C) in q.items():
    if not meet(B,C):continue
    if a not in T:T[a]=tree(o)
    if k not in T:T[k]=tree(d)
    n=len(T[a].overlap(T[k]))
    if n:events[(g,a,gg,k)].append([f,n])
 doc=[]
 for (role,x,prop,y),vals in sorted(events.items()):
  f=[u for u,n in vals];m=max(n for _,n in vals)
  doc.append({'actor_group':role,'actor_mesh':x,'prop_group':prop,'prop_mesh':y,'start':min(f),'end':max(f),'n':len(f),'max_pairs':m,'all':vals})
 return {"frames":220,"rows":doc}

def actual_metrics():
 O=b.data.objects;S=b.context.scene
 T=O['P01 unique carry-size fire engine mesh 0']
 Dad=O['DAD | R6'];Baby=O['BabySister'];Red=O['Redhead']
 actors={'dad':Dad,'baby':Baby,'red':Red}
 portsets={
  '01A':{'dad':['R6 | Head','Pal Hair | 63690008','Left Hand | sculpt','Right Hand | sculpt'],'toy':[T.name]},
  '01B':{'dad':['R6 | Head','Pal Hair | 63690008','Left Hand | sculpt','Right Hand | sculpt'],'toy':[T.name]},
  '01C':{'dad':['R6 | Head'],'baby':['BabySister | Head','BabySister hair'],'toy':[T.name],'sign':['First claim sign lacquered placard','First claim sign neutral print']},
  '01D':{'baby':['BabySister | Head','BabySister hair','BabySister | Left Arm'],'toy':[T.name],'dad_intent':['Right Hand | sculpt']},
  '01E':{'dad':['R6 | Head','Pal Hair | 63690008','Left Hand | sculpt','Right Hand | sculpt'],'toy':[T.name],'sign':['First gate sign lacquered placard','First gate sign neutral print']},
  '01F':{'dad':['R6 | Head','Pal Hair | 63690008','Left Hand | sculpt','Right Hand | sculpt'],'toy':[T.name],'red':['Redhead | Head','Redhead hair']},
 }
 def geo(o,d):
  p=o.evaluated_get(d);m=p.to_mesh()
  try:return [p.matrix_world@v.co for v in m.vertices],[tuple(x.vertices) for x in m.polygons],p.hide_render
  finally:p.to_mesh_clear()
 def tube(g):return BVHTree.FromPolygons(*g[:2])
 def positions(o,g):
  c=sum(g[0],V())/len(g[0]);return list(c),[(min(v[i] for v in g[0]),max(v[i] for v in g[0])) for i in range(3)]
 def pp(p,g,k=3):return round(p,k)
 data=[];tracks=[]
 for f in range(1,221):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get();cut=S.camera.name[:3]
  relevant={p for e in portsets[cut].values() for p in e if p in O}
  groups={p:geo(O[p],d) for p in relevant}
  iv=S.camera.matrix_world.normalized().inverted()
  v0,v1,v2=S.camera.data.view_frame(scene=S)[:3]
  rx=(v2.x/-v2.z,v1.x/-v1.z);ry=(v1.y/-v1.z,v0.y/-v0.z)
  def pro(c):
   p=iv@c; zz=-p.z
   if not zz:return V((.5,.5,0))
   return V(((p.x/zz-rx[0])/(rx[1]-rx[0]),(p.y/zz-ry[0])/(ry[1]-ry[0]),zz))
  if f in (16,42,76,100,124,143,206):
   assert all((world_to_camera_view(S,S.camera,c)-pro(c)).length<2e-5 for c in groups[T.name][0][::93])
  margin={}
  for role,ls in portsets[cut].items():
   xy=[]
   for n in ls:
    if n not in groups:continue
    v=groups[n]
    if not v[2]:
     xy.extend(pro(c) for c in v[0])
   if xy: margin[role]=[round(x,6) for x in (min(q.x for q in xy),max(q.x for q in xy),min(q.y for q in xy),max(q.y for q in xy),min(q.z for q in xy))]
  tg=groups[T.name];tv=tube(tg)
  grip={}
  live=('Left Hand | sculpt','Right Hand | sculpt','Left Arm | sculpt','Right Arm | sculpt')
  if 45<=f<=125:live+=('BabySister | Left Arm','BabySister | Right Arm')
  for n in live:
   g=groups.get(n) or geo(O[n],d)
   v,c,h=g;at=tube(g)
   ds=[tv.find_nearest(p)[3] for p in v[::max(1,len(v)//80)]]
   grip[n]={'min_z':round(min(p.z for p in v),6),'nearest':round(min(z for z in ds if z is not None),6),
            'overlap':len(tv.overlap(at)), 'center':[round(x,5) for x in (sum(v,V())/len(v))]}
  if f in (16,41,46,56,75,83,91,92,98,102,106,109,112,115,118,125,126,143,167,170,171,172,176,190,196,197,206,219,220):
   for side in ('Left','Right'):
    bo=Dad.pose.bones[side+' Arm']; bh=Dad.pose.bones[side+' Hand']
    local={'frame':f,'side':side, 'arm_head':list(Dad.matrix_world@bo.head),'arm_tail':list(Dad.matrix_world@bo.tail),'palm_bone':list(Dad.matrix_world@bh.head),'palm_end':list(Dad.matrix_world@bh.tail)}
    tracks.append(local)
  data.append({'f':f,'cut':cut,'camera':margin,'toy_bbox':positions(T,tg)[1],'grip':grip})
 return {"frames":len(data),"rows":data,"true_arm_tracks":tracks}

def architecture():
 O=b.data.objects;S=b.context.scene
 actors=[O[k] for k in ('DAD | R6','Redhead','BabySister','P01 unique carry-size fire engine')]
 parts=[o for root in actors for o in root.children_recursive if o.type=='MESH']
 walls=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('Entry west wall','Entry east wall','Entry seam header','Door clear stained casing','Door real thickness','Door stained lintel','Entry hall inner panel','Entry hall outer panel','R23 Entry ','R23 Lounge ','R23 Hall '))]
 def world_bounds(o):
  pts=[o.matrix_world@V(q) for q in o.bound_box]
  return [(min(q[k] for q in pts),max(q[k] for q in pts)) for k in range(3)]
 def overlap(a,c):return all(l<=h2 and l2<=h1 for (l,h1),(l2,h2) in zip(a,c))
 def tree(o):
  m=o.to_mesh()
  try:return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(q.vertices) for q in m.polygons])
  finally:o.to_mesh_clear()
 rows=[];total=0
 for f in range(1,221):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get()
  frame_parts=[(o.name,e,world_bounds(e)) for o in walls for e in [o.evaluated_get(d)] if not e.hide_render]
  for obj in parts:
   o=obj.evaluated_get(d)
   if o.hide_render:continue
   box=world_bounds(o);candidates=[(n,e) for n,e,w in frame_parts if overlap(box,w)]
   if not candidates:continue
   source=tree(o);total+=len(candidates)
   for n,t in candidates:
    count=len(source.overlap(tree(t))); 
    if count:rows.append([f,obj.name,n,count])
 return {"frames":220,"evaluated_pairs":total,"hits":rows}

def prone_support():
 O=b.data.objects;S=b.context.scene
 parts=['Torso | sculpt','Left Leg | sculpt','Right Leg | sculpt','Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt','P01 unique carry-size fire engine mesh 0']
 Q=[]
 for f in range(172,221):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get();ss={}
  for n in parts:
   p=O[n].evaluated_get(d);m=p.to_mesh()
   try:
    pts=[p.matrix_world@v.co for v in m.vertices]
    ss[n]=[min(v.z for v in pts),max(v.z for v in pts)]
   finally:p.to_mesh_clear()
  Q.append((f,ss))
 return [{"frame":f,"minmax":x} for f,x in Q]


def main():
 root=Path(sys.argv[sys.argv.index("--")+1]).resolve()
 native=Path(b.data.filepath).resolve()
 spec=json.loads((root/"spec.json").read_text())
 assert native==(root/spec["native_blend"]).resolve() and spec["output_ordinals"]==[0,219]
 doc={"schema":1, "method":"actual-reopened-episode-native-contact-projection-supplement",
      "native_sha256":hashlib.sha256(native.read_bytes()).hexdigest(),
      "official_output_ordinals":spec["output_ordinals"],
      "physical_frames_including_one_cut_neighbor":[1,220],
      "review_issue_families":["FAM04-S01-BABY-TOYBODY-001","FAM04-S01-DAD-PRONEHEAD-002",
                               "FAM04-S01-REDSIGN-003","FAM04-S01-PRONE-ARMFLOOR-004"],
      "active_prop_pairs":active_pairs(), "architecture":architecture(),
      "actual_contacts_projections":actual_metrics(), "prone_floor":prone_support()}
 (root/"opening-motion-numeric.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
 print("Actual same-provider stage graph supplement:", len(doc["active_prop_pairs"]["rows"]),"groups,",
      len(doc["architecture"]["hits"]),"structural intersections; no artistic decision",flush=True)
if __name__=="__main__":main()
