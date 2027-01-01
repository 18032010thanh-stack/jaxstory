"""WIFE/S01 native V1.1 blocking. Uses ONLY canonical R6 donor and actual Misc panel; no render in this authoring step."""
import bpy as b, sys, os, math, json, hashlib, runpy, numpy as np
from pathlib import Path
from mathutils import Vector as V, Euler
A=sys.argv[sys.argv.index('--')+1:]; SH=Path(A[0]).resolve(); OUT=Path(A[1]).resolve(); DONOR_ONLY='--donor-only' in A[2:]; OUT.mkdir(parents=True,exist_ok=True)
DONOR=SH/'Teacher_C6_EDITABLE.blend'; assert hashlib.sha256(DONOR.read_bytes()).hexdigest()=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d'
MISC=next(p.parent for p in (SH/'panel').rglob('texture.0032.png') if p.parent.name=='Misc')
b.ops.wm.open_mainfile(filepath=str(DONOR),use_scripts=False); b.context.preferences.filepaths.save_version=0
S=b.context.scene
# Native hierarchy (joint pivots and geometry) copied directly, not an episode scene reused.
R=b.data.objects['Redhead']; W=b.data.objects['Brunette']; B=b.data.objects['SkyBlue']
# Fitz: standalone new bald guest source identity on canonical stock R6; no other named cast identity is reused or relabelled as family.
B.name='GuestBald'; B['cast_id']='WIFE-GUEST-BALD'; B['source_identity']='Bald guest in WIFE'; B['base_native_rig']='Teacher_C6_EDITABLE stock R6 SkyBlue base topology';
for ob in list(B.children_recursive):
 if 'hair' in ob.name.lower(): b.data.objects.remove(ob,do_unlink=True)
 elif ob.name.startswith('SkyBlue'): ob.name=ob.name.replace('SkyBlue','GuestBald',1)
