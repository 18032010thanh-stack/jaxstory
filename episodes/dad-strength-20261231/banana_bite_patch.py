"""Scoped hero-fruit restage: rigid original curved fruit is grasped at one end, contacting the lower face before its story consequence. Native R6 joint and mesh retained."""
import bpy as b,os,json,math
from pathlib import Path
from mathutils import Vector as V, Matrix as M
s=b.context.scene;r=b.data.objects['DAD | R6'];h=b.data.objects['R6 | Head'];ar=b.data.objects['R6 | Right Arm'];bn=b.data.objects['DS.banana hero'];c=s.camera;v=os.getenv('DAD_VER','V1');v2=v=='V2';lo,hi=1624,1717;root=Path(os.environ.get('DAD_DIR',str(Path.cwd())));zero=V((0,0,0));lg=V((0,-.235,.144));end=V((0,.315,.168));span=end-lg;scale=5.30;L=span.length*scale;raw={};part=r.pose.bones['Right Arm'];propdat=['location','rotation_euler','scale'];camdat=['location','rotation_euler']
def interp(t):t=max(0,min(1,t));return t*t*(3-2*t)
def track(s,key,g):
 for p in key:s.keyframe_insert(data_path=p,frame=g+1)
def range_clear(obj,keys):
 for fc in obj.animation_data.action.fcurves:
  if fc.data_path not in keys:continue
  for k in list(fc.keyframe_points)[::-1]:
   if lo+1<=k.co.x<=hi+1:fc.keyframe_points.remove(k)
def donor():
 dg=b.context.evaluated_depsgraph_get();D=r.evaluated_get(dg);pb=D.pose.bones['Right Arm'];wb=D.matrix_world@pb.matrix;obj=ar.evaluated_get(dg);vs=[wb.inverted()@(obj.matrix_world@u.co) for u in obj.data.vertices];top=max(q.y for q in vs);sel=[q for q in vs if q.y>top-.22];rest=sum(sel,zero.copy())/len(sel);base=pb.parent.matrix@pb.parent.bone.matrix_local.inverted()@pb.bone.matrix_local;localworld=D.matrix_world@base;S=localworld.translation.copy();ori=localworld@rest;rad=(ori-S).length;H=h.evaluated_get(dg);ps=[H.matrix_world@V(u) for u in H.bound_box];cen=sum(ps,zero.copy())/8;front=(D.matrix_world.to_quaternion()@V((0,-1,0))).normalized();mouth=cen+front*.92+V((0,0,-.40));return S,rad,rest,localworld.copy(),mouth,front
for g in range(lo,hi+1):
 s.frame_set(g+1);raw[g]=donor()
for z,pp,ow,fcs in [(bn,propdat,bn,propdat),(c,camdat,c,camdat),(part,['rotation_quaternion'],r,[part.path_from_id('rotation_quaternion')])]:
 for g in [lo-1,hi+1]:
  s.frame_set(g+1);track(z,pp,g)
 range_clear(ow,fcs)
proof=[]
for g in range(lo,hi+1):
 S,R,rest,base,mouth,front=raw[g];u=interp((g-lo)/(42 if v2 else 40));chew=max(0,(g-1675)/42);tip=mouth+V((-.55*(1-u),-.10-.90*(1-u),-1.70*(1-u)-(.035+.055*(math.sin(chew*math.pi*3)**2))*u))
 # Two rigid reaches meet at the grip: shoulder sphere and rigid fruit tip sphere. The wrist
 # stays low and to screen right rather than the authored stock pose masking the eyes.
 axis=tip-S;d=axis.length;axis.normalize();t=(R*R-L*L+d*d)/(2*d);assert -R<t<R,(g,R,L,d,t);circle=S+t*axis;rho=math.sqrt(R*R-t*t);preferred=V((.35,-.91,.03 if v2 else -.04));pp=preferred-axis*preferred.dot(axis);P=circle+rho*pp.normalized();Q=rest.normalized().rotation_difference((base.inverted()@P).normalized());part.rotation_quaternion=Q;track(part,['rotation_quaternion'],g)
 y=(tip-P).normalized();z=V((0,0,1))-y*y.z;z.normalize();x=y.cross(z).normalized();z=x.cross(y).normalized();orientation=M((x,y,z)).transposed().to_quaternion()@V((0,1,0)).rotation_difference(span.normalized()).inverted();bn.rotation_euler=orientation.to_euler('XYZ');bn.scale=(scale,)*3;bn.location=P-orientation@(lg*scale);track(bn,propdat,g)
 # Framing follows reach, still cuts to a closer bite on original edit. No focal change on donor.
 cut=g>=1675;direction=V(((-.61 if v2 else -.34) if not cut else (-.75 if v2 else -.46),-1,.13 if not cut else .08)).normalized();mid=mouth.lerp(P,.32)+V((0,0,-.27 if not cut else -.16));dist=(12.15-.85*u if not cut else 9.90-.35*chew) if not v2 else (11.8-.72*u if not cut else 9.37-.45*chew);c.location=mid+direction*dist;c.rotation_euler=(mid-c.location).to_track_quat('-Z','Y').to_euler();track(c,camdat,g)
 if g in [1624,1640,1654,1666,1674,1675,1687,1702,1717]:proof.append({'ordinal':g,'target_mouth_clearance':round((tip-mouth).length,4),'rigid_tip_to_grip':round((tip-P).length,6),'rigid_shoulder_to_grip':round((P-S).length,6),'grip':list(P),'target_tip':list(tip)})
