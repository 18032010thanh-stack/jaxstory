"""One 57-frame original editorial cut. Existing vendor hands one curved fruit to the actual stock baby; native camera now looks away from the ladder."""
from pathlib import Path
import bpy as b, math, os, json
from mathutils import Vector as V,Matrix as M, Quaternion as Q,Euler
s=b.context.scene;v=os.environ.get('DAD_VER','V1');V2=v=='V2';root=Path(os.getenv('DAD_DIR',str(Path.cwd())));lo,hi=2346,2402;store=b.data.objects;baby=store['Baby'];adult=store['Student White'];bn=store['DS.banana hero'];vehicle=store['DS.banana truck full assembly'];c=s.camera;ap=store['Student White Right Arm'];bp=store['Baby Left Arm'];am=store['Student White | Right Arm'];bm=store['Baby | Left Arm'];ah=store['Student White Head'];bh=store['Baby Head'];orb=V((0,0,0));lg=V((0,-.235,.144));tip0=V((0,.315,.168));span=tip0-lg;size=2.45;L=span.length*size
def ease(t):t=max(0,min(1,t));return t*t*(3.-2*t)
def key(o,props,g):
 for p in props:o.keyframe_insert(data_path=p,frame=g+1)
work={c:['location','rotation_euler'],bn:['location','rotation_euler','scale'],vehicle:['location'],baby:['location','rotation_euler'],adult:['location','rotation_euler'],ap:['rotation_quaternion'],bp:['rotation_quaternion'],ah:['rotation_quaternion'],bh:['rotation_quaternion']}
for o,pp in work.items():
 for g in [lo-1,hi+1]:s.frame_set(g+1);key(o,pp,g)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in pp:continue
  for k in list(fc.keyframe_points)[::-1]:
   if lo+1<=k.co.x<=hi+1:fc.keyframe_points.remove(k)
def naked(piv,mesh):
 piv.rotation_quaternion=Q();b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();pe=piv.evaluated_get(dg);su=mesh.evaluated_get(dg);basis=pe.matrix_world.copy();pts=[j.co for j in su.data.vertices];z0=min(j.z for j in pts);z1=max(j.z for j in pts);points=[su.matrix_world@j for j in pts if j.z<z0+.20*(z1-z0)];rest=basis.inverted()@(sum(points,orb.copy())/len(points));sp=basis.translation.copy();return sp,((basis@rest)-sp).length,basis,rest
def aim(piv,d,t):
 S,R,m,rs=d;p=S+(t-S).normalized()*R;piv.rotation_quaternion=rs.normalized().rotation_difference((m.inverted()@p).normalized());return p
def two(S,R,B,L,prefer):
 ax=B-S;d=ax.length;ax.normalize();u=(R*R-L*L+d*d)/(2*d);assert -R<u<R,(d,R,L,u);pref=prefer-ax*ax.dot(prefer);return S+ax*u+pref.normalized()*math.sqrt(max(0,R*R-u*u))
proof=[]
for g in range(lo,hi+1):
 s.frame_set(g+1);u=(g-lo)/(hi-lo);ad=ease((u-.05)/.55);release=ease((u-.72)/.28);bend=ad*(1.-.57*release);lift=ease((u-.04)/.60);hold=ease((u-.69)/.31);lean=.22 if V2 else .17
 adult.location=(184.12+.13*bend,5.14+.08*release,2.667-.13*bend);adult.rotation_euler=(.028+.09*bend,lean*bend,.41+.06*bend)
 baby.location=(186.36-.13*lift+.04*hold,4.96,1.273+.045*math.sin(math.pi*u));baby.rotation_euler=(.035*lift,-.06*lift,-.66+.19*hold)
 vehicle.location=(185.57,8.92,0);ah.rotation_quaternion=Euler((.27+.12*bend,.04,.39)).to_quaternion();bh.rotation_quaternion=Euler((-.19-.08*lift,0,-.26+.19*hold)).to_quaternion()
 for o in [baby,adult,vehicle,ah,bh]:key(o,work[o],g)
 dB=naked(bp,bm);dA=naked(ap,am)
 # Child's genuine left hand reaches up from below, later tucks the fruit against the chest.
 S=dB[0];t=S+V((-.16-.16*lift,-.63,.08+.72*lift-.23*hold));pb=aim(bp,dB,t)
 # Rigid banana's opposite tip initially floats above the child's reaching palm, makes contact at 0.58 s, then stays with the baby.
 dest=pb+V((-.10*(1-ad),.01+.03*(1-ad),.79*(1-ad)))
 sa,ra=dA[:2];gr=two(sa,ra,dest,L,V((-.32,-.94,-.06 if not V2 else .12)));sw=gr+V((-.46*release,.17*release,.56*release));pa=aim(ap,dA,sw);key(ap,['rotation_quaternion'],g);key(bp,['rotation_quaternion'],g)
 # Prop orientation uses the donor's true long axis. Both ends are guaranteed rigid.
 y=(dest-gr).normalized();z=V((0,0,1))-y*y.z;z.normalize();x=y.cross(z).normalized();z=x.cross(y).normalized();ori=M((x,y,z)).transposed().to_quaternion()@V((0,1,0)).rotation_difference(span.normalized()).inverted();bn.scale=(size,)*3;bn.rotation_euler=ori.to_euler('XYZ');bn.location=gr-ori@(lg*size);key(bn,work[bn],g)
 mid=V((185.19,5.03,2.49 if not V2 else 2.33));direction=V(((-.29 if not V2 else .38)+.034*lift,-1,.17 if not V2 else .10)).normalized();dist=(10.86-.48*lift) if not V2 else (9.97-.55*lift);c.location=mid+direction*dist;c.rotation_euler=(mid-c.location).to_track_quat('-Z','Y').to_euler();key(c,work[c],g)
 if g in [2346,2362,2377,2384,2390,2402]:proof.append({'g':g,'seller_hand_to_held_end':round((pa-gr).length,5),'baby_palm_to_other_tip':round((pb-dest).length,5),'title':'hand-to-baby purchase, no displaced chronology'})
for o,pp in work.items():
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in pp:
   for k in fc.keyframe_points:
    if lo<=k.co.x<=hi+2:k.interpolation='CONSTANT' if round(k.co.x) in [lo,hi+1] else 'LINEAR'
assert proof[2]['seller_hand_to_held_end']<.01 and proof[-2]['baby_palm_to_other_tip']<.04,proof
s.frame_set(1);b.context.preferences.filepaths.save_version=0;out=Path(os.getenv('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+v+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False);qf=root/'qa'/os.getenv('DAD_BUY_PROOF','R12-counter-'+v+'.json');qf.write_text(json.dumps({'objects':'same baby and seller: rigid native shoulders; one real curved existing banana','source_cut':[lo,hi],'native':out.name,'contacts':proof},indent=2));print('Native handoff sampled',proof,flush=True)
