"""Precise original shot k1147–1200: Jax's inward hand props his chin, then raises near his worried mouth at F2346. Rigid owner-native shoulder only, unchanged original forearm/hand mesh and actor scale. No trial or rendering."""
import bpy as b,bmesh,sys,json,math,itertools
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as pc
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();vl=b.context.view_layer;j=o['Redhead Right Arm'];a=o['Redhead | Right Arm'];h=o['Redhead | Head'];dest=Path(sys.argv[-1]);dest.mkdir(exist_ok=True,parents=True);cam=s.camera;rr=[]
def mesh(ob):
 e=ob.evaluated_get(d);m=e.to_mesh();vs=[(p.co.copy(),e.matrix_world@p.co)for p in m.vertices];fs=[tuple(q.vertices)for q in m.polygons];e.to_mesh_clear();return vs,fs
def true_distal_mesh(ob,limit):
 ev=ob.evaluated_get(d);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);ev.to_mesh_clear();cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=Vector((0,0,limit)),plane_no=Vector((0,0,1)),clear_outer=True)
 edges=[ed for ed in bm.edges if ed.is_boundary];bmesh.ops.holes_fill(bm,edges=edges,sides=0);bm.verts.index_update();vs=[ev.matrix_world@v.co for v in bm.verts];ff=[tuple(v.index for v in fa.verts)for fa in bm.faces];bm.free();return vs,ff
def trace(uv):
 box=cam.data.view_frame(scene=s);mn=[min(x[i]for x in box)for i in (0,1)];mx=[max(x[i]for x in box)for i in (0,1)];return(cam.matrix_world.to_quaternion()@Vector((mn[0]+uv[0]*(mx[0]-mn[0]),mn[1]+(1-uv[1])*(mx[1]-mn[1]),box[0].z))).normalized()
def proj(z):
 p=pc(s,cam,z);return Vector((p.x,1-p.y))
def bounds(v):return [min(p.x for p in v),min(p.y for p in v),max(p.x for p in v),max(p.y for p in v)]
def sphere(eye,line,p,L):
 tc=(p-eye).dot(line);off=(eye+line*tc-p).length
 if off>L:return []
 dd=math.sqrt(max(0,L*L-off*off));return [eye+line*(tc-dd),eye+line*(tc+dd)]
for k in range(1147,1201):
 f=k-1040;s.frame_set(f);old=j.matrix_world.copy();sh=old.translation;par=j.parent.matrix_world;loc=j.location.copy();scale=j.scale.copy();vw,fs=mesh(a);lmin=min(x.z for x,z in vw);lmax=max(x.z for x,z in vw);tix=[ii for ii,(x,z)in enumerate(vw)if x.z<=lmin+.18*(lmax-lmin)];dvp,dfa=true_distal_mesh(a,lmin+.29*(lmax-lmin));tv=[vw[i][1]for i in tix];tip=sum(tv,Vector())/len(tv);L=(tip-sh).length;vhead,hf=mesh(h);wh=[z for _,z in vhead];hb=bounds([proj(v)for v in wh]);hh,hw=hb[3]-hb[1],hb[2]-hb[0];cx=(hb[0]+hb[2])*.5
 # Source pre/reaction uses same side. Mouth level on worried segment higher than earlier smiling forearm at neck. Keep eyes uncovered.
 u=min(1,max(0,(k-1171)/3));want=Vector((cx+hw*(.10-.055*u),hb[3]+hh*(.30-.18*u)));eye=cam.matrix_world.translation;obstacles=[]
 for ob in [h,o['Redhead | Torso'],o['cream felt sole'],o['pink felt upper']]+[z for z in b.data.collections['S06 native Mom'].objects if z.type=='MESH'and not z.hide_render]:
  vx,ff=mesh(ob);obstacles.append((ob.name,BVHTree.FromPolygons([z for _,z in vx],ff)))
 dispo={};best=None;oldrot=j.rotation_euler.copy();candidates=[]
 for dx,dy in itertools.product([0,-.07,.07,-.17,.17,-.27,.27],[0,.08,-.08,.17,.28]):
  target=want+Vector((dx*hw,dy*hh));line=trace(target)
  for goal in sphere(eye,line,sh,L):
   q=(tip-sh).rotation_difference(goal-sh);aM=Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh);v=[aM@z for _,z in vw];tt=[v[i]for i in tix];bb=bounds([proj(z)for z in tt]);tree=BVHTree.FromPolygons(v,fs);bad=[];skin=0
   for nm,bt in obstacles:
    hits=tree.overlap(bt)
    if nm=='Redhead | Torso':
     # Native shoulder edge may meet adjacent torso; prevent distal region touching torso.
     skin=bool(hits) and bool(BVHTree.FromPolygons([aM@v for v in dvp],dfa).overlap(bt))
     if skin:bad.append(nm)
    elif hits:bad.append(nm)
   dispo[tuple(sorted(bad))]=dispo.get(tuple(sorted(bad)),0)+1
   if bad:continue
   angle=q.angle;err=(target-want).length;cost=err*100+angle*.19+max(0,bb[1]-hb[3])*.9
   candidates.append((cost,q,bb,target))
 if not candidates:raise RuntimeError(('no source-reaction palm pose',k,dispo, list(sh),list(tip),list(proj(sh)),list(want),L))
 _,q,box,tgt=min(candidates,key=lambda v:v[0]);rmat=par.to_quaternion().inverted()@q@par.to_quaternion()@oldrot.to_quaternion();j.rotation_euler=rmat.to_euler('XYZ',oldrot);j.keyframe_insert('rotation_euler',frame=f);vl.update();assert (j.location-loc).length<1e-6 and (j.scale-scale).length<1e-6
 act,ff=mesh(a);bb=bounds([proj(act[i][1])for i in tix]);assert max(abs(x-y)for x,y in zip(box,bb))<.001,(k,box,bb)
 rr.append({'k':k,'head_xyxy':hb,'palm_xyxy':bb,'torso_distal_crossings':0,'visible_head_or_mom_crossings':0,'rotation_delta_rad':q.angle})
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str((dest/'native.blend').resolve()),compress=True);(dest/'actual-54-chin-poses.json').write_text(json.dumps(rr,separators=(',',':')))
