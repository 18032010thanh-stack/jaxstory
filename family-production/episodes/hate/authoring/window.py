"""Cut a genuine window through the native room wall and add source-motivated curtain, casement and exterior greenery using untextured original geometry."""
from pathlib import Path
import bpy as b,numpy as np,json,math,os,hashlib
from mathutils import Vector as V, Matrix as M
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();ds=p/'S01';s=b.context.scene;g=b.context.evaluated_depsgraph_get();s.frame_set(101);cam=s.camera;auth=json.loads((ds/'inventory.json').read_bytes());eye=cam.matrix_world.translation;rot=cam.matrix_world.to_quaternion();focal=cam.data.lens;pr=rot@V(((.62-.5)*18/focal,(.5-.36)*32/focal,-1));pr.normalize();cand=[]
for n in ['Mint rear load-bearing wall','Door side return','Left wall with framed art','Additional western wall','Additional eastern wall','Distant northern close wall','South reverse wall']:
 ob=s.objects[n];ev=ob.evaluated_get(g);mi=ev.matrix_world.inverted();yes,w,nrm,inx=ev.ray_cast(mi@eye,mi.to_3x3()@pr)
 if yes:
  w=ev.matrix_world@w;cand.append(((eye-w).length,n,w,(ev.matrix_world.to_3x3().inverted().transposed()@nrm).normalized()))
assert cand;dist,wall,W,norm=min(cand,key=lambda v:v[0]);ob=s.objects[wall];ev=ob.evaluated_get(g);bb=np.array([list(ev.matrix_world@V(q))for q in ev.bound_box]);lo=bb.min(0);hi=bb.max(0);ax=int(np.argmax(np.abs(np.array(norm)[:2])));hor=1-ax;normal=V((0,0,0));normal[ax]=1 if norm[ax]>0 else-1;right=V((0,0,0));right[hor]=1 if (rot@V((1,0,0)))[hor]>0 else-1;up=V((0,0,1));ww=min(8.1,(hi[hor]-lo[hor])*.66);hh=min(5.25,(hi[2]-lo[2])*.53);W[hor]=np.clip(W[hor],lo[hor]+.6+ww/2,hi[hor]-.6-ww/2);W.z=np.clip(W.z,lo[2]+.36+hh/2,hi[2]-.56-hh/2)
def col(n,c):
 a=b.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True;a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);return a
cream=col('Source warm painted sash',(.90,.77,.57));red=col('Source drapery persimmon',(.77,.085,.028));rod=col('Curtain rail brass',(.67,.37,.07));sky=col('Outside day haze',(.55,.76,.90));green=col('Garden foliage',(.13,.34,.115));pine=col('Garden bright leaf',(.24,.48,.14));wood=col('Garden structural bough',(.20,.109,.04))
def loc(x,z,depth):return W+right*x+up*z+normal*depth
def reg(o,asset='home-shell',category='set',collide=False):
 auth['art'][o.name]={'asset_id':asset,'category':category,'collision_check':collide}; 
 if not collide:auth['art'][o.name]['noncontact_reason']='Fixed architectural window detail or exterior garden, behind original wall opening, beyond the two performers; no narrative prop contact.'
 return o
def cube(n,position,sz,mt,ad=True):
 b.ops.mesh.primitive_cube_add(size=1,location=position);o=b.context.object;o.name=n;o.dimensions=sz;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if mt:o.data.materials.append(mt)
 if ad:reg(o)
 return o
def wbox(n,x,z,dep,w,h,t,mt,ad=True):
 size=[0,0,h];size[hor]=w;size[ax]=t;return cube(n,loc(x,z,dep),size,mt,ad)
cut=wbox('temporary negative opening',0,0,-(hi[ax]-lo[ax])*.5,ww,hh,hi[ax]-lo[ax]+1.25,None,False);mod=ob.modifiers.new('Actual open casement aperture','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;b.context.view_layer.objects.active=ob;ob.select_set(True);b.ops.object.modifier_apply(modifier=mod.name);b.data.objects.remove(cut,do_unlink=True)
# One native frame object (the visible trim and sash members are joined, no internal-overlap noise).
parts=[]
for a in [-1,1]:
 parts += [wbox('Casement vertical',a*(ww+.12)/2,0,.09,.17,hh+.35,.14,cream),wbox('Casement crossbar',0,a*(hh+.11)/2,.105,ww+.32,.15,.17,cream)]
parts += [wbox('Casement middle mullion',.07*ww,0,-.10,.13,hh,.097,cream),wbox('Deep window sill',0,-hh*.5,.17,ww+.58,.16,.51,cream)]
def join(lst,new):
 b.ops.object.select_all(action='DESELECT')
 for u in lst:u.select_set(True);auth['art'].pop(u.name,None)
 b.context.view_layer.objects.active=lst[0];b.ops.object.join();o=b.context.object;o.name=new;reg(o);return o
join(parts,'Genuine warm window casement');wbox('Curtain support brass',0,hh*.5+.12,.29,ww+.93,.085,.12,rod)
for side in [-1,1]:
 verts=[];faces=[];N=32;size=ww*(.17 if side==-1 else .10)
 for z in [-hh*.5-.04,0,hh*.5+.08]:
  for i in range(N+1):
   t=i/N;x=side*(ww/2+.14-size*t)+.07*math.sin(z+.3)*math.sin(t*math.pi);depth=.25+.115*(.48+.52*math.cos(t*9*math.pi));verts.append(tuple(loc(x,z,depth)))
 for j in range(2):
  for i in range(N):a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
 me=b.data.meshes.new('True pleats');me.from_pydata(verts,[],faces);me.materials.append(red);o=b.data.objects.new('Hanging rust drape '+str(side),me);s.collection.objects.link(o);reg(o,'family-furniture','prop',False)
# Real exterior garden at 3 depths is view-dependent, not a screenshot texture on the window.
wbox('Garden pale daytime horizon',0,0,-9.4,ww*3.4,hh*2.9,.135,sky)
for j,(x,z,D,rr)in enumerate([(-2.45,-.84,-4.55,1.8),(1.80,-.82,-3.8,1.33),(.28,-1.62,-5.2,1.02)]):
 wbox('Garden tree stem '+str(j),x,z-.86,D,.20,2.6,.22,wood)
 for i,(dx,dz)in enumerate([(-.65,0),(.3,.55),(.83,-.36)]):
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rr,location=loc(x+dx,z+dz,D+.18*i));o=b.context.object;o.name=f'Garden canopy {j}.{i}';o.scale=(.9,.78,.94);o.data.materials.append(green if (i+j)%2 else pine);reg(o)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;(ds/'inventory.json').write_text(json.dumps(auth,indent=1,ensure_ascii=False));b.ops.wm.save_as_mainfile(filepath=str(ds/'native.blend'),compress=True,relative_remap=False);(p/'window-source-note.json').write_text(json.dumps({'wall':wall,'hit_distance':dist,'actual_cut_center':list(W),'section_meters_in_jax_units':[ww,hh],'scene_coverage':'native exterior courtyard plus true non-baked drapes/casement, check five shots + source before acceptance'},indent=1))
