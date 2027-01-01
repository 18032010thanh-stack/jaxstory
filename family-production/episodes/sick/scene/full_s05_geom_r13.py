"""Nonrender source-normalized framing and true native BVH checks for four exact witnesses. Never renders."""
import bpy as b,json,sys,hashlib,itertools
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene;o=s.objects;c=s.camera;d=b.context.evaluated_depsgraph_get();args=sys.argv[sys.argv.index('--')+1:];inv=json.loads(Path(args[0]).read_text());dest=Path(args[1]);role={p['object']:w for w,a in inv['actors'].items() for p in a['parts']};rows=[]
def typ(n):
 if n.startswith('germ '):return 'germ'
 if 'felt sole' in n or 'felt upper' in n:return 'slipper'
 if n.startswith(('family breakfast bowl','soup surface')):return 'bowl'
 if n.startswith(('honey dining tabletop','table apron foot')):return 'table'
 if n.startswith('continuous sloping stair handrail'):return 'rail'
 if 'rug edge' in n:return 'rug-edge'
 if 'rug centre' in n:return 'rug-centre'
 return role.get(n,'set')
source={24:{'Mom':[.112,.363,.541,.710]},54:{'Mom':[.351,.418,.971,.891],'germ':[0,.303,.454,.694],'slipper':[.455,.444,.64,.565]},78:{'Grandpa':[0,.393,.321,.617],'Redhead':[.314,.359,.70,.553],'Mom':[.667,.418,1,.590],'bowl':[.433,.5,.608,.574],'table':[0,.54,1,.988]},120:{'Grandpa':[.236,.386,.466,.685],'Redhead':[0,.36,.453,.745],'Mom':[.447,.354,1,.769]}}
def readshape(n):
 ob=o[n].evaluated_get(d);m=ob.to_mesh();v=[ob.matrix_world@p.co for p in m.vertices];fs=[tuple(q.vertices) for q in m.polygons];ob.to_mesh_clear();return BVHTree.FromPolygons(v,fs),v
for f in range(1,135):
 s.frame_set(f);memo={};row={'f':f,'k':906+f,'src':(906+f)*2}
 def shape(n):
  if n not in memo:memo[n]=readshape(n)
  return memo[n]
 def ov(a,bb):return len(shape(a)[0].overlap(shape(bb)[0]))
 if 47<=f<=70:
  row['grip']=ov('pink felt upper','Mom | Left Arm')
  row['shoe_head']=sum(ov(n,'Mom | Head') for n in ['cream felt sole','pink felt upper'])
  row['shoe_torso']=sum(ov(n,'Mom | Torso') for n in ['cream felt sole','pink felt upper'])
  row['arm_head']=ov('Mom | Left Arm','Mom | Head')
  row['shoe_hair']={k.name:hh for k in o if k.name.startswith('Mom hair /') and not k.hide_render and (hh:=sum(ov(n,k.name) for n in ['cream felt sole','pink felt upper']))}
  row['germ_intersect']={k:{w.name:nn for w in o if w.name.startswith('germ ') and (nn:=ov(w.name,k))} for k in ['cream felt sole','pink felt upper','Mom | Left Arm','Mom | Head','Mom | Torso']}
 if 71<=f<=102:
  row['cushions']={w+' '+part:ov(w+' | '+part,'Seat cushion '+w) for w in ['Mom','Redhead','Grandpa'] for part in ['Left Leg','Right Leg']}
  row['tables']={w+' '+part:sum(ov(w+' | '+part,n) for n in ['honey dining tabletop','family breakfast bowl 1']) for w in ['Mom','Redhead','Grandpa'] for part in ['Left Leg','Right Leg']}
  if f in (78,83,84):
   row['expression_evaluated']={w:{n.name:round(n.inputs[0].default_value,3) for n in o[w+' | Head'].active_material.node_tree.nodes if n.type=='MIX_RGB' and ('bell' in n.name or 'ordinary' in n.name)} for w in ['Mom','Redhead','Grandpa']}
 if f>=103:
  actors=['Mom','Redhead','Grandpa'];row['run_body_crossings']=[]
  for a,bb in itertools.combinations(actors,2):
   for p,q in itertools.product(['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'],repeat=2):
    c0=ov(a+' | '+p,bb+' | '+q)
    if c0:row['run_body_crossings'].append([a,p,bb,q,c0])
  row['run_soles']={w:min(p.z for L in ['Right','Left'] for p in shape(w+' | '+L+' Leg')[1]) for w in actors}
 if f in source:
  fc=cam=c.evaluated_get(d);fr=fc.data.view_frame(scene=s);lo=[min(v[k] for v in fr) for k in (0,1)];hi=[max(v[k] for v in fr) for k in (0,1)];W,H=90,160;P=fc.matrix_world.translation;Q=fc.matrix_world.to_quaternion();v=[];tt=[];ids=[]
  for oo in o:
   if oo.type!='MESH' or oo.hide_render or not oo.visible_camera:continue
   ob=oo.evaluated_get(d);M=ob.matrix_world
   if (M.translation-P).length>fc.data.clip_end*1.75:continue
   me=ob.to_mesh();k=len(v);v.extend(M@p.co for p in me.vertices);me.calc_loop_triangles();tt.extend([k+j for j in p.vertices] for p in me.loop_triangles);ids.extend([typ(oo.name)]*len(me.loop_triangles));ob.to_mesh_clear()
  tree=BVHTree.FromPolygons(v,tt,all_triangles=True);sets=defaultdict(list)
  for y in range(H):
   for x in range(W):
    vv=Q@Vector((lo[0]+(hi[0]-lo[0])*(x+.5)/W,hi[1]-(hi[1]-lo[1])*(y+.5)/H,fr[0].z));_,_,idx,_=tree.ray_cast(P,vv.normalized(),fc.data.clip_end);sets[ids[idx] if idx is not None else 'empty'].append((x,y))
  row['first_visibility']={n:{'ltrb':[round(min(t[0] for t in a)/W,4),round(min(t[1] for t in a)/H,4),round((max(t[0] for t in a)+1)/W,4),round((max(t[1] for t in a)+1)/H,4)],'area':round(len(a)/(W*H),4)} for n,a in sets.items()};row['source_estimates']=source[f]
 rows.append(row)
dest.write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'grid':[90,160],'local_nonrender_only':True,'rows':rows},indent=1))
