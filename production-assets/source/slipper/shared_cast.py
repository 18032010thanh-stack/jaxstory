"""Slipper/Pick Dad/Teacher shared wardrobe only. Original R6 pivots untouched.
Caller must stage.start() from authorized original and attach authentic MISC."""
from pathlib import Path
import os,sys,json,math
from mathutils import Vector as V
import bpy as b
BASE=Path(__file__).resolve().parent
REPO=Path(os.environ.get('JAX_STORYTIME_REPO',str(BASE.parent/'repo'))).resolve()
sys.path.insert(0,str(REPO/'scripts'))
import stage as st
from math import sin,cos,pi
created={}

def clothing_uv(ob):
 d=ob.data; old=d.uv_layers.active
 uv=d.uv_layers.get('Shot Wardrobe') or d.uv_layers.new(name='Shot Wardrobe')
 vertices=[v.co.copy() for v in d.vertices]
 mn=[min(v[k] for v in vertices) for k in range(3)]
 mx=[max(v[k] for v in vertices) for k in range(3)]
 n=lambda q,a:(q[a]-mn[a])/(mx[a]-mn[a])
 # front(-Y), back(+Y), left(-X), right(+X), top(+Z), bottom(-Z)
 # rows written top/down by Pillow. Preserve original UV layer and all vertices.
 for f in d.polygons:
  a=max(range(3),key=lambda j:abs(f.normal[j])); pos=f.normal[a]>0
  tile={ (1,False):0,(1,True):1,(0,False):2,(0,True):3,(2,True):4,(2,False):5 }[(a,pos)]
  for l in f.loop_indices:
   q=vertices[d.loops[l].vertex_index]
   if a==1:u=n(q,0) if not pos else 1-n(q,0);v=n(q,2)
   elif a==0:u=n(q,1) if not pos else 1-n(q,1);v=n(q,2)
   else:u=n(q,0);v=n(q,1)
   uv.data[l].uv=((tile%3+.003+.994*u)/3,(1-tile//3+.003+.994*v)/2)
 d.uv_layers.active=uv; uv.active_render=True

def tex_material(file):
 key='Reference selective / '+file
 m=b.data.materials.get(key)
 if m:return m
 m=st.mat(key,(.38,.38,.38))
 nt=m.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'fabric'/file),check_existing=True); tx.image.pack()
 tx.extension='REPEAT';tx.interpolation='Linear';nt.nodes.active=tx
 nt.links.new(tx.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
 return m

def plate_hair(name,anch,front=True):
 """New removable platinum long straight/fringe accessory. No body or joints."""
 ivory=('eee8da','e8e1d3','f4eee3','ded7c8','e9e3d7','f2ebdd','e6dfd2','efe8da')
 # a cap with low nape and shallow front arcade
 ns=56; nr=9; verts=[]; faces=[]; mats=[]
 for j in range(nr+1):
  u=j/nr
  for i in range(ns):
   t=2*pi*i/ns; fl=max(0,cos(t))
   end=2.05-.88*fl**6
   phi=.055+u*(end-.055)
   r=sin(phi)
   s=1+.016*sin(i*2.61)+.013*sin(i*.77)
   verts.append((.673*r*sin(t)*s,-.672*r*cos(t)*s,.037+.792*cos(phi)))
 for j in range(nr):
  for i in range(ns):
   m=(i+1)%ns;k=j*ns+i
   faces.append((k,j*ns+m,(j+1)*ns+m,k+ns));mats.append((i//4+int(i%11==0))%len(ivory))
 o=st.mesh(name+' / crown',verts,faces);o.parent=anch
 for c in ivory:o.data.materials.append(st.color(c))
 for p,k in zip(o.data.polygons,mats):p.material_index=k;p.use_smooth=True
 # Back curtain from cheek sides, uninterrupted at the nape. Individual ridge rolls read as hair, not an opaque capsule.
 verts=[];faces=[];tile=[]; cols=72; rows=12
 for j in range(rows+1):
  u=j/rows
  for i in range(cols+1):
   s=i/cols; t=math.radians(58+244*s)
   wave=.027*sin(s*75*pi+u*.85)+.014*cos(s*23*pi+u*1.51)
   ending=-.75-.74*max(0,-cos(t))**1.5-.089*sin(s*11*pi)**2
   z=.41+(ending-.41)*u
   taper=(1-.14*u*u*(.3+.7*max(0,-cos(t))))
   top=.59+.107*sin(pi*u*.90)+wave
   x=top*sin(t)*taper + .034*sin(u*pi)*cos(t*4)
   yy=-(top+.03)*cos(t)*taper+.13*u**2*max(0,-cos(t))
   verts.append((x,yy,z))
 for row in range(rows):
  for i in range(cols):
   a=row*(cols+1)+i;faces.append((a,a+1,a+cols+2,a+cols+1));tile.append((i//6+int(i%7<2))%len(ivory))
 o=st.mesh(name+' / straight curtain',verts,faces);o.parent=anch
 for c in ivory:o.data.materials.append(st.color(c))
 for p,k in zip(o.data.polygons,tile):p.material_index=k;p.use_smooth=True
 # Narrow stepped bang plates, angled parted height and end points.
 if front:
  for i in range(9):
   x=(i-4)*.099
   z=.265 + (.085 if i%4==2 else .018) + .03*abs(i-4)/4
   end=(x+(.013 if i>=4 else -.021),-.61+.10*(x/.6)**2,z)
   rr=abs(x)
   pts=[(x*.58,-.23,.744), (x*.88,-.51+.06*(rr/.5)**2,.593), (x,-.647+.106*(rr/.5)**2,.435),end]
   strand(name+f' / fringe {i}',anch,pts,[.074,.084,.061,.007],[.022,.044,.024,.005],ivory[i%len(ivory)])
 for g in [-1,1]:
  for k in range(3):
   pts=[(g*(.43+.025*k),-.20,.58),(g*(.57+.038*k),-.43+.038*k,.22),
        (g*(.61+.051*k),-.43+.05*k,-.33),(g*(.638+.044*k),-.438+.051*k,-.73-.091*k),(g*(.601+.052*k),-.401+.044*k,-.90-.137*k)]
   strand(name+f' / face lock {g}:{k}',anch,pts,[.078,.088,.076,.055,.005],[.045,.051,.043,.025,.005],ivory[(k+1)%len(ivory)])
 return anch

def strand(n,pa,pts,widths,depth,col):
 # elliptical cross-sections, softly edged ends and a defined tip
 v=[]; f=[]; seg=8
 for p,w,d in zip(pts,widths,depth):
  for i in range(seg):
   a=i*2*pi/seg;v.append((p[0]+w*cos(a),p[1]+d*sin(a),p[2]))
 for j in range(len(pts)-1):
  for i in range(seg):
   a=j*seg+i;c=j*seg+(i+1)%seg;f.append((a,c,c+seg,a+seg))
 f.extend([tuple(reversed(range(seg))),tuple(range(len(v)-seg,len(v)))])
 ob=st.mesh(n,v,f);ob.parent=pa;ob.data.materials.append(st.color(col))
 for p in ob.data.polygons:p.use_smooth=True
 return ob

def remove_proxy(ob):
 # stage.part stores a representative Object, so invalidate only that source key.
 for k,v in list(st.cache.items()):
  if isinstance(v,b.types.Object) and v==ob: del st.cache[k]
 b.data.objects.remove(ob,do_unlink=True)

def drop_face_proxies(role):
 h=b.data.objects[role+' | Head']; a=next(o for o in h.parent.children if o.name.startswith('Face'))
 for ob in tuple(a.children):
  if ob.name!=role+' hair':remove_proxy(ob)
 return h,a

def actor(role,loc=None,size=1.0,wardrobe='black',crown='jax',hairblack='0b0b10',cyan_sole=False):
 """Creates exact branch pivot/mesh points; custom files are clothing UV/material and optional accessories."""
 if loc is None:loc=(0,0,3*size)
 u=st.actor(role,loc,size,'normal',crown if crown not in ('none','platinum') else None,
            outfit=None,coat='121113',ch=hairblack)
 hd,anc=drop_face_proxies(role)
 hd.data.materials[0]=st.color('eac48c' if wardrobe=='black' else 'f0d7ab')
 for suffix,z in (('Torso','torso'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','legs'),('Right Leg','legs')):
  o=b.data.objects[role+' | '+suffix]
  for x in list(o.parent.children):
   if x!=o and x.name.startswith('Plate'):remove_proxy(x)
  clothing_uv(o);o.data.materials.clear();o.data.materials.append(tex_material(wardrobe+'_'+z+'.png'))
  if cyan_sole and z=='legs':
   joint=o.parent
   st.part(joint,(0,0,-1.473),(.993,1.002,.041),'bccfd1',.019,name=role+' soft sock sole')
 hairanchor=st.empty(role+' | Hair accessory anchor',anc.location.copy(),hd.parent)
 if crown=='platinum':plate_hair(role+' hair',hairanchor)
 if crown=='jax':
  hair=b.data.objects[role+' hair']
  hair.location.z=.095;hair.scale.x*=1.055;hair.scale.y*=1.035;hair.scale.z*=.925
  # Keep the donor anchored to the original Head. Four removable pointed locks
  # fix the lifted back/side silhouette of the supplied black shag, not the facial rig.
  tufts=[
   ([(-.25,.18,.64),(-.46,.17,.73),(-.65,.15,.75),(-.83,.14,.73),(-1.02,.14,.79)],[.090,.098,.076,.04,.002]),
   ([(-.22,.28,.65),(-.38,.20,.82),(-.56,.20,.94),(-.655,.21,.92),(-.758,.22,1.018)],[.112,.088,.065,.025,.003]),
   ([(.31,.18,.63),(.47,.17,.77),(.60,.20,.79),(.74,.26,.88)],[.093,.083,.05,.003]),
   ([(.475,-.25,.53),(.614,-.47,.44),(.757,-.485,.22),(.784,-.48,-.012),(.736,-.47,-.324)],[.086,.068,.041,.017,.002]),
   ([(-.439,-.34,.47),(-.514,-.577,.28),(-.553,-.626,.057),(-.531,-.63,-.132),(-.462,-.60,-.322)],[.066,.058,.035,.013,.002])
  ]
  for i,(points,widths) in enumerate(tufts):
   strand(role+f' / curved asymmetric black lock {i}',hairanchor,[(x,y,z-(.12*max(0,z-.32))) for x,y,z in points],widths,
          [.060-.014*j for j in range(len(points)-1)]+[.002],'08080a')
 elif crown=='theo':
  hair=b.data.objects[role+' hair'];hair.location.z=.104
 u['shot_wardrobe']=wardrobe;u['branch_r6']=True;u['misc_projection_required']=True
 return u

def specs(role):
 return {n:b.data.objects[role+' '+n] for n in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
