"""Source-cued bedside cast reveal and waist-level two-handed pillow; true armature bone targets at fixed donor scale. No image render."""
import bpy as b,math,sys,json
from mathutils import Vector,Matrix
from pathlib import Path
s=b.context.scene;o=s.objects;d=b.context.evaluated_depsgraph_get();dst=Path(sys.argv[sys.argv.index('--')+1]);dst.mkdir(exist_ok=True,parents=True);base=Path(sys.argv[sys.argv.index('--')+2]);groups=json.loads((base/'members.json').read_text());dad=o['DAD | R6'];pa=o['Dad cotton pillow grip'];fl=o['Pillow released down'];children=[z for z in pa.children if z.type=='MESH'];cold={};C=s.camera
def key(z,n,f,v):setattr(z,n,v);z.keyframe_insert(n,frame=f)
original_meshes=[o[n] for w in ('Dad','Grandpa','BabySister','Brother','Redhead') for n in groups[w] if o[n].type=='MESH'];cold={z.name:[] for z in original_meshes}
for f in (32,33,61,62):
 s.frame_set(f)
 for z in original_meshes:cold[z.name].append(z.hide_render)
# Isolated source close (F64-120) contains Mom with thermometer only; do not globally unhide authentic hidden donor meshes.
for name,old in cold.items():
 z=o[name]
 for f,hide in [(32,old[0]),(33,True),(61,True),(62,old[3])]:key(z,'hide_render',f,hide)
for z in children:
 for f in range(62,104):key(z,'hide_render',f,True)
 key(z,'hide_render',104,False)
# Match cropped right edge of the source family wide, not a foreground extra blocking Dad's actual close shot.
for n in range(61,184):
 f=n+1;s.frame_set(f)
 if n<=102:
  pp=dad.location.copy();pp.x=7.25;pp.y=3.54;key(dad,'location',f,pp)
 if 103<=n<163:
  sib=o['Brother'];pp=sib.location.copy();pp.x=7.18;pp.y=5.23;key(sib,'location',f,pp)
# Actual visible forearm lowest palm, not a guessed bone head. 2-D target is derived from original F240 pillow centre at the waist.
def grip(n):
 z=o[n].evaluated_get(d);m=z.to_mesh();vs=[z.matrix_world@v.co for v in m.vertices];z.to_mesh_clear();lo=min(v.z for v in vs);hi=max(v.z for v in vs);sel=[v for v in vs if v.z<lo+.39*(hi-lo)];y=min(v.y for v in sel);zt=lo+.18*(hi-lo);return min(sel,key=lambda p:abs(p.z-zt)*1.1+abs(p.y-y)*.96)
old_r=fl.location.copy();newburst=None;act=[]
for n in range(103,141):
 f=n+1;s.frame_set(f);mw=dad.matrix_world;center=mw.translation;tips=[]
 for side,fac in [('Left',-1),('Right',1)]:
  pb=dad.pose.bones[side+' Arm'];hand=grip(side+' Arm | sculpt');mp=mw@pb.matrix;sh=mp.translation;aim=Vector((center.x+fac*(1.32+.07*math.sin((n-103)*.21)),center.y-1.25,2.85+.25*math.sin((n-103)*.18)))
  q=(hand-sh).rotation_difference(aim-sh);T=Matrix.Translation(sh)@q.to_matrix().to_4x4()@Matrix.Translation(-sh);pb.matrix=mw.inverted()@T@mp;b.context.view_layer.update();pb.keyframe_insert('rotation_quaternion',frame=f);tips.append(grip(side+' Arm | sculpt'))
 l,r=tips;dx=(r-l).normalized();up=Vector((0,0,1));yy=up.cross(dx).normalized();zz=dx.cross(yy).normalized();Q=Matrix((dx,yy,zz)).transposed().to_quaternion();key(pa,'rotation_quaternion',f,Q);key(pa,'location',f,(l+r)*.5+.37*zz);key(pa,'scale',f,((r-l).length/2.1+.06,1,1-.12*(.5+.5*math.sin((n-110)*.20))));newburst=pa.location.copy();act.append([n,list(l),list(r),list(pa.location)])
for n in range(141,184):
 f=n+1;s.frame_set(f);key(fl,'location',f,newburst)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dst/'native.blend'),compress=True);(dst/'native-hold.json').write_text(json.dumps(act,indent=1))
