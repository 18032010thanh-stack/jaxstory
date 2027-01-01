"""Reopened exact scoped R28 provider native proof; no picture rendering."""
import sys,json,hashlib,math,itertools
from pathlib import Path
import bpy as b
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
job,legacy=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(legacy.resolve().parent))
NS={'__file__':str(legacy.resolve()),'__name__':'face_native_helpers'}
exec(compile(legacy.read_text().split('interval=sorted')[0],str(legacy),'exec'),NS)
S=b.context.scene; O=b.data.objects
D=O['DAD | R6'];B=O['BabySister']; H=O['R6 | Head'];BH=O['BabySister | Head'];T=O['P01 unique carry-size fire engine mesh 0']; P=O['Right Hand | sculpt']; A=O['Right Arm | sculpt']; F=O['R23 Lounge support matched rug']
Q=O['First claim sign lacquered placard']
RO=O['Redhead | Head']
other=[O[n]for n in ('R6 | Head','Torso | sculpt','Pal Hair | 63690008','Left Arm | sculpt','Left Hand | sculpt','Left Leg | sculpt','Right Leg | sculpt')]
baby=[x for x in B.children_recursive if x.type=='MESH']
legs=[O[n+' Leg | sculpt']for n in ('Left','Right')]
def live(x):
 while x:
  if x.hide_render:return False
  x=x.parent
 return True
def evaluated(x):return x.evaluated_get(b.context.evaluated_depsgraph_get())
def geometry(o):
 e=evaluated(o);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(x.vertices)for x in m.polygons]
 finally:e.to_mesh_clear()