for z,pp in [(c,camdat),(bn,propdat),(r,[part.path_from_id('rotation_quaternion')])]:
 for fc in z.animation_data.action.fcurves:
  if fc.data_path not in pp:continue
  for k in fc.keyframe_points:
   if lo<=k.co.x<=hi+2:k.interpolation='CONSTANT' if round(k.co.x) in [lo,1675,hi+1] else 'LINEAR'
# Native hero fruit skin preserves the asset's curve. Dark tips separate its peel from the yellow vehicle.
# Only this object uses the material, only in the two intended shots. Other variants remain unmodified.
fruit=next(q for q in bn.children_recursive if q.type=='MESH');mesh=fruit.data.copy();fruit.data=mesh;owner_matrix=bn.matrix_world.inverted()@fruit.matrix_world
channel=mesh.color_attributes.new(name='DS_banana_skin',type='FLOAT_COLOR',domain='POINT')
for j,vert in enumerate(mesh.vertices):
 p=owner_matrix@vert.co;along=abs(p.y);a=max(0,min(1,(along-.237)/.063));a=a*a*(3-2*a);foot=max(0,min(1,(.085-p.z)/.065));main=V((.91,.69,.012)).lerp(V((.51,.37,.018)),foot*.62);tone=main.lerp(V((.12,.057,.015)),a*.96);channel.data[j].color=(*tone,1)
sl=fruit.material_slots[0];old=sl.material;new=old.copy();new.name='DS.Banana warm peel and brown tip (hero shot only)';sl.link='OBJECT';sl.material=new;nt=new.node_tree;n=nt.nodes;l=nt.links;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED');mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=bs.inputs['Base Color'].default_value;attr=n.new('ShaderNodeVertexColor');attr.layer_name=channel.name;l.new(attr.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
for shader in list(n):
 if shader.type in ['EMISSION','BSDF_DIFFUSE'] and shader.outputs[0].is_linked:l.new(mix.outputs[0],shader.inputs['Color'])
for g,level in [(0,0.),(lo-1,0.),(lo,1.),(hi,1.),(hi+1,0.),(2915,0.)]:mix.inputs[0].default_value=level;mix.inputs[0].keyframe_insert(data_path='default_value',frame=g+1)
for fc in nt.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'
for row in proof:
 g=row['ordinal'];s.frame_set(g+1);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();D=r.evaluated_get(dg);act=D.matrix_world@D.pose.bones['Right Arm'].matrix@raw[g][2];rootm=bn.evaluated_get(dg).matrix_world;row['actual_banana_grip_to_skin']=round((rootm@lg-act).length,5);row['actual_tip_error']=round((rootm@end-V(row['target_tip'])).length,5)
assert max(x['actual_banana_grip_to_skin'] for x in proof)<.02 and max(x['actual_tip_error'] for x in proof)<.01,proof
s.frame_set(1);b.context.preferences.filepaths.save_version=0;p=Path(os.environ.get('DAD_PATCH_OUT',str(root/'out'/('DAD_STRENGTH_'+v+'.blend'))));b.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True,relative_remap=False);(root/'qa'/('R10-bite-'+v+'.json')).write_text(json.dumps({'native_fruit_asset':'same original Kenney food-kit curved banana geometry; corrected longitudinal axis, uniform prop scale','immutable_actors':True,'original_cut_ordinal':1675,'native':p.name,'measured':proof},indent=2));print('Scoped actual fruit',v,proof[4],flush=True)
