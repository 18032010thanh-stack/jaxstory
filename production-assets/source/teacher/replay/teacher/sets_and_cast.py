"""Teacher retake: auth rig geometry and new wardrobe/sets, no imported scenery."""
from pathlib import Path
from math import *
import sys,json
import bpy as b
from mathutils import Vector as V
D=Path(__file__).resolve().parent; R=D.parent/'repo'
sys.path[:0]=[str(R/'scripts'),str(R/'lab/v2'),str(D/'frozen_shared')]
import stage as st
from shared_cast import clothing_uv,actor as shared_actor,drop_face_proxies,remove_proxy
import face
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
JART={}
cache={}
def init(misc_map):
 face.tracks={role:[(0,i) for i in sorted(set(ids))] for role,ids in misc_map.items()}
 panel=face.open_panel(D/'face')
 st.start('lab/Dad-Tank-V2.blend');S=st.S
 for o in S.objects:o.hide_render=True
 S.render.engine='BLENDER_WORKBENCH'
 S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=.19
 S.display.render_aa='FXAA';S.display.shading.light='STUDIO';S.display.shading.color_type='TEXTURE'
 S.display.shading.show_cavity=False;S.display.shading.show_shadows=False
 S.display.shading.show_specular_highlight=False;S.display.shading.background_type='WORLD'
 S.world.color=(.45,.60,.75)
 S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100
 S.render.image_settings.file_format='PNG';S.render.image_settings.compression=12
 S.render.fps=60
 c=st.cam;c.hide_render=False;S.camera=c;c.data.type='PERSP';c.data.sensor_fit='VERTICAL';c.data.sensor_height=32
 c.data.clip_start=.035;c.data.clip_end=80
 return S,c,panel
def assign_mats(o,mats,ids=None):
 for c in mats:o.data.materials.append(st.color(c))
 if ids is not None:
  for p,i in zip(o.data.polygons,ids):p.material_index=i
 return o
def empty(n,loc=(0,0,0),pa=None):
 return st.empty(n,loc,pa)
def simple_mesh(n,v,f,pa=None,loc=(0,0,0),mats=(),ids=None):
 ob=st.mesh(n,v,f);ob.parent=pa;ob.location=loc;assign_mats(ob,mats,ids);return ob
def tex_material(p):
 p=Path(p).resolve();key=str(p)
 if key in cache:return cache[key]
 m=st.mat(p.stem,(.75,.72,.66));nt=m.node_tree
 t=nt.nodes.new('ShaderNodeTexImage');t.image=b.data.images.load(str(p),check_existing=True);t.image.pack()
 t.extension='REPEAT';t.interpolation='Linear';nt.nodes.active=t
 nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']);cache[key]=m;return m
