"""Apply only the two rejected source compositions to this canonical, already constructed family scene. Does not render."""
import bpy as b,numpy as np,hashlib,math,json,sys
from mathutils import Vector as V, Quaternion as Q,Matrix
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];M=Path(args[0]);P=Path(args[1]);P.mkdir(exist_ok=True,parents=True);s=b.context.scene;s.frame_set(1)
R=s.objects['Redhead'];B=s.objects['Brother'];H=s.objects['Mom'];A=s.objects['Redhead Left Arm'];E=s.objects['Brother Right Arm'];remote=s.objects['SharedRemote.BodyAndKeys'];g=remote.parent
R.location=(1.61,1.29,2.7136);B.location=(-1.61,1.65,2.8636);H.location=(-.45,5.11,2.9536)
# Map actual local long axis Z into world X, local thin dimension Y into Z; explicitly honor current rotation mode.
remote.rotation_mode='QUATERNION';remote.rotation_quaternion=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_quaternion();remote.scale=(.245,.091,.218)
def sm(z):z=min(1,max(0,z));return z*z*(3-2*z)
def bind(j,target,v,f):
 loc=j.matrix_world.translation;par=j.parent.matrix_world;w=par.to_3x3().inverted()@(target-loc);j.rotation_mode='QUATERNION';j.rotation_quaternion=v.rotation_difference(w);j.keyframe_insert('rotation_quaternion',frame=f)
for f in range(1,115):
 s.frame_set(f);d=f-1;t=d/30.;m=sm((d-60)/23);b.context.view_layer.update();o=.395;v1=V((-.50,0,-1.34));v2=V((.50,0,-1.34));r1=v1.length*R.scale.x;r2=v2.length*B.scale.x
 a=A.matrix_world.translation-V((o,0,0));c=E.matrix_world.translation+V((o,0,0));df=c-a;dist=df.length;assert abs(r1-r2)<dist<r1+r2
 x=df.normalized();t1=(r1*r1-r2*r2+dist*dist)/(2*dist);h=math.sqrt(r1*r1-t1*t1);nv=V((0,-1,0));y=(nv-nv.dot(x)*x).normalized();z=x.cross(y).normalized();angle=math.radians(27+7*math.sin(t*5.3)*(1-m));pt=a+t1*x+h*(y*math.cos(angle)-z*math.sin(angle))
 bind(A,pt+V((o,0,0)),v1,f);bind(E,pt-V((o,0,0)),v2,f);g.location=pt;g.keyframe_insert('location',frame=f)
 if d>=80:E.rotation_quaternion=E.rotation_quaternion.slerp(Q((1,0,0,0)),sm((d-80)/15)*.92);E.keyframe_insert('rotation_quaternion',frame=f)
 # A scolding, level gaze, both arms spread away from the hips, still with individual beats at onset/recovery.
 warn=sm((d-46)/35);relax=sm((d-101)/17)
 for name,dx,dy in [('Mom Right Arm',-9-8*warn,-6-11*warn+3*relax),('Mom Left Arm',-8-5*warn,6+6*warn-2*relax)]:
  o=s.objects[name];o.rotation_mode='XYZ';o.rotation_euler=tuple(map(math.radians,(dx,dy,0)));o.keyframe_insert('rotation_euler',frame=f)
# Each marker keeps a distinct source-motivated angle. Original parent HouseUnits is preserved.
def framecam(mark,start,end,eye,look,lens,rail):
 ob=next(m.camera for m in s.timeline_markers if m.frame==mark);ob.animation_data_clear();ob.data.lens=lens;e=V(eye);t=V(look);u=(t-e).normalized();par=ob.parent.matrix_world if ob.parent else Matrix.Identity(4)
 for f,off in [(start,-.5*rail),(end,.5*rail)]:
  ob.location=par.inverted()@(e+off*u);ob.rotation_euler=(par.to_quaternion().inverted()@u.to_track_quat('-Z','Y')).to_euler();ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_euler',frame=f)
 for fc in ob.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
