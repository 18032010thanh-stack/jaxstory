"""Owner cosmetic E refinement, all original cast D six-joint identities and
mesh geometry/UV fixed. Own source-informed hair accessories + authored cloth
and genuine unchanged Misc face expressions. No external asset."""
import bpy as b,math,sys,json,re
from pathlib import Path
from mathutils import Vector as V
import numpy as np
W=Path(__file__).resolve().parent;P=b.data.objects;D=W/'scenes/wardrobe/revision_E4'
sys.path[:0]=[str(W),str(W/'cast_lock'),str(W.parent/'repo/scripts')]
import stage as st
from shot01_pack_support import exact_exr
from guard import mesh_identity
PARTS=['Torso','Left Arm','Right Arm','Left Leg','Right Leg'];NAMES={'Lead':'SON','Mom':'MOM','Applicant 1':'AP01','Applicant 2':'AP02','Applicant 3':'AP03'}
PALETTES={'AP01':['54220e','652b13','733319','562713','79381a','8a4421','4d2110'],'AP02':['f1d163','f8dd78','f8e58d','ffe7a0','ebc44a','f5d870','ffe5a4'],'AP03':['eb8c23','f39a29','f8a535','d97a1b','ee9427','faa837','e68421'],'SON':['09090b','0c0c0e','111114','171719','0c0c0d','171616','0a0a0b'],'MOM':['eee9db','eee8db','f9f5ea','e0dbd1','e9e3d8','f3eee5','e6e2da']}
def mat(k):return st.color(k)
def mesh(name,parent,vs,fs,palette,index=None):
 o=st.mesh(name,vs,fs);o.parent=parent
 for c in palette:o.data.materials.append(mat(c))
 for i,f in enumerate(o.data.polygons):f.use_smooth=True;f.material_index=0 if index is None else index[i%len(index)]%len(palette)
 o['cosmetic_E_only']=True;return o
def strand(n,parent,points,widths,depth,colors):
 # parallel-ish smooth elliptical cross sections perpendicular to actual
 # curved path. Real layered hair volume and taper, not rigid star polygons.
 pts=[V(p) for p in points];vs=[];fs=[];inds=[];seg=10
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  ref=V((0,-1,0));side=t.cross(ref)
  if side.length<.15:side=t.cross(V((0,0,1)))
  side.normalize();normal=side.cross(t).normalized()
  for j in range(seg):
   a=j*2*math.pi/seg;vs.append(tuple(p+side*widths[i]*math.cos(a)+normal*depth[i]*math.sin(a)))
 for i in range(len(pts)-1):
  for j in range(seg):
   k=i*seg+j;l=i*seg+(j+1)%seg;fs.append((k,l,l+seg,k+seg));inds.append((1 if j in (2,3) else 2 if j in (7,8) else 0))
 fs.append(tuple(reversed(range(seg))));inds.append(0);fs.append(tuple(range(len(vs)-seg,len(vs))));inds.append(0)
 return mesh(n,parent,vs,fs,colors,inds)