def piece(n,loc,dim,c,pa=None,bevel=.012,wood=False):
 dx,dy,dz=[v/2 for v in dim]
 v=[(-dx,-dy,-dz),(dx,-dy,-dz),(dx,dy,-dz),(-dx,dy,-dz),(-dx,-dy,dz),(dx,-dy,dz),(dx,dy,dz),(-dx,dy,dz)]
 f=[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
 ob=simple_mesh(n,v,f,pa,loc,(c,))
 if wood:
  uv=ob.data.uv_layers.new(name='Authored wood orientation')
  for p in ob.data.polygons:
   for i in p.loop_indices:
    x,y,z=ob.data.vertices[ob.data.loops[i].vertex_index].co
    u=(x+dx)/(2*dx)
    v=(y+dy)/(2*dy) if abs(p.normal.z)>.5 else (z+dz)/(2*dz)*.16
    if abs(p.normal.x)>.5:u=(y+dy)/(2*dy)
    uv.data[i].uv=(u,v)
 if bevel:
  mod=ob.modifiers.new('Manufactured small radius','BEVEL');mod.width=bevel;mod.segments=2
 return ob
def cyl(n,loc,r,h,c,pa=None,side=24):
 v=[(r*cos(i*tau/side),r*sin(i*tau/side),z) for z in (-h/2,h/2) for i in range(side)]
 f=[tuple(reversed(range(side))),tuple(range(side,2*side))]+[(i,(i+1)%side,(i+1)%side+side,i+side) for i in range(side)]
 return simple_mesh(n,v,f,pa,loc,(c,))
def tube(n,start,end,r,c,pa=None):
 a,e=V(start),V(end); o=cyl(n,(a+e)/2,r,(e-a).length,c,pa,14)
 o.rotation_euler=(e-a).to_track_quat('Z','Y').to_euler();return o
def ellipse(n,loc,a,c,pa=None,segments=30,rings=16):
 v=[(a[0]*sin(j*pi/rings)*cos(i*tau/segments),a[1]*sin(j*pi/rings)*sin(i*tau/segments),a[2]*cos(j*pi/rings)) for j in range(1,rings) for i in range(segments)]
 v+=[(0,0,a[2]),(0,0,-a[2])]
 f=[(j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i) for j in range(rings-2) for i in range(segments)]
 f+=[(len(v)-2,i,(i+1)%segments) for i in range(segments)]
 f+=[(len(v)-1,(rings-2)*segments+(i+1)%segments,(rings-2)*segments+i) for i in range(segments)]
 o=simple_mesh(n,v,f,pa,loc,(c,))
 for p in o.data.polygons:p.use_smooth=True
 return o
def word(n,t,p,size,c,pa=None,axis='wall',align='CENTER',extrude=.002):
 cr=b.data.curves.new(n,'FONT');cr.body=t;cr.size=size;cr.align_x=align;cr.align_y='CENTER'
 cr.font=b.data.fonts.get('DejaVu Sans Bold') or b.data.fonts.load(FONT);cr.extrude=extrude
 obj=st.put(st.link(b.data.objects.new(n,cr)),p,pa);obj.data.materials.append(st.color(c))
 if axis=='wall':obj.rotation_euler.x=pi/2
 return obj
def pivots(role):return {n:b.data.objects[role+' '+n] for n in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
def hairstyle(role,ank,style):
 # Hair-only accessory. Scalp cap and contiguous tapered clump paths. No face geometry or articulation.
 if style=='davis':
  color=['351506','46200c','542710','632d11','733619','54200b'];R_x,R_y,R_z=.682,.66,.767
  phase=.11
  def ending(t):
   return 1.20+.85*sin(t)**2+.55*max(0,-cos(t))**2 - .07*sin(3*t)
  def p(t,ph,dr=0):
   sr=sin(ph);dr+=.013*sin(27*t+ph*2)+.008*sin(13*t-ph)
   pos=V(((R_x+dr)*sr*sin(t)+.13*(1-sr)**2,-(R_y+dr)*sr*cos(t),.013+(R_z+dr)*cos(ph)))
   return pos
 elif style=='orange':
  color=['c94b08','e35606','e96a08','e95b08','e77612','e46a0c'];R_x,R_y,R_z=.695,.668,.794
  phase=-.51
  def ending(t):
   return 1.28+.67*abs(sin(t))+.66*max(0,-cos(t))-.33*exp(-((t-.52)/.58)**2)
  def p(t,ph,dr=0):
   sr=sin(ph);dr+=.011*sin(25*t+ph*1.6)
   return V(((R_x+dr)*sr*sin(t)-.11*(1-sr)**2,-(R_y+dr)*sr*cos(t),.016+(R_z+dr)*cos(ph)))
 else:
  color=['1a0c08','27100b','38180d','2a1007','291309','201109'];R_x,R_y,R_z=.682,.651,.775
  phase=.15
  def ending(t):return 1.14+.88*abs(sin(t))+.39*max(0,-cos(t))+.16*sin(t)*max(0,cos(t))
  def p(t,ph,dr=0):
   sr=sin(ph);dr+=.011*sin(24*t+ph*2)
   return V(((R_x+dr)*sr*sin(t),-(R_y+dr)*sr*cos(t),.014+(R_z+dr)*cos(ph)))
 n=64;k=14; vv=[]; ff=[]; ids=[]
 for j in range(k+1):
  f=(j+.04)/k
  for i in range(n):
   a=tau*i/n; ph=.02+f*ending(a); vv.append(tuple(p(a,ph)))
 for j in range(k):
  for i in range(n):
   a=j*n+i;k2=j*n+(i+1)%n;ff.append((a,k2,k2+n,a+n));ids.append((i//6)%len(color))
 ob=simple_mesh(role+' hand-swept scalp',vv,ff,ank,mats=color,ids=ids)
 for f in ob.data.polygons:f.use_smooth=True
 # narrow, softly tapered ridges distinguish actual swept silhouette from a solid helmet
 for j in range(29 if style=='davis' else 15):
  a=(j/29*tau if style=='davis' else j/15*tau)+phase; target=ending(a)
  line=[]
  for k in range(13):
   f=k/12;pa=.22+(target-.16)*f
   th=a+(.62 if sin(a)<0 else -.40)*(1-f)**1.3
   aa=p(th,pa,.022+.020*sin(f*pi))
   if style=='davis' and f>.90:
    aa+=V((.06*sin(a),-.05*cos(a),.022))*(f-.9)*10
   line.append(aa)
  _ribbon(role+' tapered lock '+str(j),line,ank,color[(j+1)%len(color)],.085 if style=='davis' else .114,.045)
 if style!='davis':
  # Observed long side strands, not generic smooth tube over face.
  for side in (-1,1):
   for j in range(5):
    x=side*(.53+.040*j)
    lane=[V((.63*x,-.30+.04*j,.60)),V((x,-.48+.04*j,.36)),V((x+side*.03,-.52+.050*j,-.12)),
          V((x+side*.026,-.576+.044*j,-.69)),V((x+side*.017,-.594+.040*j,-1.29-.034*j))]
    _ribbon(role+f' face lock {side} {j}',lane,ank,color[(j+(side>0))%len(color)],.130,.057)
  for j in range(20):
   a=radians(66+228*j/19);x=.693*sin(a);y=-.704*cos(a)
   lane=[V((x*.52,y*.55,.64)),V((x*.91,y*.84,.38)),V((x,y,-.48)),V((x*.94,y+.11,-1.36-.16*max(0,-cos(a))))]
   _ribbon(role+f' back lock {j}',lane,ank,color[j%len(color)],.113,.056)
 return ob
def _ribbon(n,line,pa,c,width,depth):
 v=[];f=[]; m=8
 for j,p in enumerate(line):
  u=j/(len(line)-1)
  tg=(line[min(j+1,len(line)-1)]-line[max(j-1,0)]).normalized()
  radial=V((p.x,p.y,p.z*.60+.25)).normalized()
  nrm=(radial-tg*radial.dot(tg)).normalized()
  cross=nrm.cross(tg).normalized()
  mult=max(.028,(sin(u*pi)**.45)*(.94-.15*u)+.09*(1-u))
  for i in range(m):
   a=tau*i/m;v.append(tuple(p+cross*(width*mult*cos(a))+nrm*(depth*mult*sin(a))))
 for j in range(len(line)-1):
  for i in range(m):
   k=j*m+i;q=j*m+(i+1)%m;f.append((k,q,q+m,k+m))
 f.extend([tuple(reversed(range(m))),tuple(range(len(v)-m,len(v)))])
 ob=simple_mesh(n,v,f,pa,mats=(c,))
 for p in ob.data.polygons:p.use_smooth=True
 return ob
def casting(role,sz,loc,wardrobe,skin,hair=None,haircol=None):
 if wardrobe=='black':
  rt=shared_actor(role,loc,sz,wardrobe='black',crown='jax',hairblack='080706')
  # Nearest verified project accessory match: Jax geometry tinted black; Theo is long bob.
  ob=b.data.objects[role+' hair'];ob.scale.x*=1.010;ob.scale.y*=1.005;ob.scale.z*=1.015
  ob.rotation_euler.z=radians(-8);ob.location.z+=.015
  hd=b.data.objects[role+' | Head'];hd.data.materials[0]=st.color(skin)
  j=pivots(role)['Head']; anc=next(o for o in j.children if o.name.startswith('Face'))
  hc=empty(role+' styled locks',anc.location,j)
  for item in tuple(anc.children):
   if item.name.startswith(role+' / top silhouette lock'):item.parent=hc
 else:
  rt=st.actor(role,loc,sz,'normal',hair if hair not in ('davis','orange','brunette') else None,None,'151414',haircol)
  hd,anchor=drop_face_proxies(role);hd.data.materials[0]=st.color(skin)
  pp=pivots(role)
  for n in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
   ob=b.data.objects[role+' | '+n]; suffix='torso' if n=='Torso' else 'arm' if n.endswith('Arm') else 'leg'
   for x in list(ob.parent.children):
    if x!=ob and x.name.startswith('Plate'):remove_proxy(x)
   clothing_uv(ob);ob.data.materials.clear();ob.data.materials.append(tex_material(D/f'wardrobe/{wardrobe}_{suffix}.png'))
  if hair in ('davis','orange','brunette'):
   hairstyle(role,anchor,hair)
   # FacePanel hides accessories in the Face subnode unless named role hair.
   # Move cosmetic hair to independent (but still original Head-parented) attachment.
   hh=empty(role+' Cosmetic head attachment',anchor.location,pp['Head'])
   for x in tuple(anchor.children):x.parent=hh
 rt['wardrobe_revision']='redo-W01';rt['rig_identity']='branch jax/avatar.json exact unchanged pivots, source-matched dress'
 JART[role]=(rt,pivots(role))
 return JART[role]
def headset(j):
 pa=j['Head'];m='0f0e0e'
 # Art-directed facsimile after mismatch search: capsule headset rather than over-ear/gaming asset.
 ellipse('Headset right cup',(-.571,-.058,.47),(.105,.155,.163),m,pa)
 ellipse('Headset left cup',(.570,-.046,.48),(.109,.144,.164),m,pa)
 for side in (-1,1):
  a=V((side*.60,-.074,.52))
  for i in range(1,19):
   v=i/18*pi/2
   e=V((side*.607*cos(v),-.001-.075*cos(v),.47+.667*sin(v)))
   tube('Headset band',a,e,.022,m,pa);a=e
 for a,e in zip([(-.59,-.17,.45),(-.553,-.46,.282),(-.335,-.610,.272)],
                [(-.553,-.46,.282),(-.335,-.610,.272),(-.178,-.661,.273)]):
  tube('Mic curved boom',a,e,.043,m,pa)
 ellipse('Headset tip',(-.161,-.665,.268),(.078,.055,.073),m,pa)
def bodypack(j):
 pa=j['Torso'];root=empty('Personal mic LED stays ON',(-.556,-.553,-.49),pa)
 piece('Mic pack rectangular matte case',(0,0,0),(.47,.142,.663),'0d0b0b',root,.016)
 tube('Mic pack antenna',(-.147,0,.33),(-.147,0,.667),.025,'100e0e',root)
 for a,e in zip([(.115,-.012,.30),(.107,-.005,.58),(.16,-.005,.91)],
                [(.107,-.005,.58),(.16,-.005,.91),(.20,.020,1.224)]):
  tube('Cable into head mic',a,e,.031,'110f0f',root)
 piece('Silver cable pull tab',(.101,-.081,.284),(.094,.028,.086),'c4c7be',root,.005)
 led=cyl('Wearable live light',(-.098,-.092,.113),.091,.034,'ff1d1a',root);led.rotation_euler.x=pi/2
 d=cyl('Wearable red inset',(-.098,-.113,.114),.057,.014,'dc0b09',root);d.rotation_euler.x=pi/2
 word('Wearable ON legend','ON',(.067,-.084,-.012),.076,'ffffff',root)
 return root
