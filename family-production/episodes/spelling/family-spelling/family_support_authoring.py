"""JAX Family A3 / A1 shared private native supporting actor construction. DATA-ONLY scene. Never call render."""
import bpy as b, sys, math, json, hashlib, os
from mathutils import Vector
from pathlib import Path
P=Path(os.environ['FAMILY_BUILD_DIR']).resolve(); T=P/'family-support'; J=Path(os.environ['FAMILY_PINNED_REPO']).resolve(); OUT=T/'Family-Spelling-Support.blend'; FIX=P/'support-reopen.json'
base=J/'assets/cast/jax/avatar.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base)=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf'
D=json.loads(base.read_text()); roles={'sister':('BabySister',.424,'f3ece5',47,[47,115,48,59]),'grandpa':('Grandpa',.94,'eec798',47,[47,96,102,59]),'grandma':('Grandma',.86,'e0deda',59,[59,47])}
def xyz(q):return Vector((q[0],q[2],q[1]))
def audit():
 checks={}
 for key,(name,scale,skin,first,faces) in roles.items():
  R=b.data.objects[name]; assert all(abs(n-scale)<1e-5 for n in R.scale);parts={}
  for n,g in D['parts'].items():
   j=b.data.objects[f'{name} {n}'];o=b.data.objects[f'{name} | {n}']; assert j.parent==R and o.parent==j and (j.location-xyz(g['pivot'])).length<2e-6 and (o.location-xyz(g['center'])+xyz(g['pivot'])).length<2e-6
   assert [list(f.vertices) for f in o.data.polygons]==[arr[::-1] for arr in g['faces']];mx=max((p.co-xyz(v)).length for p,v in zip(o.data.vertices,g['verts'])); assert mx<2e-6
   assert o.data.uv_layers.active and o.active_material
   for tex in [q.image for q in o.active_material.node_tree.nodes if q.type=='TEX_IMAGE']:
    assert tex.packed_file is not None and min(tex.size)>0
   parts[n]=[len(o.data.vertices),len(o.data.polygons),mx]
  h=b.data.objects[name+' | Head']; node=h.active_material.node_tree.nodes.get('Genuine Misc on skin'); orig=node.image.name; bindings={}
  for i in faces:
   img=b.data.images['Family Misc '+str(i)];assert img.packed_file and img['canonical_sha256']==sha(T/'misc'/f'{i:04d}.png'); node.image=img;bindings[i]=img['canonical_sha256']
  node.image=b.data.images[orig]; assert orig=='Family Misc '+str(first)
  checks[name]={'rest_and_pivots':parts,'states_source_sha256':bindings,'wardrobe':[sha(P/'clothes'/f'{key}-{k}.png') for k in ['torso','arm','leg']],'skin':skin,'role_scale':scale,'active_face':orig}
 return checks
if '--verify' in sys.argv:
 assert not any(o.type in ['CAMERA','LIGHT','SPEAKER'] for o in b.context.scene.objects)
 checks=audit();FIX.write_text(json.dumps(dict(stage='private support cast prepared/reopened; NOT a V1.1 visual gate',native_sha256=sha(OUT),donor=sha(base),objects=len(b.context.scene.objects),checks=checks),indent=2));print('A3_FAMILY_SUPPORT_REOPEN',sha(OUT));raise SystemExit
sys.path.insert(0,str(J/'scripts'));import stage as st
# Use only canonical garment UV routine, not historic environment, motion or facial substitutes.
import ast
p=J/'production-assets/source/teacher/replay/teacher/frozen_shared/shared_cast.py';ns={};t=ast.parse(p.read_text());exec(compile(ast.Module([n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='clothing_uv'],[]),'approved-wardrobe-uv','exec'),ns);wardrobe_uv=ns['clothing_uv']
# Genuine face layout from R6 donor, with matching vertex/face sequence. No Redhead actor/wardrobe is copied.
donor=Path(os.environ['FAMILY_C6_EDITABLE']).resolve()
assert sha(donor)=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d' # unchanged native Teacher C6 original transport, used only for matching face UV
b.ops.wm.read_factory_settings(use_empty=True)
with b.data.libraries.load(str(donor),link=False) as (src,dst):dst.objects=['Redhead | Head']
head=dst.objects[0];face_uv=[tuple(x.uv) for x in head.data.uv_layers.active.data];polys=[list(poly.vertices) for poly in head.data.polygons];assert polys==[x[::-1] for x in D['parts']['Head']['faces']]
b.data.objects.remove(head,do_unlink=True);b.data.orphans_purge(do_recursive=True)
S=b.context.scene;S.name='A3 shared family support / actor only';st.S=S;st.C=S.collection;st.mc={};st.cache={};B=math.pi
def col(hex):
 return tuple((int(hex[q:q+2],16)/255.)**2.2 for q in (0,2,4))
