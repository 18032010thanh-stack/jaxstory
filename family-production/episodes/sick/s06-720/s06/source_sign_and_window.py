"""Actual S06 two-hand custody: right hand retains authentic original ringing. Left real hand reaches for the wood sign in source k1117–1200. Do not use upper-arm mesh as a substitute for palm."""
import bpy as b,sys,json,math,hashlib,itertools
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as proj
from pathlib import Path
J=Path(sys.argv[-1]);J.mkdir(exist_ok=True,parents=True);s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();vl=b.context.view_layer;c=s.camera
def key(ob,k,f,v):setattr(ob,k,v);ob.keyframe_insert(k,frame=f)
def verts(ob):
 ev=ob.evaluated_get(dg);m=ev.to_mesh();x=[ev.matrix_world@v.co for v in m.vertices];ff=[tuple(p.vertices)for p in m.polygons];ev.to_mesh_clear();return x,ff
def tree(ob):
 v,f=verts(ob);return BVHTree.FromPolygons(v,f)
def span(v):return [[min(a[i]for a in v),max(a[i]for a in v)]for i in range(3)]
def ray(x,y):
 z=c.data.view_frame(scene=s);mn=[min(q[i]for q in z)for i in (0,1)];mx=[max(q[i]for q in z)for i in (0,1)];return(c.matrix_world.to_quaternion()@Vector((mn[0]+x*(mx[0]-mn[0]),mn[1]+(1-y)*(mx[1]-mn[1]),z[0].z))).normalized()
arm=o['DAD | R6'];bone=arm.pose.bones['Left Arm'];H=o['Left Hand | sculpt'];sign=o['Dad sign hand anchor'];W=o['cough sign wood stick'];F=o['sign oak frame'];B=o['sign ivory board'];N=o['NightStripeFather'];porch=o['window porch level for NightStripeFather'];kk=list(range(1041,1207));Npos={};rest={};recs=[]
for k in kk:
 f=k-1040;s.frame_set(f);Npos[k]=N.location.copy();rest[k]=bone.matrix_basis.copy()
# Father belongs OUTSIDE this wall/left sash. Preserve caption point and source placement at left of group; translate him and his own real porch seat in depth together.
porch.location.y+=1.00
for k in kk:
 f=k-1040;s.frame_set(f)
 if 1079<=k<=1200:key(N,'location',f,Npos[k]+Vector((0,1.00,0)))
 if k<1117 or k>1200:continue
 bone.matrix_basis=rest[k];vl.update();rw=arm.matrix_world.copy();old=rw@bone.matrix;sh=old.translation;vs,_=verts(H);hc=sum(vs,Vector())/len(vs);L=(hc-sh).length;eye=c.matrix_world.translation;u,v=(.417,.592)if k<1147 else(.319,.473);line=ray(u,v);along=(sh-eye).dot(line);off=(eye+line*along-sh).length;tt=along-math.sqrt(max(0,L*L-off*off));goal=eye+line*tt;qu=(hc-sh).rotation_difference(goal-sh);bone.matrix=rw.inverted()@Matrix.Translation(sh)@qu.to_matrix().to_4x4()@Matrix.Translation(-sh)@old;bone.keyframe_insert('rotation_quaternion',frame=f);vl.update()
 hand,ff=verts(H);ht=BVHTree.FromPolygons(hand,ff);bb=span(hand);cx,cy,cz=[(lo+hi)/2 for lo,hi in bb];armtree=tree(o['Left Arm | sculpt']);rigid=[tree(o[n]) for n in ['R6 | Head','Torso | sculpt','Pal Hair | 63690008','Right Arm | sculpt','Right Hand | sculpt','ice bottle cork','soft ice bottle on Dad','bell flared brass','handbell wood handle']];blank=[tree(ob)for ob in o if ob.name.startswith('Dad couch stack') and ob.type=='MESH'];best=None
 # Keep contact on the palmar camera-facing side, not the bone center. Place the round rigid stem on meat of hand; choose a smooth closest candidate near same socket each pose.
 for yfrac,xf,zf in itertools.product([.25,.18,.32,.12,.36,.46,.53],[0,-.12,.12,-.22,.22],[.72,.51,.37]):
  goal=Vector((cx+xf*(bb[0][1]-bb[0][0]),bb[1][0]+yfrac*(bb[1][1]-bb[1][0]),cz));a=goal-sign.rotation_euler.to_matrix()@Vector((0,0,zf));sign.location=a;vl.update()
  wh=tree(W);grip=len(wh.overlap(ht))
  if not grip:continue
  if wh.overlap(armtree) or any(wh.overlap(t)for t in rigid+blank):continue
  sides=tree(F),tree(B)
  if any(tp.overlap(t) for tp in sides for t in rigid+[ht,armtree]+blank):continue
  best=(grip,[round(p,5)for p in a],yfrac,xf,zf);break
 if best is None:raise ValueError(('Source real sign grip cannot be cleanly built',k))
 key(sign,'location',f,Vector(best[1]));recs.append({'k':k,'actual_left_hand_on_wood':best[0],'wood_or_board_intrudes_hair_arms_torso_bell_stack':False,'candidate_socket':best[2:],'wrist_ellipse':[round(float(a),5)for a in [cx,cy,cz]]})
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((J/'native.blend').resolve()),compress=True);(J/'active-sign-custody.json').write_text(json.dumps(recs))
