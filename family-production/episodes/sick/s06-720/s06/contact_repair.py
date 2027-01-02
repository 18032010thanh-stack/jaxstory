"""Measured S06 composition repair: bell on camera-right, reaction placard left clear of Dad's face, actual raised window and neighbor walkways."""
import bpy as b,math
from mathutils import Vector
s=b.context.scene;o=s.objects;C=s.camera
def key(ob,k,f,v):setattr(ob,k,v);ob.keyframe_insert(k,frame=f)
def palm(name,d):
 e=o[name].evaluated_get(d);m=e.to_mesh()
 try:ps=[e.matrix_world@v.co for v in m.vertices];mi=min(q.z for q in ps);ma=max(q.z for q in ps);vv=[q for q in ps if q.z<mi+.27*(ma-mi)];mid=sum(vv,Vector())/len(vv);return min(vv,key=lambda p:(p-mid).length*.7+.33*p.y)
 finally:e.to_mesh_clear()
# Refit a real wide/high opening, not an image shelf. The exterior neighbors each stand on a 3D porch behind the aperture.
for name,xx in [('green living left return',23.92),('green living right return',38.08)]:ob=o[name];ob.location.x=xx;ob.scale.x=4.84/5.92;ob.scale.z=1.22;ob.location.z=4.71
ob=o['green living sill'];ob.scale.x=1.32;ob.location.z=1.67;ob.scale.z=1.084;ob=o['living high header'];ob.location.z=8.79;ob.scale.x=1.32
for ob in list(o):
 if ob.name.startswith(('sash','curtain fold','curtain rod')):ob.location.x=31+(ob.location.x-31)*1.32;ob.scale.x*=1.32;ob.location.z=(ob.location.z-4.73)*1.44+5.71;ob.scale.z*=1.44
decks=[('NightStripeFather',27.30,9.03,1.69),('PolkaNeighbor',29.13,9.42,2.71),('StripeNeighborKid',33.02,8.99,3.73),('OldStarNeighbor',34.67,9.55,1.95)]
for a,x,y,h in decks:
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,h/2));pl=b.context.object;pl.name='window porch level for '+a
 for v in pl.data.vertices:
  for i,z in enumerate([2.30,2.3,h]):v.co[i]*=z
 pl.data.materials.append(b.data.materials['cedar'])
for n in range(1041,1207):
 f=n-1040;s.frame_set(f);d=b.context.evaluated_depsgraph_get();l=palm('Left Arm | sculpt',d);r=palm('Right Arm | sculpt',d);bell=o['Dad left gold handbell'];sign=o['Dad sign hand anchor'];key(bell,'location',f,r+Vector((0,-.06,-.20)));key(sign,'location',f,l-Vector((0,.06,.17)) if n>=1117 else (69,-28,3));key(sign,'rotation_euler',f,(math.radians(1),math.radians(-25 if n<1147 else -24),0))
 if n>=1079:
  for a,x,y,h in decks:
   ob=o[a];p=ob.location.copy();p.x=x+(p.x-round(p.x,1))*.4;p.y=y;p.z=h+ob.scale.z*3+.008;key(ob,'location',f,p)
 if n<1117:
  u=(n-1041)/75;pos=(31,-8.7-3.73*u**1.55,6.02+.17*u);aim=(31,1.65,6.62-.9*u);key(C,'location',f,pos);key(C,'rotation_quaternion',f,(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y'));key(C.data,'lens',f,32.4-.7*u)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
