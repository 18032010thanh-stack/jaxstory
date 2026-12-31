"""Repair two native cartoon story shots only: one bad decision, a stationary father, then the same sore wrist soothed by her other hand. Original cast stays whole."""
from pathlib import Path
import bpy as b,math,os,json
from mathutils import Vector as V,Quaternion as Q,Euler,Matrix as M
from mathutils.bvhtree import BVHTree
s=b.context.scene;O=b.data.objects;c=s.camera;A=O['Mom'];D=O['DAD | R6'];L=O['Mom Left Arm'];R=O['Mom Right Arm'];M1=O['Mom | Left Arm'];M2=O['Mom | Right Arm'];hd=O['Mom Head'];lo,cut,hi=2557,2612,2653;root=Path(os.getenv('DAD_DIR',str(Path.cwd())));v=os.environ.get('DAD_VER','V1');v2=v=='V2';zero=V((0,0,0));actual={}
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def k(o,props,g):
 for p in props:o.keyframe_insert(data_path=p,frame=g+1)
def known(g,rows):
 for ((ga,a),(gb,bb)) in zip(rows,rows[1:]):
  if ga<=g<=gb:
   u=ease((g-ga)/(gb-ga));return V(a).lerp(V(bb),u) if isinstance(a,(list,tuple)) else a*(1-u)+bb*u
 return rows[-1][1]
def raw(p,mesh):
 p.rotation_quaternion=Q();b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();e=mesh.evaluated_get(dg);a=p.evaluated_get(dg).matrix_world.copy();vs=[j.co for j in e.data.vertices];loz,hiz=min(a.z for a in vs),max(a.z for a in vs);ps=[e.matrix_world@q for q in vs if q.z<loz+.13*(hiz-loz)];rest=a.inverted()@(sum(ps,zero.copy())/len(ps));src=a.translation.copy();return src,((a@rest)-src).length,a,rest
def aim(p,t,info):
 S,rr,mm,rs=info;dst=S+(t-S).normalized()*rr;p.rotation_quaternion=rs.normalized().rotation_difference((mm.inverted()@dst).normalized());return dst
def B(o,dg):
 ev=o.evaluated_get(dg);pts=[ev.matrix_world@q.co for q in ev.data.vertices];return BVHTree.FromPolygons(pts,[p.vertices[:] for p in ev.data.polygons])
props={A:['location','rotation_euler'],L:['rotation_quaternion'],R:['rotation_quaternion'],hd:['rotation_quaternion'],c:['location','rotation_euler']}
for o,d in props.items():
 for g in [lo-1,hi+1]:s.frame_set(g+1);k(o,d,g)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in d:continue
  for pt in list(fc.keyframe_points)[::-1]:
   if lo+1<=pt.co.x<=hi+1:fc.keyframe_points.remove(pt)
# Old action had both arms intersecting the seated man's legs even when not moving. Different world-space zones now isolate each arm.
for g in range(lo,hi+1):
 s.frame_set(g+1);re=(g>=cut);u=(g-cut)/(hi-cut) if re else (g-lo)/(cut-lo-1);pulse=math.sin(u*math.pi)
 if not re:
  advance=known(g,[(2557,0),(2569,-.14),(2578,-.14),(2584,.66),(2587,.68),(2597,-.40),(2611,-.45)])
  A.location=(191.62+advance,1.16,2.85-.06*pulse);A.rotation_euler=(.015,.055*max(advance,0),2.18+.033*pulse);hd.rotation_quaternion=Euler((-.17+.26*ease((g-2588)/9),.07,-.055-.13*pulse)).to_quaternion()
 else:
  A.location=(193.16,-2.96,2.85-.045*pulse);A.rotation_euler=(.02,-.08-.05*pulse,.22 if not v2 else -.06);hd.rotation_quaternion=Euler((.08+.26*ease(u/.4),-.16+.052*math.sin(math.pi*2*u),-.12+.09*pulse)).to_quaternion()
 for ob in [A,hd]:k(ob,props[ob],g)
 dL=raw(L,M1);dR=raw(R,M2);sl,rl=dL[:2];sr,rr=dR[:2]
 if not re:
  line=known(g,[(2557,(-.90,-.45,.26)),(2569,(-.85,-.20,.48)),(2576,(-.85,-.29,.44)),(2584,(1.,-.025,.865)),(2587,(1.,-.025,.865)),(2594,(-.75,-.56,.40)),(2599,(-.58,-.63,.43)),(2611,(-.52,-.68,.38))]);pl=aim(L,sl+line,dL)
  # Far arm stays on her side until after impact, never reaching toward the man's knees or hands.
  wash=ease((g-2595)/12);dst=sr+V((-.91,-.29,-.68));pr=aim(R,dst.lerp(sl+V((-.32,-.31,.68)),wash),dR)
  mid=V((193.99,.70,4.44 if not v2 else 4.39));direction=V(((-.19 if not v2 else .24)+.02*pulse,-1,.07 if not v2 else .13)).normalized();dist=15.02-.35*pulse if not v2 else 14.95-.42*pulse
 else:
  # A clear two-person cut gives way to a single-person close-up: injured left arm held up, other palm supports that wrist, face unobscured.
  trem=.06*math.sin(u*math.pi*5)*(1-u);pl=aim(L,sl+V((.73+.04*pulse,-.66+trem,-.22+.13*math.sin(u*math.pi))),dL);wrist=sl.lerp(pl,.78);pr=aim(R,wrist+V((0,-.14,-.12)),dR)
  mid=V((193.13,-3.42,3.72+.04*pulse));direction=V((.27 if not v2 else .78,-1,.12 if not v2 else .26)).normalized();dist=6.05-.12*pulse if not v2 else 5.70-.17*pulse
 k(L,props[L],g);k(R,props[R],g);c.location=mid+direction*dist;c.rotation_euler=(mid-c.location).to_track_quat('-Z','Y').to_euler();k(c,props[c],g)
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();ll=B(M1,dg);rrtree=B(M2,dg);lk={};rk={}
 for ob in D.children_recursive:
  if ob.type!='MESH' or ob.hide_render or ob.name.startswith('DS.neutral'):continue
  obj=B(ob,dg);q=ll.overlap(obj);r=rrtree.overlap(obj)
  if q:lk[ob.name]=len(q)
  if r:rk[ob.name]=len(r)
 actual[g]={'g':g,'left_intersections':lk,'uninjured_right_intersections':rk,'active_palm':list(pl),'support_palm':list(pr),'hurt_wrist_support_center_gap':round((pr-sl.lerp(pl,.78)).length,5),'head':list(A.matrix_world.translation)}