framecam(1,1,15,(-1.20,-7.2,3.64),(-.1,1.76,2.81),45,.10)
framecam(16,16,38,(1.15,-4.28,3.54),(-.22,3.19,3.02),42,.08)
framecam(39,39,78,(.09,-5.43,3.53),(-.01,1.17,2.70),47.4,.08)
framecam(79,79,114,(.12,2.78,2.56),(-.13,5.05,2.50),12.78,.035)
# Specific genuine source-compatible angry atlas state. Keep original canonical head, geometry and custom UV and shader selection at native 62.
mat=s.objects['Mom | Head'].active_material;tr=mat.node_tree;node=tr.nodes.get('Mom DIBS current Misc 18');assert node
img=node.image;w,h=img.size[:];wanted=hashlib.sha256((M/'texture.0134.png').read_bytes()).hexdigest();assert wanted=='b9c8c6f06dfd85a48ba799aa03ebd0781bb676874f34456a1b7617cbcd795a5f';orig=b.data.images.load(str(M/'texture.0134.png'),check_existing=False);orig.scale(w,h);raw=np.empty(w*h*4,np.float32);orig.pixels.foreach_get(raw);b.data.images.remove(orig);p=raw.reshape(-1,4);alpha=p[:,3:4].copy();p[:,:3]=p[:,:3]*alpha+np.array(mat.diffuse_color[:3])*(1-alpha);p[:,3]=1
out=b.data.images.new('Mom DIBS actual existing Misc 134',w,h,alpha=True,float_buffer=True);out.colorspace_settings.name=img.colorspace_settings.name;out.pixels.foreach_set(p.ravel());out.update();out.pack();out.use_fake_user=True;node.image=out;node.label='Source scold - canonical Misc134';packed=bytes(out.packed_file.data);nm=hashlib.sha256(packed).hexdigest()+'.bin';(P/'deps').mkdir(exist_ok=True);(P/'deps'/nm).write_bytes(packed);out.filepath='//deps/'+nm
for pp in out.packed_files:pp.filepath=out.filepath
# Close the actually missing ceiling with warm plaster, give source room sky/window real depth. Existing floor, furniture and clock retained.
def mat(name,rgb):
 m=b.data.materials.get(name) or b.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);return m
def box(name,xyz,dim,col):
 b.ops.mesh.primitive_cube_add(size=1,location=xyz);o=b.context.object;o.name=name;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat(name,col));return o
new=[]
new.append(box('Interior.CreamCeiling',(0,0,8.84),(24,21.52,.25),(.88,.841,.70)))
new.append(box('Interior.SageWestWall',(-12,0,4.32),(.18,21.48,8.64),(.54,.64,.38)))
new.append(box('Exterior.ClearBlueSky',(0,36,8),(86,.2,30),(.32,.68,.80)))
new.append(box('Exterior.DistantHome',(3.8,23.3,2.33),(6.4,4.2,4.50),(.55,.40,.27)))
new.append(box('Exterior.DistantEaves',(3.8,23.3,4.70),(6.91,4.65,.23),(.38,.095,.061)))
for n in ('Living.North.pierA','Living.North.pierB','Living.North.pierC','Living.WindowLintel','Living.BelowWindow','Living.DoorLintel','Living.EastWall'):
 m=mat('Interior.SagePaint',(.54,.64,.39));s.objects[n].data.materials[0]=m
for n,colA,colB,sc in [('Living.Rug',(.39,.29,.17,1),(.75,.61,.40,1),195),('Living.Floor',(.19,.047,.015,1),(.55,.21,.055,1),6)]:
 ob=s.objects[n];m=mat(n+' individual finish',colA[:3]);ob.data.materials[0]=m;ns=m.node_tree.nodes;lk=m.node_tree.links;n0=ns.new('ShaderNodeTexNoise');n0.inputs['Scale'].default_value=sc;n0.inputs['Detail'].default_value=2;tex=ns.new('ShaderNodeTexCoord');vec=ns.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,5,.2)if 'Floor' in n else (1,1,1);lk.new(tex.outputs['Generated'],vec.inputs[0]);lk.new(vec.outputs[0],n0.inputs['Vector']);r=ns.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=colA;r.color_ramp.elements[1].color=colB;lk.new(n0.outputs['Fac'],r.inputs['Fac']);lk.new(r.outputs['Color'],ns.get('Principled BSDF').inputs['Base Color'])
inv=P/'inventory.json';j=json.loads(inv.read_text())
for ob in new:j['art'][ob.name]={'category':'environment' if ob.name.startswith('Exterior') else 'set','collision_check':True,'asset_id':'original-house'}
inv.write_text(json.dumps(j,indent=2)+'\n');sp=P/'spec.json';spec=json.loads(sp.read_text());spec['attempt']='try-10-recovered';spec['dependencies']=sorted(set(spec['dependencies'])|{'deps/'+nm});sp.write_text(json.dumps(spec,indent=2)+'\n')
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(P/'native.blend'),compress=True,relative_remap=False)
proof=P/'native-expression-proof.json'
j=json.loads(proof.read_text());matches=[a for a in j['Mom']['states'] if a['first_native']==62 and a['misc']==18];assert len(matches)==1;matches[0].update(misc=134,source_sha256=wanted,packed=bool(out.packed_file));proof.write_text(json.dumps(j,indent=2)+'\n')
print('Nonrendered source-retake native prepared, baseline+target validation required')
