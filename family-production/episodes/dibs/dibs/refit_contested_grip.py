"""The actual R14 rejected waist-held receiver is refitted to physical endpoints and source-facing poses. Native only; no rendering."""
import bpy as b,math,json,hashlib,sys,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as T
args=sys.argv[sys.argv.index('--')+1:];params=json.loads(Path(args[0]).read_text())[0]['params'];M=Path(args[1]);p=Path(args[2]);p.mkdir(exist_ok=True,parents=True);idx=int(args[3]) if len(args)>3 else 0;params=json.loads(Path(args[0]).read_text())[idx]['params']
s=b.context.scene;O=s.objects;s.frame_set(1);R=O['Redhead'];B=O['Brother'];L=O['Redhead Left Arm'];E=O['Brother Right Arm'];remote=O['SharedRemote.BodyAndKeys'];gr=remote.parent;go=remote.rotation_quaternion.copy();h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
def sm(z):z=min(1,max(0,z));return z*z*(3-2*z)
def bind(j,target,vec,f):
 loc=j.matrix_world.translation;par=j.parent.matrix_world.to_3x3();j.rotation_quaternion=vec.rotation_difference(par.inverted()@(target-loc));j.keyframe_insert('rotation_quaternion',frame=f)
# Save exact pre-change pose and therefore exact k95. Only authorized C03-side pre-reveal sequence is changed.
orig={}
for f in range(1,115):
 s.frame_set(f);orig[f]=[O[n].rotation_euler.copy() for n in ('Redhead Head','Brother Head')]
for f in range(1,88):
 s.frame_set(f);k=f-1;t=k/30.;m=sm((k-60)/23);rad=math.radians
 # Keep the shaft continuous through every arguing-frame. Blend the hands during the first 9 mostly off-camera reveal frames; k86 onward is immutable, with original k88 release and k95 expression.
 v=1-sm((k-77)/9)
 near,xx,ay,az,bx,by,bz,delta,pitch=params;g=.395+(near-.395)*v;oldv1=V((-.5,0,-1.34));oldv2=V((.5,0,-1.34));v1=oldv1.lerp(V((-xx,ay,az)),v);v2=oldv2.lerp(V((bx,by,bz)),v)
 a=L.matrix_world.translation-V((g,0,0));c=E.matrix_world.translation+V((g,0,0));df=c-a;dist=df.length;r1=v1.length*R.scale.x;r2=v2.length*B.scale.x;assert abs(r1-r2)<dist<r1+r2;x=df.normalized();pr=(r1*r1-r2*r2+dist*dist)/(2*dist);hh=math.sqrt(r1*r1-pr*pr);nv=V((0,-1,0));y=(nv-nv.dot(x)*x).normalized();z=x.cross(y).normalized();oldangle=27+7*math.sin(t*5.3)*(1-m);a45=27+7*math.sin(45/30*5.3);ang=rad(oldangle+v*(delta-a45));center=a+pr*x+hh*(y*math.cos(ang)-z*math.sin(ang))
 bind(L,center+V((g,0,0)),v1,f);bind(E,center-V((g,0,0)),v2,f);
 if k>=80:
  E.rotation_quaternion=E.rotation_quaternion.slerp(Q((1,0,0,0)),sm((k-80)/15)*.92);E.keyframe_insert('rotation_quaternion',frame=f)
 gr.location=center;gr.keyframe_insert('location',frame=f)
 # Keep long X axis physically unchanged while slightly rolling the buttons toward camera.
 remote.rotation_mode='QUATERNION';remote.rotation_quaternion=Q((1,0,0),rad(pitch*v))@go;remote.keyframe_insert('rotation_quaternion',frame=f)
 for nx,name in enumerate(('Redhead Head','Brother Head')):
  j=O[name];angles=orig[f][nx];j.rotation_mode='XYZ';j.rotation_euler=(angles.x+rad(6.5*v),angles.y,angles.z+rad((-35 if nx==0 else 41)*v));j.keyframe_insert('rotation_euler',frame=f)
# Original remote again carries constant orientation at k86, well before k95, without a visible or physical snap.
s.frame_set(88);remote.rotation_quaternion=go;remote.keyframe_insert('rotation_quaternion',frame=88)
# For 62–114 existing #134 authority expression and all other approved C04 states remain unchanged; at hold Mom initial now genuinely worried.
def original_baked(role,base,nf):
 mat=O[role+' | Head'].active_material;tr=mat.node_tree;source=M/f'texture.{nf:04d}.png';assert h(source)=={20:'0472210f829510499d1bcf33f1dd2483cb4205f8408fe1da1447cc5ae4cbf7d9',96:'8e516a4b41f3b7646fd1395c75ce036f02ff71bd462de88028f58aa9d082aecf'}[nf];w,hh=base.image.size[:];raw=b.data.images.load(str(source),check_existing=False);raw.scale(w,hh);px=np.empty(w*hh*4,np.float32);raw.pixels.foreach_get(px);b.data.images.remove(raw);rgba=px.reshape(-1,4);alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+np.array(mat.diffuse_color[:3])*(1-alpha);rgba[:,3]=1.
 im=b.data.images.new(role+' DIBS original R15 Misc '+str(nf),w,hh,alpha=True,float_buffer=True);im.colorspace_settings.name=base.image.colorspace_settings.name;im.pixels.foreach_set(px);im.update();im.pack();im.use_fake_user=True;return im
mt=O['Mom | Head'].active_material.node_tree;mn=mt.nodes['Mom DIBS current Misc 98'];mim=original_baked('Mom',mn,20);mn.image=mim
bt=O['Brother | Head'].active_material.node_tree;base=next(n for n in bt.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='Brother Misc 88');im=original_baked('Brother',base,96);new=bt.nodes.new('ShaderNodeTexImage');new.name='Brother DIBS authentic dissatisfied Misc 96';new.image=im;new.interpolation=base.interpolation;new.extension=base.extension
if base.inputs['Vector'].is_linked:bt.links.new(base.inputs['Vector'].links[0].from_socket,new.inputs['Vector'])
dest=[l.to_socket for l in list(base.outputs['Color'].links)];mx=bt.nodes.new('ShaderNodeMixRGB');mx.name='Brother real debate not broad grin';bt.links.new(base.outputs['Color'],mx.inputs[1]);bt.links.new(new.outputs['Color'],mx.inputs[2])
for end in dest:bt.links.new(mx.outputs['Color'],end)
v=mx.inputs[0]
for f,x in [(1,1.),(78,1.),(79,0.)]:v.default_value=x;v.keyframe_insert('default_value',frame=f)
for curve in bt.animation_data.action.fcurves:
 for kf in curve.keyframe_points:kf.interpolation='CONSTANT'
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
if (p/'native-expression-proof.json').exists():
 proof=json.loads((p/'native-expression-proof.json').read_text());am=[r for r in proof['Mom']['states']if r['first_native']==1 and r['until_exclusive']==62];assert len(am)==1;am[0].update(misc=20,source_sha256=h(M/'texture.0020.png'),packed=True);proof['Brother']['states'].insert(0,dict(misc=96,first_native=1,until_exclusive=79,source_sha256=h(M/'texture.0096.png'),packed=True));(p/'native-expression-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if (p/'spec.json').exists():
 spec=json.loads((p/'spec.json').read_text());spec['attempt']='try-16-continuous-endcap-grip';(p/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
print('Prepared numerical C03 candidate',idx,p.name)