for o,d in props.items():
 for fc in o.animation_data.action.fcurves:
  if fc.data_path in d:
   for a in fc.keyframe_points:
    if lo<=a.co.x<=hi+2:a.interpolation='CONSTANT' if round(a.co.x) in [lo,cut,hi+1] else 'LINEAR'
hit=[g for g in actual if actual[g]['left_intersections']];wrong=[(g,r) for g,r in actual.items() if r['uninjured_right_intersections'] or any('Leg' in n for n in r['left_intersections'])];ops={'actual_left_contact_ordinals':hit,'uninjured_arm_or_leg_collisions':wrong,'measurements':list(actual.values())};proof=root/'qa'/os.getenv('DAD_REBOUND_PROOF','R13-rebound-'+v+'.json');proof.write_text(json.dumps(ops,indent=1));print('MEASURE ACTUAL LEFT',hit,'OTHER OR LEG',[a for a,z in wrong],flush=True);assert hit and len(hit)<=20 and min(hit)>2567 and max(hit)<2600 and not wrong,(hit,[(a,z['uninjured_right_intersections'],z['left_intersections']) for a,z in wrong][:9])
# Conventional 3D graphic impact marks from original comedy: native geometry, only at checked contact, plus a brief tremble around HER wrist.
def color_mat(name,rgb):
 m=b.data.materials.new(name);m.diffuse_color=(*rgb,1.);m.use_nodes=True;n=m.node_tree.nodes;n.clear();sh=n.new('ShaderNodeEmission');sh.inputs[0].default_value=(*rgb,1);sh.inputs[1].default_value=.9;oo=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(sh.outputs[0],oo.inputs[0]);return m
red=color_mat('DS.Impact coral',(1.0,.105,.027));gold=color_mat('DS.Impact golden',(1.0,.64,.016));graphics=[]
def tick(n,angle,aa,zz,sore=False):
 m=b.data.meshes.new('DS.ink diamond '+n);m.from_pydata([(-.052,0,.07),(0,0,.43),(.067,0,.14),(0,0,0)],[],[(0,1,2,3)]);m.materials.append(gold if sore else red);o=b.data.objects.new('DS.comedy '+n,m);s.collection.objects.link(o);o.rotation_euler=(0,angle,0);graphics.append(o)
 for g,hidden in [(0,True),(aa-1,True),(aa,False),(zz,False),(zz+1,True),(2915,True)]:o.hide_render=hidden;o.keyframe_insert(data_path='hide_render',frame=g+1)
 for g in range(aa,zz+1):
  t=(g-aa)/max(1,zz-aa);dy=.48+.24*t if not sore else .39+.15*t;q=V(actual[g]['active_palm']);q.y-=.62 if not sore else .35;dx=math.sin(angle);dz=math.cos(angle);o.location=q+V((dx*dy,0,dz*dy));k(o,['location'],g);ss=(.70+.40*math.sin(math.pi*t))*(.84 if sore else 1.);o.scale=(ss,ss,ss);k(o,['scale'],g)
 for fc in o.animation_data.action.fcurves:
  for a in fc.keyframe_points:a.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
contactg=hit[0]
for i,x in enumerate([-.78,-.22,.49,1.10]):tick('contact %02d'%i,x,contactg,min(contactg+9,2595))
for i,x in enumerate([-.93,.68]):tick('sore wrist %02d'%i,x,2615,2629,True)
# Match original eyeline: keep the canonical fixed platform, posts, ladder and roof as clear depth cues.
# The episode-owned decorative slanted chute faces the far side of the platform in these two pickup shots.
# It is no longer physically in front of the actors' silhouettes. No T1 map or actor object is moved.
for item in [o for o in s.objects if o.type=='MESH' and o.name.startswith('DS.slide stripe')]:
 old=item.location.copy();rr=item.rotation_euler.copy();far=old.copy();far.y=11.2-old.y;frot=rr.copy();frot.x=-rr.x
 for gi,switch in [(0,False),(lo-1,False),(lo,True),(hi,True),(hi+1,False),(2915,False)]:
  item.location=far if switch else old;item.rotation_euler=frot if switch else rr;k(item,['location','rotation_euler'],gi)
 for fc in item.animation_data.action.fcurves:
  for kpt in fc.keyframe_points:kpt.interpolation='CONSTANT'
s.frame_set(1);b.context.preferences.filepaths.save_version=0;dest=Path(os.getenv('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+v+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=False);print('NATIVE REBOUND',v,dest,hit,flush=True)