def mat(n,k):return b.data.materials.get(n) or st.mat(n,col(k))
def patch(role,tag):
 n=f'{role} original {tag}';m=mat(n,'888888')
 if not m.node_tree.nodes.get('Asset'):
  tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.name='Asset';p=P/'clothes'/f'{role}-{tag}.png'; im=b.data.images.load(str(p));im.pack();im.filepath='//private/'+p.name;tex.image=im;m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);m.node_tree.nodes.active=tex
 return m
def misc(i):
 n='Family Misc '+str(i); im=b.data.images.get(n)
 if not im:
  p=T/'misc'/f'{i:04d}.png';im=b.data.images.load(str(p));im.name=n;im.pack();im.filepath='//private/canonical-face/'+p.name;im.use_fake_user=True;im['canonical_sha256']=sha(p);im['authorized_misc_id']=i
 return im
def face(n,k,i,fs):
 [misc(z) for z in fs];m=mat('Canonical expression / '+n,k);nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.name='Genuine Misc on skin';t.image=misc(i);t.extension='EXTEND';mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(*col(k),1);nt.links.new(t.outputs['Alpha'],mix.inputs[0]);nt.links.new(t.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs[0]);nt.nodes.active=t;return m
def surface(n,parent,verts,faces,c):
 o=st.mesh(n,verts,faces);o.parent=parent;o.data.materials.append(mat('Pigment '+c,c))
 for f in o.data.polygons:f.use_smooth=True
 return o
def glob(n,pa,center,r,c):
 seg=24;rings=14
 v=[(r[0]*math.sin(i*B/rings)*math.cos(j*2*B/seg),r[1]*math.sin(i*B/rings)*math.sin(j*2*B/seg),r[2]*math.cos(i*B/rings)) for i in range(rings+1) for j in range(seg)]
 f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(rings) for j in range(seg)]
 o=surface(n,pa,v,f,c);o.location=center;return o
def tube(n,pa,pts,radii,c):
 v=[];f=[];sz=9
 for j,pos in enumerate(pts):
  c0=Vector(pos);t=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(j-1,0)])).normalized();v1=t.cross(Vector((0,0,1)))
  if v1.length<.01:v1=t.cross(Vector((1,0,0)))
  v1.normalize();v2=t.cross(v1).normalized()
  for k in range(sz):v.append(c0+radii[j]*(math.cos(2*B*k/sz)*v1+math.sin(2*B*k/sz)*v2))
 for j in range(len(pts)-1):
  for k in range(sz):f.append((j*sz+k,j*sz+(k+1)%sz,(j+1)*sz+(k+1)%sz,(j+1)*sz+k))
 f.extend([tuple(reversed(range(sz))),tuple(range(len(v)-sz,len(v)))]);return surface(n,pa,v,f,c)
def flatdisk(n,pa,z,r,h,c):
 v=[(r*math.cos(a*2*B/48),r*math.sin(a*2*B/48),z+dz) for dz in [-h/2,h/2] for a in range(48)];f=[tuple(reversed(range(48))),tuple(range(48,96))]+[(i,(i+1)%48,(i+1)%48+48,i+48) for i in range(48)];return surface(n,pa,v,f,c)