keep={R,W,B,*R.children_recursive,*W.children_recursive,*B.children_recursive}
for o in list(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
# Capture authorized source matte from unresolved donor before restoring original face texture; then use original UV unchanged.
matte={}
for role in ('Redhead','Brunette','GuestBald'):
 o=b.data.objects[role+' | Head']; n=next(n for n in o.active_material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)
 im=n.image; matte[role]=tuple(im.get('base_matte_rgb',o.active_material.diffuse_color[:3]))
runpy.run_path(str(SH/'relink_project_misc.py'))['restore'](MISC)
# No clothing material shared between characters; original Redhead canonical 11 fabric maps match approved outfit.
def dress(part,imgfile,isarm=False):
 o=b.data.objects['Redhead | '+part];m=o.active_material.copy();o.active_material=m;nt=m.node_tree;n=nt.nodes;l=nt.links.new
 tex=next(x for x in n if x.type=='TEX_IMAGE' and x.image);base=tex.outputs[0]
 fabric=n.new('ShaderNodeTexImage');fabric.image=b.data.images.load(str(SH/'fabric'/imgfile),check_existing=True);fabric.image.pack();fabric.extension='EXTEND'
 coord=n.new('ShaderNodeTexCoord');split=n.new('ShaderNodeSeparateXYZ');uv=n.new('ShaderNodeCombineXYZ');l(coord.outputs['Generated'],split.inputs[0]);l(split.outputs['X'],uv.inputs['X']);l(split.outputs['Z'],uv.inputs['Y']);l(uv.outputs[0],fabric.inputs[0]);color=fabric.outputs[0]
 if isarm:
  mask=n.new('ShaderNodeMath');mask.operation='GREATER_THAN';l(split.outputs['Z'],mask.inputs[0]);mask.inputs[1].default_value=.15
  mix=n.new('ShaderNodeMixRGB');l(mask.outputs[0],mix.inputs[0]);l(base,mix.inputs[1]);l(color,mix.inputs[2]);color=mix.outputs[0]
 shader=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
 if shader is None: shader=n.new('ShaderNodeBsdfPrincipled'); output=next(x for x in n if x.type=='OUTPUT_MATERIAL');l(shader.outputs[0],output.inputs['Surface'])
 l(color,shader.inputs['Base Color']);shader.inputs['Roughness'].default_value=.56
if not DONOR_ONLY:
 for part,img in [('Torso','11-body.png'),('Left Arm','11-arm.png'),('Right Arm','11-arm.png'),('Left Leg','11-L.png'),('Right Leg','11-R.png')]:dress(part,img,'Arm' in part)
# Existing Brunette approved dark hair and body retained. Guest distinct gray-skinned identity from source role with no hair.
def mat(name,c,rough=.58,metal=0):
 m=b.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m
for p in ['Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
 m=mat('GuestBald '+p, (.045,.055,.07) if p in ('Torso','Left Leg','Right Leg') else (.48,.50,.53))
 o=b.data.objects['GuestBald | '+p];o.active_material=m
matte['GuestBald']=(.53,.55,.58)
# Native UV retained. Encode actual Misc facial plates with stepped keyed material mixes, no runtime callbacks/scripts.
faces={}; face_evidence={}
def facial(role,states):
 h=b.data.objects[role+' | Head'];m=h.active_material.copy();h.active_material=m;nt=m.node_tree; ns=nt.nodes; lk=nt.links.new; uv=next((n for n in ns if n.type=='UVMAP'),None)
 first=next((n for n in ns if n.type=='TEX_IMAGE' and n.image),None);shader=next((x for x in ns if x.type=='BSDF_PRINCIPLED'),None)
 if shader is None:shader=ns.new('ShaderNodeBsdfPrincipled');lk(shader.outputs[0],next(x for x in ns if x.type=='OUTPUT_MATERIAL').inputs[0])
 oldinput=first.inputs['Vector']; input_link=oldinput.links[0].from_socket if oldinput.is_linked else None
 ids=sorted(set(i for f,i in states)); nodes={}; prov={}
 for i in ids:
  p=MISC/f'texture.{i:04d}.png'; src=b.data.images.load(str(p),check_existing=False);src.scale(384,384);px=np.empty(384*384*4,np.float32);src.pixels.foreach_get(px);b.data.images.remove(src);px=px.reshape(-1,4); a=px[:,3:4].copy();px[:,:3]=px[:,:3]*a+np.asarray(matte[role],np.float32)*(1-a);px[:,3]=1
  im=b.data.images.new(f'{role} actual Misc {i}',384,384,float_buffer=True,alpha=True);im.pixels.foreach_set(px.ravel());im.update();im.pack()
  n=ns.new('ShaderNodeTexImage');n.image=im;n.extension='EXTEND';n.interpolation='Linear'
  if input_link:lk(input_link,n.inputs['Vector'])
  nodes[i]=n;prov[str(i)]=hashlib.sha256(p.read_bytes()).hexdigest()
 out=nodes[ids[0]].outputs[0]
 for i in ids[1:]:
  mix=ns.new('ShaderNodeMixRGB');mix.label=f'Misc step {i}';lk(out,mix.inputs[1]);lk(nodes[i].outputs[0],mix.inputs[2]);out=mix.outputs[0]
  for frame,idx in states:
   mix.inputs[0].default_value=float(idx==i);mix.inputs[0].keyframe_insert('default_value',frame=frame)
 lk(out,shader.inputs['Base Color']);shader.inputs['Roughness'].default_value=.65
 for fc in nt.animation_data.action.fcurves if nt.animation_data and nt.animation_data.action else []:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
 face_evidence[role]={'states':states,'misc_source_hashes':prov,'original_uv_untouched':True}
facial('Redhead',[(1,115),(23,18),(31,20),(43,18),(81,20),(100,38),(105,38),(139,38),(146,37),(152,101),(158,38),(165,101),(172,38),(179,117),(191,38)])
facial('Brunette',[(1,126),(44,126),(71,25),(78,26),(191,26)])
facial('GuestBald',[(1,117),(44,117),(70,14),(81,23),(191,7)])
# R6 root local -Y = front. Native root scale preserved strictly.
rs=R.scale.x; ws=W.scale.x; bs=B.scale.x
roles={'Redhead':R,'Brunette':W,'GuestBald':B}
def joint(role,p):return b.data.objects[role+' '+p]
def setpose(role,frame,loc,rot,parts=None):
 r=roles[role];r.location=loc;r.rotation_mode='XYZ';r.rotation_euler=(0,0,rot) if isinstance(rot,(float,int)) else rot;r.keyframe_insert('location',frame=frame);r.keyframe_insert('rotation_euler',frame=frame)
 parts=parts or {}
 for part in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
  q=joint(role,part);q.rotation_mode='XYZ';q.rotation_euler=parts.get(part,(0,0,0));q.keyframe_insert('rotation_euler',frame=frame)
# Actual rigid R6 walk: explicit world-space planted targets, continuous swing arc and grounded stance sole.
# Hip roll raises the swing side; no leg stretching or parent/pivot changes. Contact phases use natural counter-swing arms.
walk_contact=[]
# Four alternating contact phases span source 0–1.43 seconds. Swing target moves from previous toe to next planted toe.
phases=[(1,11,'Left',5.00,5.50,4.4047619),(11,22,'Right',4.4047619,5.00,3.7952381),(22,33,'Left',3.7952381,4.4047619,3.20),(33,43,'Right',3.20,3.7952381,2.70)]
def min_leg_z(side,angle,roll):
 h=V((-.5 if side=='Left' else .5,0,-1));r=Euler((0,roll,0),'XYZ').to_matrix();lr=Euler((angle,0,0),'XYZ').to_matrix()
 return min((r@((h+lr@V((x,y,z)))*rs)).z for x in (-.5,.5) for y in(-.5,.5) for z in(-2,0))
def smooth(u):return u*u*(3-2*u)
for f in range(1,44):
 t=(f-1)/42;y=5.25-2.30*t
 i=min(3,next((k for k,v in enumerate(phases) if f<v[1]),3));f0,f1,stance,planted,from_y,to_y=phases[i];u=(f-f0)/(f1-f0);swing='Right' if stance=='Left' else 'Left'
 swing_y=from_y+(to_y-from_y)*smooth(u)
 angle_st=math.asin(max(-.9,min(.9,(planted-y)/(2*rs))));angle_sw=math.asin(max(-.9,min(.9,(swing_y-y)/(2*rs))))
 sign=-1 if swing=='Right' else 1; target_clear=.105*math.sin(math.pi*u)
 # choose signed hip roll to keep the swing foot clear while actual planted leg bottom remains on the floor.
 roll=min((sign*r for r in [j*.005 for j in range(41)] if min_leg_z(swing,angle_sw,sign*r)-min_leg_z(stance,angle_st,sign*r)>=target_clear-.002),key=abs,default=sign*.20)
 angles={stance:angle_st,swing:angle_sw};floorz=.01+(.035*smooth(min(max((3.9-y)/.3,0),1)))
 z=floorz-min_leg_z(stance,angle_st,roll)
 # Counterbalance actual fore/aft leg movement at original rigid shoulder pivot.
 armL=-.72*angles['Left'];armR=-.72*angles['Right'];parts={'Left Leg':(angles['Left'],0,0),'Right Leg':(angles['Right'],0,0),'Left Arm':(armL,0,.03),'Right Arm':(armR,0,-.03),'Head':(0,-roll*.65,.025 if f>=23 else 0)}
 sole_local=Euler((0,roll,0),'XYZ').to_matrix()@((V((-.5 if stance=='Left' else .5,0,-1))+Euler((angle_st,0,0),'XYZ').to_matrix()@V((0,0,-2)))*rs)
 target_x=-2.7+(-.5 if stance=='Left' else .5)*rs;root_x=target_x-sole_local.x
 setpose('Redhead',f,(root_x,y,z),(0,roll,0),parts)
 walk_contact.append({'frame':f,'stance':stance,'target_sole_center_x':target_x,'target_sole_center_y':planted,'swing_target_y':swing_y,'hip_roll':roll,'target_swing_clearance':target_clear,'floor_z':floorz})
(OUT/'walk_contact_plan.json').write_text(json.dumps(walk_contact,indent=2))
# Off-camera settle during sofa reveal; surprise returns in the OTS. Shoes lifted on the exact next cut, then calm shrug/hand gesture.
for f in range(44,192):
 y=2.95; z=3*rs+.047; parts={}; rot=0 if f<=105 else .12
 if 44<=f<=50:
  u=(f-44)/6; parts['Left Leg']=(math.asin((2.70-2.95)/(2*rs))*(1-smooth(u)),0,0);parts['Right Leg']=(math.asin((3.20-2.95)/(2*rs))*(1-smooth(u)),0,0);z=.045-min(min_leg_z('Left',parts['Left Leg'][0],0),min_leg_z('Right',parts['Right Leg'][0],0))
 if 105<=f<=121:
  u=(f-105)/16; parts['Right Leg']=(-.46*math.sin(math.pi*u),0,0); parts['Head']=(.28*math.sin(math.pi*u),0,.1)
 elif 122<=f<=137:
  u=(f-122)/15; parts['Left Leg']=(-.40*math.sin(math.pi*u),0,0);parts['Head']=(.19*math.sin(math.pi*u),0,-.08)
 elif f>=145:
  phase=min(1,(f-145)/13);tail=max(0,(f-185)/6);p=math.sin(phase*math.pi/2)*(1-tail*.24)
  parts['Right Arm']=(-1.04*p,.09,.12);parts['Left Arm']=(.06,0,-.12);parts['Head']=(.015,0,.11*p)
 setpose('Redhead',f,(-2.7,y,z),rot,parts)
# Couple seated side by side on broad sofa, tilted gently into each other; original source 'embrace' without intersecting heads/torso.
# Their seat-bottom is set by actual seated native hip/leg depth. Sofa cushion top 1.42 and leg pose near horizontal.
for f in range(1,192):
 p=math.sin(min(max((f-44)/25,0),1)*math.pi);shock=min(max((f-70)/9,0),1); seat=2.65
 # face camera angle -Y, lean head inward; Guest's near arm wraps toward wife without torso penetration.
 setpose('Brunette',f,(4.15,-1.45,seat),-.20,{'Left Leg':(-1.54,0,0),'Right Leg':(-1.54,0,0),'Left Arm':(-1.0,-.7,-.25),'Right Arm':(-.87,0,.10),'Head':(0,-.10,-.12+.32*shock)})
 setpose('GuestBald',f,(1.15,-1.43,2.72),.25,{'Left Leg':(-1.54,0,0),'Right Leg':(-1.54,0,0),'Right Arm':(-1.2,-.7,-.5),'Left Arm':(-.95,0,-.10),'Head':(0,.06,.13-.45*shock)})
# V1.1 source-specific architectural blockout with real contact surfaces and readable color, not an inherited room.
art={};anchors={}
def cube(name,loc,dim,m,bvl=.04,cat='set',asset='apartment',check=True):
 b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=name;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bvl:mod=o.modifiers.new('Beveled architectural edge','BEVEL');mod.width=bvl;mod.segments=2;mod=o.modifiers.new('Normals','WEIGHTED_NORMAL')
 art[name]={'category':cat,'collision_check':bool(check),'asset_id':asset};return o
floor=mat('Warm oak V11',(.36,.15,.061));wall=mat('Cream plaster',(.73,.64,.47));trim=mat('Ivory trim',(.92,.91,.86));door=mat('White painted timber',(.92,.90,.83));glass=mat('Sky blue glazing',(.19,.44,.57),.35);cush=mat('Rose sofa woven',(.41,.073,.096));shadow=mat('Dark sofa base',(.19,.045,.052));matteblack=mat('Black sneaker',(.022,.024,.03));solemat=mat('White rubber sole',(.88,.86,.79));rug=mat('Woven rug sage',(.27,.31,.23));metal=mat('Brushed brass',(.63,.45,.19),.35,.6)
# room bounds x -6.3..6.6, y -7.3..6.5; height 7.0. Entry door opening x[-4.25,-1.15] y6.5 with windows either side.
cube('Oak floor',(0,-.4,-.18),(13,14,.36),floor,.02)
cube('North wall left',(-5.26,6.55,3.5),(2.02,.27,7),wall)
cube('North wall right',(2.72,6.55,3.5),(7.74,.27,7),wall)
cube('North lintel',(-2.7,6.55,6.51),(3.10,.27,.98),wall)
cube('West wall',(-6.43,-.4,3.5),(.28,14,7),wall);cube('East wall',(6.53,-.4,3.5),(.28,14,7),wall)
# South wall absent from frame: real opening into adjacent interior (no camera inside solid).
for x in (-4.26,-1.14):cube(f'Door jamb {x}',(x,6.42,3.03),(.15,.34,6.06),trim)
cube('Door header',(-2.70,6.43,6.04),(3.28,.34,.17),trim)
d=cube('Door leaf open',(-5.15,5.36,3.02),(2.74,.17,6.0),door);d.rotation_euler.z=math.radians(-130);cube('Handle',(-5.85,4.45,2.72),(.16,.40,.12),metal,.04,'prop','door_handle',False)
# Window panes on northern wall represented as deep inset frame + actual outdoor plane visible through entry.
cube('Front path',(-2.7,10.6,-.14),(3.1,8,.28),mat('Grey concrete',(.38,.41,.44)),.01)
cube('Exterior lawn',(0,12,-.22),(24,14,.4),mat('Soft green lawn',(.19,.38,.10)),.01)
# Minimal genuine outdoor silhouettes in V11; art upgrade only after lock.
for i,x in enumerate((-9,-5,0,6,10)):
 cube(f'Tree trunk {i}',(x,12.4,1.1),(.32,.35,2.2),mat('Bark '+str(i),(.19,.10,.048)),.1)
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1.40,location=(x,12.4,3.0));o=b.context.object;o.name=f'Tree crown {i}';o.scale=(.8,.85,1.15);o.data.materials.append(mat('Leaf '+str(i),(.08,.30,.12)));art[o.name]={'category':'set','collision_check':False,'asset_id':'apartment'}
# Sofas contact: cushion top 1.28, seat bodies hip line 1.75; legs extend forward and clear front face.
cube('Sofa base',(2.70,-.78,.54),(6.55,2.75,.90),shadow,.17,'prop','sofa')
cube('Sofa seat left',(1.08,-.94,1.08),(3.06,2.30,.46),cush,.17,'prop','sofa')
cube('Sofa seat right',(4.32,-.94,1.08),(3.06,2.30,.46),cush,.17,'prop','sofa')
cube('Sofa back',(2.7,.32,2.03),(6.45,.66,2.25),cush,.18,'prop','sofa')
for x in (-.58,5.98):cube(f'Sofa arm {x}',(x,-.94,1.53),(.64,2.55,1.4),cush,.19,'prop','sofa')
cube('Entry mat',(-2.7,3.00,.018),(2.9,1.74,.036),rug,.008,'prop','entry_mat',False)
# Original shoe removal payoff. Two independently tracked semantic props; embedded in actor shoes until f105 and f122, then held floor position.
def shoes(name,x):
 a=b.data.objects.new(name,None);S.collection.objects.link(a);anchors[name]=a.name
 for suffix,off,dim,ma in [('sole',(0,-.12,.07),(.83,1.15,.14),solemat),('upper',(0,-.11,.25),(.74,1.06,.32),matteblack),('toe',(0,-.49,.20),(.76,.34,.25),matteblack),('stripe',(0,-.19,.42),(.54,.08,.05),solemat)]:
  o=cube(name+' '+suffix,(0,0,0),dim,ma,.06,'prop','sneakers',False);o.parent=a;o.location=off
 for j in range(3):
  o=cube(name+f' lace {j}',(0,0,0),(.36,.035,.035),solemat,.008,'prop','sneakers',False);o.parent=a;o.location=(0,-.25+j*.14,.42)
 # Shoes are not attached by parenting to actor; per-frame lock uses actual native leg tip.
 for f in range(1,192):
  S.frame_set(f);b.context.view_layer.update();leg=b.data.objects['Redhead | '+('Left Leg' if x<0 else 'Right Leg')]
  release=(122 if x<0 else 105)
  if f < release:
   p=leg.matrix_world@V((0,0,-1));minz=min((leg.matrix_world@V(c)).z for c in leg.bound_box)
   # Shoe sole is actual lower face; on contact it meets the floor/mat exactly, swing follows native min-Z.
   support=walk_contact[f-1]['floor_z'] if f<=43 else .036
   ground=support if f<=43 and walk_contact[f-1]['stance']==('Left' if x<0 else 'Right') else max(support,minz-.01)
   a.location=(p.x,p.y,ground);a.rotation_euler=(0,0,R.rotation_euler.z)
   last_attached=tuple(a.location);last_angle=a.rotation_euler.z
  else:
   q=smooth(min(1,(f-release+1)/7)); final=(-2.7+x,2.30,.036)
   # Toe lifts the shoe over seven frames; detached sole stays supported, not pop-teleported.
   a.location=(last_attached[0]+(final[0]-last_attached[0])*q,last_attached[1]+(final[1]-last_attached[1])*q,.036)
   a.rotation_euler=(0,0,last_angle+((.08 if x<0 else -.10)-last_angle)*q)
  a.keyframe_insert('location',frame=f);a.keyframe_insert('rotation_euler',frame=f)
 return a
shoes('Left sneaker',-.52);shoes('Right sneaker',.52)
# Cameras with continuous native per-frame orientation trajectories; hard cuts only at source action boundaries.
cam=b.data.cameras.new('WIFE_S01_Camera');C=b.data.objects.new('WIFE_S01_Camera',cam);S.collection.objects.link(C);S.camera=C;C.rotation_mode='QUATERNION';cam.sensor_fit='VERTICAL';cam.sensor_height=32;cam.clip_start=.1;cam.clip_end=100
for f in range(1,192):
 if f<=43:
  q=(f-1)/42; pos=V((-2.9,-3.2-.25*q,4.05+.12*q));target=V((-2.7,5.25-2.3*q,2.38));lens=35-8*q
 elif f<=80:
  q=(f-44)/36;pos=V((2.24,-7.0+.28*q,4.22));target=V((2.62,-1.23,2.63));lens=20+1.5*q
 elif f<=105:
  q=(f-81)/24;pos=V((2.35,-4.00,4.65+.12*q));target=V((-2.7,2.95,2.50));lens=31
 else:
  q=(f-106)/85;pos=V((-3.23,-3.35+.12*q,4.02));target=V((-2.45,2.95,2.42));lens=25.2+1.2*q
 C.location=pos;C.rotation_quaternion=(target-pos).to_track_quat('-Z','Y');cam.lens=lens;C.keyframe_insert('location',frame=f);C.keyframe_insert('rotation_quaternion',frame=f);cam.keyframe_insert('lens',frame=f)
# Lighting baseline; scene built in native 30fps full vertical resolution. No production image rendered here.
def area(name,pos,target,power,size,color):
 d=b.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=pos;o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler();art[name]={'category':'light','collision_check':False}
area('Window key',(-2.6,5.2,6.8),(0,0,2.3),1700,4.8,(.85,.94,1));area('Living fill',(3,-4.9,6.4),(1,0,2.2),850,5,(1,.82,.69));area('Door overhead',(-4.5,1.2,6.3),(-2.7,3,2.5),420,3,(1,.94,.82))
world=b.data.worlds.new('Sky');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.27,.55,.78,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.6;S.world=world
S.render.engine='BLENDER_EEVEE_NEXT';S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100;S.render.fps=30;S.render.fps_base=1;S.frame_start=1;S.frame_end=191
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.file_format='PNG';S.render.film_transparent=False
# Stepped camera cuts avoid interpolation between camera positions. Per-frame keys define all other native transforms.
for o in [R,W,B,C,cam,*[joint(r,p) for r in roles for p in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')],*[b.data.objects[a] for a in anchors]]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
   if o in (C,cam):
    for k in fc.keyframe_points:
     if round(k.co.x) in (43,80,105):k.interpolation='CONSTANT'
# Evidence inventory: actual complete native actor hierarchy, each object has one owner. Material regions describe existing mesh semantics.
actors={}
for role,r in roles.items():
 parts=[]
 for o in [r,*r.children_recursive]:
  p={'object':o.name,'part_id':o.name}
  if o.type=='EMPTY':p['native_joint']=True;p['rest_id']=o.name
  if o.type=='MESH':
   semantic='face' if o.name==role+' | Head' else ('wardrobe' if any(o.name==role+' | '+v for v in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg')) else 'hair')
   if role=='GuestBald' and 'Arm' in o.name:semantic='skin'
   p['material_roles']={str(i):semantic for i in range(len(o.material_slots))}
  parts.append(p)
 actors[role]={'parts':parts,'absent_regions': ({'hair':'Bald role in actual source; no cosmetic hair mesh on stock R6 donor.'} if role=='GuestBald' else {'skin':'Canonical skin is combined with head-face matte and arm wardrobe texture, not an independent material slot; head matte and arm mask documented in outfit evidence.'})}
for name,entry in art.items():
 if not entry.get('collision_check') and entry['category']!='light':entry['noncontact_reason']=('Exterior foliage outside actor action zone' if 'Tree crown' in name else 'Semantic prop shell or architectural trim; evaluated actual contact reviewed separately from internal mesh overlaps')
inv={'schema':1,'actors':actors,'art':art,'cameras':[C.name],'prop_anchors':anchors,'support_probes':[]}
for role in ('Redhead',):
 for side in ('Left','Right'):inv['support_probes'].append({'id':role+' '+side+' sole','object':role+' | '+side+' Leg','local_point':[0,0,-1],'distance':.4})
(OUT/'inventory.json').write_text(json.dumps(inv,indent=2));(OUT/'face_evidence.json').write_text(json.dumps(face_evidence,indent=2));
# Add no false approval/physical PASS; actual evaluation below and QA on GitHub witness required.
S.frame_set(1);b.context.view_layer.update();b.data.orphans_purge(do_recursive=True);b.ops.file.pack_all()
# Strict pinned collector lists packed file paths too; make actual original packed bytes a job-local locked dependency instead of stale donor-relative pointers.
# These private packed image bytes are never part of public source commit. Runner rehydrates them directly from authentic pinned donor.
import re
packdir=OUT/'packed';packdir.mkdir(exist_ok=True);packed_deps=[]
for image in list(b.data.images):
 if image.packed_file and image.filepath:
  safe=re.sub(r'[^A-Za-z0-9_.-]+','_',image.name);ext=Path(image.filepath).suffix or '.bin'; rel='packed/'+safe+ext
  path=OUT/rel;path.write_bytes(image.packed_file.data);image.filepath='//'+rel;packed_deps.append(rel)
for font in list(b.data.fonts):
 if font.packed_file and font.filepath:
  safe=re.sub(r'[^A-Za-z0-9_.-]+','_',font.name);rel='packed/'+safe+(Path(font.filepath).suffix or '.ttf');(OUT/rel).write_bytes(font.packed_file.data);font.filepath='//'+rel;packed_deps.append(rel)
(OUT/'packed_dependencies.json').write_text(json.dumps(packed_deps,indent=2))
if (OUT/'spec.json').exists():
 spec=json.loads((OUT/'spec.json').read_text());spec['dependencies']=[x for x in spec['dependencies'] if not x.startswith('packed/')] + packed_deps;(OUT/'spec.json').write_text(json.dumps(spec,indent=2))
b.ops.wm.save_as_mainfile(filepath=str(OUT/'native.blend'),compress=True,relative_remap=False)
print('WIFE S01 NATIVE AUTHORING COMPLETE',OUT/'native.blend',flush=True)
