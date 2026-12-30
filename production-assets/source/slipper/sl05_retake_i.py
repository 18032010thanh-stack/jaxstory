"""SL05 from locked SL04 C. Immutable distinct Brother and Son in approved Mom-state.
Original stock rigid pivots; Brother leans on planted heel, shoe never transferred."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL05_OUT','render/SL05-RET-I');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL04-RETAKE-C/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl04_retake_c.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL04_OUT']='audit/.SL05_C_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl04'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];J=p['J'];Jm=p['Jm'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];real=p['real'];sole=p['sole'];strap=p['strap']
p['pose4'](271);p['camera4'](271);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL04-RETAKE-C/outgoing_267_271.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6
for n,o in J.items():assert dm(o.matrix_world,prev['joints_world'][n])<1e-6,n
base_root=A.matrix_basis.copy();base_root_world=A.matrix_world.copy();base_joints={n:o.matrix_basis.copy() for n,o in J.items()};base_sole=shoe.matrix_world.copy()
# Import exactly the owner-reviewed Brother asset without editing any visible mesh.
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend'
approved=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert hashlib.sha256(CAST.read_bytes()).hexdigest()==approved['sha256']
role=json.loads((BASE/'audit/approved_all_role_names.json').read_text())['SL.CH.BROTHER']
with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (source,dst):dst.objects=role['all_objects']
for o in dst.objects:
 if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
B=b.data.objects['Brother'];assert B['SL_actor_id']=='SL.CH.BROTHER'
JB={k:b.data.objects['Brother '+k] for k in J}
expected=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']['Brother']
def hs(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
def geom_sig(o):return hs([o.name,o.parent.name if o.parent else '',o.parent_bone,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],list(o.location),list(o.scale)])
for k,h in expected['body_objects'].items():assert geom_sig(b.data.objects['Brother | '+k])==h,k
assert list(B.scale)==expected['scale'] and B['immutable_rig_mesh_signature']==expected['signature']
for o in (B,*B.children_recursive):o.hide_render=False;o.hide_viewport=False
# Keep Mom distinct but off camera; original face panel is on canonical head.
def setmisc(actor,k):
 h=b.data.objects[actor+' | Head'];node=h.active_material.node_tree.nodes.active;skin=np.array(h.active_material.diffuse_color[:3],dtype=np.float32)
 src=b.data.images.load(real['url'][k],check_existing=False);src.scale(384,384)
 px=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(px);b.data.images.remove(src)
 rgba=px.reshape((-1,4));alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
 im=b.data.images.new(actor+' Authentic Misc '+str(k),384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();node.image=im
 return node,im
sm=setmisc('Son',24);bm=setmisc('Brother',39)
# Original approved actor neutral local rotations.
for o in JB.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
B.rotation_mode='QUATERNION';B.rotation_quaternion=Q((1,0,0),0);B.location=(0,0,0)
b.context.view_layer.update()
if MODE=='inspect':
 print('SON local',toL(A.location),'world',A.location,'q',A.matrix_world.to_quaternion(),'pin local',toL(pin_now()),'shoe local',toL(shoe.location))
 print('SON shoulders/arms',[(k,toL(J[k].matrix_world.translation)) for k in ('Left Arm','Right Arm')])
 print('BROTHER scale',B.scale,'neutral centers',[(k,list(JB[k].location)) for k in JB])
 for k in ('Left Leg','Left Arm','Head'):
  o=b.data.objects['Brother | '+k];inv=B.matrix_world.inverted(); vv=[inv@(o.matrix_world@v.co) for v in o.data.vertices]
  print('BROTHER local bounds',k,[(min(v[i] for v in vv),max(v[i] for v in vv)) for i in range(3)])
 print('stage meshes',[(x.name,list(toL(x.matrix_world.translation)),list(x.dimensions)) for x in home.children_recursive if x.type=='MESH' and ('wall' in x.name.lower() or 'floor' in x.name.lower() or 'ceiling' in x.name.lower())])
 sys.exit()
# Red closed door on newly revealed section of the permanent opposite wall.
# Door slab is clear of wall volume (closed-front trim), not a raster image.
H=pivot.matrix_world.copy()
def box(name,loc,dim,col,r=.012):
 o=st.part(home,toW(loc),dim,col,r,name=name);o.rotation_euler.z=H.to_quaternion().to_euler().z;return o
# Build new side entry return perpendicular to the staircase landing,
# actual framed red door at right on this physical camera angle.
ground_l=toL(V((0,0,-.005))).z
door_x=4.75;door_y=1.64
# Map panel coordinates (p along local Y, n into negative local X)
# to a proper side wall facing the interior.
def entrybox(name,loc,dim,col,r=.012):
 xx,yy,zz=loc
 o=st.part(home,toW((-yy,xx,zz)),dim,col,r,name=name);o.rotation_euler.z=H.to_quaternion().to_euler().z+math.pi/2;return o
entrybox('SL05 side entry wall lower section',(1.46,door_y+.23,ground_l+4.75),(3.44,.20,9.5),'f3ecd7')
entrybox('SL05 side entry wall upper section',(7.74,door_y+.23,ground_l+4.75),(2.94,.20,9.5),'f3ecd7')
entrybox('SL05 side entry wall header',(door_x,door_y+.23,ground_l+7.86),(3.12,.20,3.28),'f3ecd7')
wood=b.data.materials.get('Authored red painted wood')
door=entrybox('Self-built entry red timber door',(door_x,door_y,ground_l+3.05),(2.72,.20,6.1),wood)
door.data=door.data.copy()
uv=door.data.uv_layers.active or door.data.uv_layers.new()
for po in door.data.polygons:
 for il in po.loop_indices:
  x,y,z=door.data.vertices[door.data.loops[il].vertex_index].co
  uv.data[il].uv=((x/2.72+.5)*1.25,(z/6.1+.5)*1.3)
for sig in (-1,1):entrybox('Entry white jamb '+str(sig),(door_x+sig*1.47,door_y-.06,ground_l+3.13),(.19,.28,6.26),'fff8ea')
entrybox('Entry white lintel',(door_x,door_y-.06,ground_l+6.21),(3.12,.27,.21),'fff8ea')
entrybox('Entry timber threshold',(door_x,door_y-.12,ground_l+.023),(2.96,.29,.046),'8d4d29')
entrybox('Entrance handle backplate',(door_x+1.01,door_y-.132,ground_l+2.90),(.105,.064,.25),'b8b5a8')
entrybox('Entrance handle lever',(door_x+.91,door_y-.19,ground_l+2.94),(.25,.10,.079),'c6c2b3')
# Brother approaches the real actual Son shoe. A single planted heel line
# supports the backward pose; no pose-specific rig or scale changes.
sc=B.scale.x
heel=V((0,.5,-3))
B0=V((3.21,5.12,ground_l+3*sc))
yaw=rad(-15)
Bq=H.to_quaternion()@Q((0,0,1),yaw)
heel_world=toW(B0)+Bq@(heel*sc)
mom_cut_prior=list(P.location);ml=toL(P.location);P.location=toW((8.40,3.80,ml.z));b.context.view_layer.update()
# Arm center ends in identical native shoulder-local length. Use shoulder
# local quaternion aiming at the same actual prop, not a new object or proxy.
armvec_parent=V((-.5,0,-1.43))
def reach(side,point,roll):
 o=JB[side+' Arm'];base=V((-.5 if side=='Left' else .5,0,-1.43))
 aim=B.matrix_world.to_quaternion().inverted()@(V(point)-o.matrix_world.translation)
 o.rotation_mode='QUATERNION';o.rotation_quaternion=Q(aim.normalized(),rad(roll))@base.rotation_difference(aim)
def pose5(f):
 A.matrix_basis=base_root
 for k,o in J.items():o.matrix_basis=base_joints[k]
 shoe.matrix_world=base_sole
 sm[0].image=sm[1];bm[0].image=bm[1]
 p['look'](272)
 for o in p['puffs']:o.hide_render=True;o.hide_viewport=True
 t=e(f,305,317)*(1-e(f,332,342))
 q=Bq@Q((1,0,0),rad(-31*t))
 B.rotation_mode='QUATERNION';B.rotation_quaternion=q
 # Original leg pivots counterrotate as the torso exaggerates recoil.
 # One planted heel retains its position; upper body no longer swings a
 # full rigid-body length into furniture. Legs remain genuine stock parts.
 counter=Q((1,0,0),rad(20*t))
 legref=V((0,0,-1))+counter@V((0,.5,-2))
 B.location=heel_world-q@(legref*sc)
 for o in JB.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
 # head leads just before failed pull and looks toward shoe.
 for k in ('Left Leg','Right Leg'):JB[k].rotation_quaternion=counter
 JB['Head'].rotation_quaternion=Q((1,0,0),rad(7-3*t))@Q((0,0,1),rad(-5))
 b.context.view_layer.update()
 lo=min((b.data.objects['Brother | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Brother | '+k].data.vertices);B.location.z+=-.005-lo
 b.context.view_layer.update()
 target=shoe.matrix_world@V((.20,0,.12))
 reach('Left',target+H.to_quaternion()@V((-.45,.65,-.22)),25)
 reach('Right',target+H.to_quaternion()@V((.78,.62,-1.05)),-8)
 b.context.view_layer.update()
 # heel true transformed corner/topology, ground at original floor.
def camera5(f):
 # Locked source angle: behind Brother to show dog-print back. Son remains
 # fully readable left in frame, unaltered size. Subtle stable camera.
 eye=toW((7.20,6.97,3.28))
 aim=toW((2.95,4.18,1.58))
 t=e(f,305,317)*(1-e(f,332,342))
 setcam(eye,aim,17.7-1.8*t)
 b.context.view_layer.update()
 cam.data.shift_x=.030*t
 b.context.view_layer.update()
def meta(f):
 head=B.matrix_world.to_quaternion()
 legs=[b.data.objects['Brother | '+k] for k in ('Left Leg','Right Leg')]
 minz=min((o.matrix_world@v.co).z for o in legs for v in o.data.vertices)
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',active_misc=[24,59,39],prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=(shoe.matrix_world.translation-base_sole.translation).length,first_prop_quaternion_delta_rad=shoe.matrix_world.to_quaternion().rotation_difference(base_sole.to_quaternion()).angle,root_max_matrix_delta=dm(A.matrix_world,base_root_world),heel_contact_horizontal_delta=((B.matrix_world@(V((0,0,-1))+Q((1,0,0),rad(20*e(f,305,317)*(1-e(f,332,342))))@V((0,.5,-2)))-heel_world).xy).length,min_brother_ground_z=minz,brother_root=list(B.location),brother_lean=31*e(f,305,317)*(1-e(f,332,342)),screen_son=land(J['Head'].matrix_world@V((0,-.54,.48))),screen_brother=land(JB['Head'].matrix_world@V((0,0,.45))),screen_prop=land(shoe.location),screen_door=land(door.matrix_world.translation))
if __name__=='__main__':
 ff=list(range(272,343)) if MODE=='motion' else FARGS or [272,305,317,331,342]
 rr=[]
 for f in ff:
  pose5(f);camera5(f);rr.append(meta(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==317 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL05_F317_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr,immutable_brother_signature=expected['signature'],approved_cast_sha=approved['sha256']),indent=2))