def tree(o):return BVHTree.FromPolygons(*geometry(o))
def samples(o,n=100):
 v=geometry(o)[0];return v[::max(1,len(v)//n)]
def bounds(o,c):
 e=evaluated(o);return [PJ(S,c,e.matrix_world@V(x))for x in e.bound_box]
def fits(c,p,m=.0):
 v=PJ(S,c,p);return v.z>0 and min(v.x,1-v.x,v.y,1-v.y)>m
def sols(ground,o):
 pts=geometry(o)[0];z=min(p.z for p in pts);g=[]
 for p in pts:
  if p.z>z+.048:continue
  h,_,__,___=ground.ray_cast(p+V((0,0,.3)),V((0,0,-1)),.8)
  if h is not None:g.append(p.z-h.z)
 assert g,o.name
 return min(g)
def mark_baby():
 S.frame_set(103);g=b.context.evaluated_depsgraph_get();e=BH.evaluated_get(g);m=e.to_mesh();m.calc_loop_triangles()
 try:
  n=next(x for x in BH.data.materials[0].node_tree.nodes if x.type=='TEX_IMAGE' and x.label=='Verified original Misc 44')
  assert n.image and n.image.packed_file
  w,h=n.image.size;raw=n.image.pixels;uv=m.uv_layers.active.data;ans={}
  for k,(u,v)in {'left_eye':(.28,.70),'right_eye':(.69,.70),'smile':(.50,.40)}.items():
   ink=[]
   for ax,ay in itertools.product(range(-70,71,3),repeat=2):
    px=u+ax/w;py=v+ay/h
    if not 0<px<1 or not 0<py<1:continue
    at=(int(px*w)+int(py*h)*w)*4
    r,g,z,a=raw[at:at+4]
    if max(r,g,z)<.2 and a>.86:ink.append((ax*ax+ay*ay,V((px,py))))
   assert ink,k
   _,p=min(ink,key=lambda z:z[0]);vv=[]
   for t in m.loop_triangles:
    w0=NS['uvcoords'](*(uv[i].uv for i in t.loops),p)
    if w0 is not None:vv.append((sum((m.vertices[j].co*v for j,v in zip(t.vertices,w0)),V()),t.normal.copy()))
   assert len(vv)==1,(k,len(vv));ans[k]=vv[0]
  return ans
 finally:e.to_mesh_clear()
purple=mark_baby()
def visibility(forest,c,role,coords):
 e=evaluated(role);eye=c.matrix_world.translation;out={}
 for k,(local,N)in coords.items():
  wp=e.matrix_world@local;v=wp-eye
  name,z,pt=NS['first'](forest,eye,v.normalized(),v.length+.025)
  ok=name==role.name and pt is not None and (wp-pt).length<.025
  out[k]={'actual_face_sample':name,'visible_in_frame':bool(ok and fits(c,wp)),'facing_dot':(e.matrix_world.to_quaternion()@N).dot(-v.normalized())}
 return out
room=[o for o in S.objects if o.type in ('MESH','FONT') and o.name.startswith('R23 Lounge ')]
grouplist=[*NS['dynamic'],*room]
crows=[];drows=[]
dadmark={k:(q[2][0],q[2][1])for k,q in NS['marks'][59]['features'].items()}
for f in range(45,126):
 S.frame_set(f);dg=b.context.evaluated_depsgraph_get();cam=S.camera
 possible=[x for x in NS['live'](grouplist,dg)if live(x)]
 forest=(NS['BV'](list({x.name:x for x in possible}.values())),)
 if f<=91:
  seen=visibility(forest,cam,H,dadmark)
  width=max(v.x for v in bounds(Q,cam))-min(v.x for v in bounds(Q,cam))
  fits_roles={o.name:all(p.z>0 and min(p.x,1-p.x,p.y,1-p.y)>=0 for p in bounds(o,cam))for o in (BH,RO)}
  assert all(x['visible_in_frame'] for x in seen.values()) and width>.42 and all(fits_roles.values()),('pledge true readable cause',f,seen,width,fits_roles)
  placard=[ob for ob in O['First claim sign'].children_recursive if ob.type in ('MESH','FONT')and live(evaluated(ob))]
  redbody=[ob for ob in O['Redhead'].children_recursive if ob.type=='MESH' and live(evaluated(ob))]
  hits=[]
  for ob in redbody:
   objtree=tree(ob)
   for signpart in placard:
    count=len(objtree.overlap(tree(signpart)))
    if count:hits.append([ob.name,signpart.name,count])
  assert not hits,('actual unwanted older-claim-sign contact after source clearance',f,hits)
  crows.append({'f':f,'source_ordinal':2*(f-1),'real_dad_facial_uv':seen,'pledge_width':width,'child_older_in_frame':fits_roles,'older_claim_sign_collision_groups':hits});continue
 bshade=visibility(forest,cam,BH,purple)
 assert all(x['visible_in_frame'] for x in bshade.values()),('child face must resolve before pickup',f,bshade)
 tv=tree(T);hits=len(tv.overlap(tree(P)))
 floor=tree(F);feet={o.name:sols(floor,o)for o in legs}
 other_hits={o.name:len(tv.overlap(tree(o)))for o in [A,*other,*baby] if live(evaluated(o))}
 assert not any(other_hits.values()) and all(.005<=v<=.011 for v in feet.values()),('body/ground current proof',f,feet,other_hits)
 z=min(v.z for v in geometry(T)[0]);assert abs(z-.053)<.001 if f<=120 else z>.10
 assert (hits==0 if f<120 else 7<=hits<=180),('real pickup causality',f,hits,z)
 visible_toy_samples=sum(fits(cam,v)for v in samples(T,700))
 assert visible_toy_samples>0,('same departing toy must stay at least partially visible through source248',f)
 drows.append({'f':f,'source_ordinal':2*(f-1),'child_real_uv':bshade,'supported_parent_sole_gaps':feet,'true_pickup_contact_triangles':hits,'actual_toy_min_z':z,'toy_visible_samples':visible_toy_samples})
# Actual reopened style scope; verify it does not substitute camera-only palette for any actor.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r28_bright_cartoon_palette import LOUNGE,HALL,TIMED_HALL_ONLY,REQUIRED,ACTORS
subjects=set(LOUNGE)|set(HALL)|set(TIMED_HALL_ONLY);style=[]
for oid in subjects:
 ob=O.get(oid)
 if ob is None:assert oid not in REQUIRED;continue
 m=ob.material_slots[0].material;nodes=m.node_tree.nodes
 assert m.get('EP04_R28_camera_color')
 shader=nodes['EP04 R28 softly retain shading on real room geometry']
 v=nodes['EP04 R28 camera ambient blend amount']
 assert v.inputs[0].links[0].from_node.type=='LIGHT_PATH' and v.inputs[0].links[0].from_socket.name=='Is Camera Ray'
 assert shader.inputs[0].links[0].from_node==v and shader.inputs[1].is_linked
 if oid in TIMED_HALL_ONLY:
  for f,z in ((1,0),(171,0),(172,TIMED_HALL_ONLY[oid][2]),(220,TIMED_HALL_ONLY[oid][2]),(221,0)):
   S.frame_set(f);assert abs(v.inputs[1].default_value-z)<1e-6
 style.append([oid,m['EP04_R28_camera_color'],shader.inputs[1].links[0].from_node.name])
for oid in ACTORS:
 for ob in [O[oid],*O[oid].children_recursive]:
  assert all(not x.material.get('EP04_R28_camera_color') for x in ob.material_slots if x.material)
assert len(crows)==47 and len(drows)==34
result={'schema':1,'purpose':'fresh reopened scoped R28 loaded current graph; non-pixel evidence only','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
        'pledge':crows,'intercept':drows,'scoped_actual_camera_ray_style':sorted(style),'hard_failures':[]}
(job/'recovery-reopened-current-native.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
print('Reopened scoped current 47 pledge +34 actual grounded intercept/eyes and camera-only material gate. No render.')