def cap(role,anchor,key):
 pal=PALETTES[key];ns,nr=72,16;vs=[];fs=[];inds=[]
 for j in range(nr+1):
  t=j/nr
  for k in range(ns):
   a=2*math.pi*k/ns;front=abs(math.atan2(math.sin(a),math.cos(a)))
   cutoff=1.0+1.04*min(1.,(front/.95)**1.55)
   if key=='AP02':cutoff+=.05
   if key=='SON':cutoff=1.03+1.03*min(1.,(front/1.16)**1.55)
   phi=.022+(cutoff-.022)*t;rad=.708 if key!='SON' else .695;sh=1+.018*math.sin(9*a+phi*2)+.022*math.sin(5*a-phi*2)
   top=.18 if key=='SON' else .25
   vs.append((rad*sh*math.sin(phi)*math.sin(a),-rad*sh*math.sin(phi)*math.cos(a)+.015,.075+.75*math.cos(phi)+top*max(0,math.cos(phi))**2.1+.024*math.sin(a*5)*math.sin(phi)))
 for j in range(nr):
  for k in range(ns):
   q=(k+1)%ns;i=j*ns+k;fs.append((i,j*ns+q,(j+1)*ns+q,i+ns));inds.append((k//5+j//6)%len(pal))
 mesh(f'{role} E / rounded layered crown',anchor,vs,fs,pal,inds)
def hair(role,key):
 anchor=P.get(role+' | Hair accessory anchor')
 if anchor is None:return
 pal=PALETTES[key]
 # Keep original approved D donor/crown silhouette; correct accessory colors
 # and softly layered crown ONLY. Never hide headband/eyewear/face geometry.
 old_parts=[]
 for o in list(anchor.children_recursive):
  if o.type!='MESH':continue
  name=o.name.lower()
  if not ('hair /' in name or name==role.lower()+' hair' or 'curved asymmetric black lock' in name or 'hair /' in name):continue
  if 'hairband' in name:continue
  old_parts.append(o)
 old=P.get(role+' hair')
 if old and old.type=='MESH' and old not in old_parts:old_parts.append(old)
 for k,o in enumerate(old_parts):
  o.hide_render=False;o.hide_viewport=False;o.data=o.data.copy()
  # Existing cosmetic lock geometry preserved; material palette now source
  # correct for every blonde/orange side lock. Do not apply fake global hair.
  old_indices=[int(poly.material_index) for poly in o.data.polygons];old_n=len(o.data.materials);o.data.materials.clear()
  for c in pal:o.data.materials.append(mat(c))
  if key in ('AP01','AP02','AP03') and o==old:
   o.scale.z*=1.08 if key!='AP02' else 1.13;o.scale.x*=1.045 if key!='AP02' else 1.07
  for i,poly in enumerate(o.data.polygons):
   poly.use_smooth=True;poly.material_index=(1 if key=='SON' and 'rounded curtains cap' in o.name else ((old_indices[i]+k%3)%len(pal) if old_n>1 else k%len(pal)))
 if key=='MOM':
  # Preserve source full frontal fringe; soften material layers and add one
  # longer asym shoulder lock in front as actual reference F55/93.
  for o in old_parts:
   if 'face lock 1:' in o.name and ':2' in o.name:
    for v in o.data.vertices:
     fac=max(0,min(1,(-v.co.z-.32)/.8));v.co.z-=.22*fac;v.co.y-=.045*fac
  for i in range(4):
   x=.27+.05*i
   pts=[(x*.58,-.24,.77),(x*.89,-.51,.64),(x-.025,-.64,.52),(x+.04,-.63,.38),(x+.08,-.57,.27)]
   strand(f'{role} E2 / fine silver fringe highlight {i}',anchor,pts,[.025,.041,.032,.017,.0016],[.014,.024,.018,.008,.001],[pal[i],pal[2],pal[3]])
  return
 if key=='SON':
  # Original D custom parted crown and distinct left kink are retained;
  # source is broad soft black layers, not extra antenna spikes. Subtle
  # palette corrections on original actual cosmetic meshes are sufficient.
  return
 # D stock hair kept as under-layer; source-specific soft swept crown ridges
 # run across existing wide head, never drop into eyes or white headband.
 sign=-1 if key=='AP03' else 1
 crownheight=.99 if key!='AP02' else 1.065
 for i in range(10):
  t=i/9;endx=sign*(-.74+.84*t);endz=.62+.09*t+.045*math.sin(i*1.4)+(.06 if key in ('AP01','AP03') and abs(endx)<.5 else 0)
  pts=[(sign*(.40-.031*i),-.06+.18*t,crownheight-.05+.035*math.sin(i)),(sign*(.27-.047*i),-.29+.11*t,crownheight+.045*math.sin(i*.71)),(sign*(.02-.055*i),-.51+.12*t,.86+.08*math.sin(i*.55)),(endx*.92,-.60+.10*abs(endx),endz+.095),(endx,-.52+.12*abs(endx),endz)]
  strand(f'{role} E2 / rounded sweep hair layer {i}',anchor,pts,[.05,.078,.073,.035,.0014],[.027,.052,.040,.019,.0012],[pal[i%7],pal[(i+2)%7],pal[0]])
 if key in ('AP01','AP03'):
  band=next((o for o in anchor.children_recursive if o.type=='MESH' and o.name.startswith('Hairband layer')),None)
  if band:
   band.data=band.data.copy()
   for v in band.data.vertices:
    if v.co.y<-.45:
     w=min(1,max(0,(-v.co.y-.45)/.24));v.co.y-=.082*w
   band.data.update()
 for side in [-1,1]:
  for i in range(4):
   t=i/3;xx=side*(.70+.09*t);yy=-.37+.46*t;zz=.45+.06*math.sin(i*2)
   pts=[(side*.35,.08+.14*t,.90),(side*.64,.02+.19*t,.94),(side*.72,yy,.72),(xx,yy,zz+.12),(xx*1.045,yy+.035,zz)]
   strand(f'{role} E2 / soft side curl {side}:{i}',anchor,pts,[.052,.079,.062,.029,.0015],[.025,.038,.032,.015,.0012],[pal[(i+2)%7],pal[2],pal[0]])
def texture_object(o,path):
 m=o.active_material.copy();m.name='Wardrobe E / '+path.stem;o.active_material=m;nt=m.node_tree;tx=nt.nodes.active
 if tx is None or tx.type!='TEX_IMAGE':
  tx=nt.nodes.new('ShaderNodeTexImage');nt.links.new(tx.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);nt.nodes.active=tx
 im=b.data.images.load(str(path),check_existing=True)
 if not im.packed_file:im.pack()
 tx.image=im;tx.interpolation='Linear';nt.nodes.active=tx
def bib(role,i):
 tor=P[role+' Torso'];card=next(o for o in tor.children if o.name.startswith('Source audition card') and o.type=='MESH');edge=next(o for o in tor.children if o.name.startswith('Audition card red edge'));num=next(o for o in tor.children if o.type=='FONT' and o.data.body==str(i))
 card.scale.x*=1.29;card.scale.z*=1.27;edge.scale.x*=1.29;edge.scale.z*=1.12;edge.location.z=card.location.z+(edge.location.z-card.location.z)*1.27;num.data=num.data.copy();num.data.size*=1.20
 # Source red header little white pin mark, gray bottom corner marks actual
 # mesh layers rather than copying source badge image.
 for x in [-.40,.40]:
  st.part(tor,(x,edge.location.y-.014,edge.location.z),(.047,.007,.046),'fffef4',.003,name=f'{role} E / badge white pin')
  st.part(tor,(x,card.location.y-.043,card.location.z-.32),(.047,.009,.040),'bfc0b8',.003,name=f'{role} E / badge bottom registration')
def genuine_skin(role,key):
 if key not in ('AP01','AP03'):return []
 col={'AP01':'edb474','AP03':'f1d29c'}[key];skin=np.array(mat(col).diffuse_color[:3],np.float32);folder=next((W/'miscsrc').glob('**/Misc'));out=D/'faces';out.mkdir(exist_ok=True);rows=[]
 for o in [p for p in P[role].children_recursive if p.type=='MESH' and (' | Head' in p.name or 'Identical approved head /' in p.name)]:
  old=o.active_material;nt=old.node_tree;tx=nt.nodes.active;im=tx.image if tx and tx.type=='TEX_IMAGE' else None
  if not im:continue
  m=re.search(r'(\d+)(?:\.exr)?(?:\.\d{3})?$',Path(im.filepath).name)
  if not m:m=re.search(r'Misc\s*[_-]?(\d+)',im.name+' '+old.name)
  if not m:continue
  code=int(m.group(1));srcfile=folder/f'texture.{code:04d}.png'
  if not srcfile.is_file():continue
  src=b.data.images.load(str(srcfile),check_existing=False);src.scale(384,384);px=np.empty(384*384*4,np.float32);src.pixels.foreach_get(px);px=px.reshape((-1,4));a=px[:,3:4].copy();px[:,:3]=px[:,:3]*a+skin*(1-a);px[:,3]=1;b.data.images.remove(src)
  image=b.data.images.new(f'{role} genuine E Misc{code}',384,384,float_buffer=True);image.pixels.foreach_set(px.ravel());image.update();d=out/f'{key}_Misc_{code:03d}.exr';exact_exr(d,image);new=b.data.images.load(str(d),check_existing=True);new.colorspace_settings.name='Linear Rec.709';new.pack();new.filepath='//'+d.name
  o.active_material=old.copy();m=o.active_material;m.diffuse_color=(*skin,1);m.node_tree.nodes.active.image=new;rows.append({'role':role,'face':code,'source':srcfile.name,'same_expression':True})
 return rows
def apply(roles=None):
 S=b.context.scene;st.S=S;st.C=S.collection;st.cache={};st.mc={};st.cam=S.camera;roles=roles or [r for r in NAMES if r in P]
 reg=json.loads((W/'cast_lock/registry.json').read_text())['identities'];ledger={}
 for role in roles:
  if role not in NAMES or role not in P:continue
  key=NAMES[role];root=P[role];sid=root.get('story_role_id');orig=mesh_identity(root,[(P[role+' '+n],P[role+' | '+n]) for n in ['Head',*PARTS]])
  assert orig==reg[sid]['rig_sha256'],(role,orig,reg[sid]['rig_sha256'])
  for n in PARTS:
   z='torso' if n=='Torso' else 'arm' if 'Arm' in n else 'legs';side=('L' if n.startswith('Left') else 'R') if key in ('AP01','AP02','AP03') and z=='legs' else 'X';texture_object(P[role+' | '+n],D/f'{key}_{z}_{side}.png')
  # Root/head/pivots/mesh unchanged. Re-author only removable hair cosmetics.
  hair(role,key)
  if key.startswith('AP'):bib(role,int(key[-1]))
  if key=='AP02':
   tor=P[role+' Torso']
   for o in tor.children:
    if o.name.startswith('Cool silver belt buckle'):o.scale.x*=1.20;o.scale.z*=1.18
    if o.name.startswith('Buckle opening'):o.scale.x*=1.20;o.scale.z*=1.18
  skin=genuine_skin(role,key)
  now=mesh_identity(root,[(P[role+' '+n],P[role+' | '+n]) for n in ['Head',*PARTS]]);assert now==orig
  ledger[role]={'id':sid,'original_rig_sha256':orig,'current_rig_sha256':now,'body_geometry_rest_unchanged':True,'wardrobe':'authored source-linked E atlas; independent original colors/no copied pixels','hair':'original approved D cosmetic donor retained, source palette correction & smooth layered curves only','face':skin}
 b.context.view_layer.update();return ledger
