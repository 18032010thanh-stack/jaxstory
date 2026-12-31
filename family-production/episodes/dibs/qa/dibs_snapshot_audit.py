from pathlib import Path
import bpy,json,hashlib,sys,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
raw=Path(sys.argv[sys.argv.index('--')+1]);file=Path(sys.argv[sys.argv.index('--')+2]);snap=json.loads(raw.read_text());s=bpy.context.scene
def mesh(n,d):
 e=s.objects[n].evaluated_get(d);m=e.to_mesh();pts=[e.matrix_world@v.co for v in m.vertices];faces=[list(p.vertices) for p in m.polygons];tree=BVHTree.FromPolygons(pts,faces);e.to_mesh_clear();return pts,faces,tree
klass={}; fcount=collections.Counter();occ=collections.defaultdict(list);near=inside=0
for k in range(114):
 s.frame_set(k+1);d=bpy.context.evaluated_depsgraph_get();c=snap['cinematic'][str(k)];fcount[c['camera']['active']]+=1;near+=bool(c['near_clip_geometry']);inside+=bool(c['camera_inside_closed_solid'])
 for a,b,num in snap['diagnostics'][str(k)]['intersection_candidates']:
  h=s.objects[a].evaluated_get(d).hide_render;g=s.objects[b].evaluated_get(d).hide_render
  if h or g:label='FALSE_POSITIVE: hidden plot accessory not present in rendered scene'
  elif b=='SharedRemote.BodyAndKeys' and a in ['Redhead | Left Arm','Brother | Right Arm']:label='INTENTIONAL_CONTACT: physical tug/held prop; later release'
  elif {a,b}=={'Living.ClockMinute','Living.ClockHour'}:label='CHECK_CLOCK'
  else:label='UNRESOLVED'
  pair=a+' -> '+b;occ[pair].append(k);klass.setdefault(pair,set()).add(label)
p,fp,bt=mesh('Living.ClockMinute',d);q,fq,ut=mesh('Living.ClockHour',d);hits=bt.overlap(ut);centers=[]
for i,j in hits:centers.append(sum((p[v] for v in fp[i]),Vector())/len(fp[i]))
result={'sha':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'snapshot_sha':hashlib.sha256(raw.read_bytes()).hexdigest(),'actual_frames':len(snap['frames']),'camera_counts':dict(fcount),'camera_near_geometry_frames':near,'camera_inside_solid_frames':inside,'intersection_groups':[dict(pair=k,from_k=min(v),to_k=max(v),frame_count=len(v),classification=sorted(klass[k]))for k,v in occ.items()],'clock_sample':{'objects':[list(s.objects[n].matrix_world.translation) for n in ('Living.ClockMinute','Living.ClockHour')],'possible_crossing_centers_bounds':[[min(p[a]for p in centers),max(p[a]for p in centers)] for a in range(3)]}}
file.write_text(json.dumps(result,indent=2));print('A5_NATIVE',result['actual_frames'],result['sha'],fcount,near,inside,len(occ));print('CLOCK',result['clock_sample'])