def addrole(k,name,sz,skin,idx,ids):
 coll=b.data.collections.new(name);S.collection.children.link(coll);st.C=coll
 root=st.empty(name,(0,0,3*sz));root.scale=(sz,)*3;root['actor_id']=name;root['source_rig_sha']=sha(base);root['native_actor_source']='original branch R6 / rigid pivot model';root['read_stage']='support actor candidate, not visually approved'
 for n,g in D['parts'].items():
  joint=st.empty(name+' '+n,xyz(g['pivot']),root);mt=face(name,skin,idx,ids) if n=='Head' else patch(k,'arm' if 'Arm' in n else 'leg' if 'Leg' in n else 'torso');ob=st.geo(name+' | '+n,g,mt,xyz(g['center'])-xyz(g['pivot']));ob.parent=joint
  if n=='Head':
   faceJ=joint;ob.data.uv_layers.active.name='Original project face layout'
   for d,q in zip(ob.data.uv_layers.active.data,face_uv):d.uv=q
  else:wardrobe_uv(ob)
 # Head pivot is z=1, head center at .5 local. Independent hair and wearable attachments only.
 if k=='sister':
  glob('Sister / pearl crown',faceJ,(0,.09,.81),(.615,.57,.37),'f3efe8');glob('Sister / looped top knot',faceJ,(-.15,.035,1.11),(.22,.20,.17),'f4f1eb')
  for j in range(25):
   t=2*B*j/25;v=abs(math.sin(t));front=max(math.cos(t),0)
   end=.09+.26*front-(.15 if j%5==1 else 0)+.2*(math.cos(t)**6)
   pts=[];rs=[]
   for h in range(8):
    u=h/7;a=t+.56*(1-u)+.09*math.sin(B*u+j*.27);e=.25+(1.41+.42*(1-front))*u
    pts.append(((.605+.06*math.sin(B*u))*math.sin(e)*math.sin(a),.025-(.61+.05*math.sin(B*u))*math.sin(e)*math.cos(a),(1.11*(1-u)+end*u+.17*math.sin(B*u))))
    rs.append([.07,.12,.13,.125,.102,.068,.035,.006][h])
   tube('Sister / swept wisp %02d'%j,faceJ,pts,rs,['f8f5ed','e9e2dc','f3ece7','eee9e1'][j%4])
 elif k=='grandpa':
  flatdisk('Grandpa / tall ochre hat brim',faceJ,1.05,.97,.105,'efbb36');flatdisk('Grandpa / silk topper',faceJ,1.53,.68,.91,'f4c337');flatdisk('Grandpa / woven band',faceJ,1.13,.69,.10,'e1aa2e')
  for x in [-1,1]:
   glob('Grandpa / silver moustache '+str(x),faceJ,(x*.148,-.569,.385),(.174,.042,.055),'d4d0c6')
   for j in range(6):
    h=j/5;tube('Grandpa / whisker '+str(x)+':'+str(j),faceJ,[(x*(.044+h*.18),-.587,.416),(x*(.080+h*.18),-.61+.017*h,.39),(x*(.108+h*.19),-.598+.017*h,.369)], [.012,.012,.004],['bdbab5','e6e0d7'][j%2])
 elif k=='grandma':
  glob('Grandma / silver rolled cap',faceJ,(0,.09,.90),(.62,.55,.28),'a9b2b7')
  for j in range(10):
   t=2*B*j/10;glob('Grandma / pale set curl '+str(j),faceJ,(.53*math.sin(t),-.49*math.cos(t),.86+.105*math.sin(2*t)),(.178,.17,.14),['ccd1d2','b7c0c5','d9d9da'][j%3])
  for s in [-1,1]:
   pts=[(s*.234+.214*math.cos(i*2*B/24),-.61+.09*abs(s*.234+.214*math.cos(i*2*B/24)),.55+.113*math.sin(i*2*B/24)) for i in range(25)]
   tube('Grandma / fine eyeglass rim '+str(s),faceJ,pts,[.012]*25,'303038')
  tube('Grandma / lens bridge',faceJ,[(-.041,-.611,.553),(0,-.624,.575),(.041,-.611,.553)],[.014]*3,'303038')
 return root
for k,(name,sz,skin,idx,ids) in roles.items(): addrole(k,name,sz,skin,idx,ids)
b.context.preferences.filepaths.save_version=0
pre=audit();b.data.orphans_purge(do_recursive=True);b.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
print('A3_SUPPORT_WRITTEN',OUT.stat().st_size,sha(OUT))
