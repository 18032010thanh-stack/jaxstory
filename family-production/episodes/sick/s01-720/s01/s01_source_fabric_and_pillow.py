"""Use the specific folded linen at the wide sickbed, then a separate adapted cotton pillow held high at the corners.
No render, source image/voice dependency, donor rescale or unlicensed geometry."""
import bpy as b,sys,math,json,itertools
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as pr
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();t=b.context.view_layer;J=Path(sys.argv[sys.argv.index('--')+1]).resolve();J.mkdir(exist_ok=True,parents=True)
def key(o,n,f,v):setattr(o,n,v);o.keyframe_insert(n,frame=f)
def mat(n,hs):
 col=[int(hs[i:i+2],16)/255 for i in [0,2,4]];m=b.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];v=tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in col)+(1,);m.diffuse_color=v;bs.inputs['Base Color'].default_value=v;bs.inputs['Roughness'].default_value=.88;return m
def grip(n):
 z=o[n].evaluated_get(d);me=z.to_mesh();vs=[z.matrix_world@p.co for p in me.vertices];z.to_mesh_clear();lo=min(v.z for v in vs);hi=max(v.z for v in vs);sel=[v for v in vs if v.z<lo+.39*(hi-lo)];y=min(v.y for v in sel);zc=lo+.18*(hi-lo);return min(sel,key=lambda p:abs(p.z-zc)*1.1+abs(p.y-y)*.96)
def tree(obj):
 z=obj.evaluated_get(d);m=z.to_mesh();v=[z.matrix_world@p.co for p in m.vertices];fs=[tuple(p.vertices)for p in m.polygons];z.to_mesh_clear();return BVHTree.FromPolygons(v,fs),v
def ray(cam,x,y):
 bb=cam.data.view_frame(scene=s);mn=[min(v[i]for v in bb)for i in(0,1)];mx=[max(v[i]for v in bb)for i in(0,1)];return (cam.matrix_world.to_quaternion()@Vector((mn[0]+(mx[0]-mn[0])*x,mx[1]-(mx[1]-mn[1])*y,bb[0].z))).normalized()
def stackpiece(n,w,depth,h,offset,mm,anchor):
 z=Vector(offset);v=[(x*w*.5,y*depth*.5,q*h*.5)for x in [-1,1]for y in[-1,1]for q in[-1,1]];me=b.data.meshes.new(n+' native fold');me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();ob=b.data.objects.new(n,me);s.collection.objects.link(ob);ob.parent=anchor;ob.location=z;me.materials.append(mm);mod=ob.modifiers.new('soft hems','BEVEL');mod.width=h*.45;mod.segments=4
 return ob
g=b.data.objects.new('folded sickbed linen custody',None);s.collection.objects.link(g);palette=[mat('sickbed periwinkle felt','81b6d7'),mat('sickbed violet cotton','9a7ea8'),mat('sickbed pink towel','e7a7c4')];pieces=[stackpiece('folded sickbed linen '+str(i),1.75-.10*i,.85-.055*i,.118,(.035*i,.032*i,.059+.112*i),m,g)for i,m in enumerate(palette)]
for piece in pieces:
 for f,v in [(1,True),(61,True),(62,False),(103,False),(104,True),(184,True)]:key(piece,'hide_render',f,v)
dad=o['DAD | R6'];pb=dad.pose.bones['Left Arm'];arm=o['Left Arm | sculpt'];pillow=o['Dad cotton pillow grip'];main=o['Dad ivory duvet pillow'];report=[];hold=[];newburst=None
for n in range(61,103):
 f=n+1;s.frame_set(f);C=s.camera;orig=C.matrix_world.translation;mw=dad.matrix_world;mp=mw@pb.matrix;sh=mp.translation;tip=grip(arm.name);length=(tip-sh).length;line=ray(C,.875,.523);cen=orig+line*(sh-orig).dot(line);err=(cen-sh).length
 dest=cen-line*math.sqrt(max(0,length*length-err*err)) if err<=length else sh+(cen-sh).normalized()*length
 q=(tip-sh).rotation_difference(dest-sh);pb.matrix=mw.inverted()@Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh)@mp;t.update();pb.keyframe_insert('rotation_quaternion',frame=f);tip=grip(arm.name)
 horizontal=C.matrix_world.to_quaternion()@Vector((1,0,0));horizontal.z=0;horizontal.normalize();front=C.matrix_world.to_quaternion()@Vector((0,0,1));front.z=0;front.normalize();g.rotation_euler.z=math.atan2(horizontal.y,horizontal.x)-.12;g.keyframe_insert('rotation_euler',frame=f);H=g.rotation_euler.to_matrix()@Vector((1,0,0));trs=tree(arm)[0];best=None
 for dx in [-.55,-.40,-.70,-.25]:
  for dy in [.13,-.02,.26]:
   for dz in [-.02,-.09,.055,.115]:
    pp=tip+H*dx+front*dy+Vector((0,0,dz));g.location=pp;t.update();ut=tree(pieces[0])[0];hit=len(ut.overlap(trs))
    if not (2<=hit<=150):continue
    h=pr(s,C,pp);cost=(h.x-.808)**2+(1-h.y-.519)**2+.000003*abs(hit-18)
    if best is None or cost<best[0]:best=cost,pp.copy(),hit
 if best is None:raise ValueError(('no physical linen supported',n))
 key(g,'location',f,best[1]);t.update();h=pr(s,C,best[1]);report.append([n,best[2],round(h.x,4),round(1-h.y,4)])
for n in range(103,141):
 f=n+1;s.frame_set(f);zz=pillow.rotation_quaternion@Vector((0,0,1));a0=pillow.location.copy();sc=pillow.scale.copy();tip=[tree(o[a+' Arm | sculpt'])[0]for a in ['Left','Right']];best=None
 for fall,exp in itertools.product([1.50,1.62,1.35,1.75,1.18],[1.50,1.67,1.82,1.36]):
  q=a0-fall*zz;pillow.location=q;pillow.scale=(sc.x,sc.y,sc.z*exp);t.update();tr,vs=tree(main);hit=[len(tr.overlap(a))for a in tip];pz=[pr(s,s.camera,v)for v in vs];bb=[min(v.x for v in pz),1-max(v.y for v in pz),max(v.x for v in pz),1-min(v.y for v in pz)];low=min(v.z for v in vs)
  if min(hit)==0 or low<.035:continue
  cost=abs((bb[1]+bb[3])*.5-.577)+abs((bb[3]-bb[1])-.20)*.8+.04*abs((bb[2]+bb[0])*.5-.765)
  if best is None or cost<best[0]:best=(cost,q.copy(),(sc.x,sc.y,sc.z*exp),bb,hit,low)
 if best is None:raise ValueError(('pillow has no legitimate physical two-hand grip',n))
 _,q,sc,bb,hit,low=best;key(pillow,'location',f,q);key(pillow,'scale',f,sc);hold.append([n,bb,hit,low]);newburst=q.copy()
for n in range(141,184):s.frame_set(n+1);key(o['Pillow released down'],'location',n+1,newburst)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'new-linen-custody.json').write_text(json.dumps(report));(J/'suspended-pillow-contact.json').write_text(json.dumps(hold))
