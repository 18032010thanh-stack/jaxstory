"""Faithful V1 two-shot clarification: the existing house-key ring shows its rental tag and tenant receipt; no new cut."""
import pathlib,os,math,bpy as b
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
here=pathlib.Path(__file__).resolve().parent
exec((here/'lease_fix.py').read_text().split("white='F6ECCC'")[0],globals())
# No V2 staging is used. Only the transient exact-cast photo function above is reused.
key=b.data.objects['Keys / ring root'];arm=b.data.objects['Son Left Arm'];H=b.data.objects['Son | Head'];start,end=1127,1183
root=new_em('House-shaped manager key tag',None);hold=root.constraints.new('COPY_LOCATION');hold.target=key;hold.owner_space='WORLD';hold.target_space='WORLD'
# Geometry in the hanging front plane (Y up, Z toward the person receiving the card).
def shape(n,coordinates,dep,col,par=None):
 me=b.data.meshes.new(n);me.from_pydata([(x,y,0) for x,y in coordinates],[],[tuple(range(len(coordinates)))]);me.update();q=b.data.objects.new(n,me);s.collection.objects.link(q);q.parent=par or root;q.location.z=dep;q.data.materials.append(mat(col) if isinstance(col,str) else col);return q
def rect(n,x,y,z,w,h,col,par=None):return shape(n,[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],z,col,par)
def disk(n,x,y,z,r,col,par=None):return shape(n,[(x+r*math.cos(j*math.tau/32),y+r*math.sin(j*math.tau/32))for j in range(32)],z,col,par)
def text(n,st,x,y,z,size,col,par=None):
 d=b.data.curves.new(n,'FONT');d.body=st;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.space_character=1.0;d.materials.append(mat(col));o=b.data.objects.new(n,d);s.collection.objects.link(o);o.parent=par or root;o.location=x,y,z;return o
dark='24444C';mint='79B7AE';paper='FAEDD2';red='AD4B43';gold='E8AE43'
coords=[(-.57,-.64),(-.57,-.35),(-.72,-.35),(-.02,.02),(.72,-.35),(.57,-.35),(.57,-.64)]
shape('Actual teal apartment-shaped fob',coords,.035,dark)
shape('Laminated house front',[(x*.93,y*.93-.012) for x,y in coords],.045,mint)
# A printed open door and tiny illuminated window confirm the silhouette is a home.
rect('House door',-.35,-.43,.054,.15,.28,dark);disk('Door knob',-.31,-.43,.058,.014,paper);rect('Window square',.37,-.40,.055,.20,.13,dark)
rect('Window divider',.37,-.4,.059,.018,.13,mint);rect('Window sash',.37,-.40,.059,.20,.012,mint)
text('Rental office type','RENT',.018,-.369,.068,.177,dark)
disk('Metal button',0,-.095,.058,.051,'997946');disk('Tag punch',0,-.095,.061,.027,dark)
fold=new_em('Detachable rent coupon hinge',root,(0,-.555,.06))
rect('Monthly rent slip',0,-.35,.004,1.12,.70,paper,fold);rect('Red invoice tab',0,-.083,.010,1.11,.14,red,fold);text('Invoice is due','RENT DUE',.12,-.079,.017,.119,paper,fold)
m=b.data.materials.new('Printed tenant on private key slip');m.use_nodes=True;nt=m.node_tree;em=nt.nodes.new('ShaderNodeEmission');img=nt.nodes.new('ShaderNodeTexImage');img.image=im;nt.links.new(img.outputs['Color'],em.inputs['Color']);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
rect('Actual tenant photo border',-.31,-.379,.014,.40,.437,dark,fold);pic=rect('Actual tenant photo ink',-.31,-.379,.020,.375,.417,m,fold);uv=pic.data.uv_layers.new(name='photo')
for k,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[k].uv=co
for j in range(3):
 x=.003+j*.176;disk('Monthly coin',x,-.385,.03,.088,dark,fold);disk('Monthly coin ink',x,-.385,.034,.073,gold,fold);text('Coin charge','$',x,-.386,.04,.112,dark,fold)
rect('Payment line',.18,-.546,.02,.455,.018,dark,fold);text('Printed stamp','DUE',.19,-.635,.026,.113,red,fold)
# Reuse the exact original source-form keys after grasp. Change only the already animated native shoulder during the spoken payment beat.
orig={}
for i in range(start-1,end+2):s.frame_set(i+1);orig[i]=arm.rotation_euler.x
kn=[(1127,0),(1131,.30),(1138,.93),(1145,1),(1173,1),(1178,.66),(1183,0)]
def env(i,pts):
 if i<=pts[0][0]:return pts[0][1]
 for (a,x),(z,y) in zip(pts,pts[1:]):
  if i<=z:
   t=(i-a)/(z-a);t=t*t*(3-2*t);return x+(y-x)*t
 return pts[-1][1]
for i in range(start-1,end+2):
 s.frame_set(i+1);sw=env(i,kn) if start<=i<=end else 0;arm.rotation_euler.x=orig[i]*(1-sw)+math.radians(-90)*sw;arm.keyframe_insert('rotation_euler',index=0,frame=i+1)
for fcu in arm.animation_data.action.fcurves:
 if fcu.data_path=='rotation_euler' and fcu.array_index==0:
  for k in fcu.keyframe_points:
   if start<=k.co.x<=end+2:k.interpolation='LINEAR'
# A real, short brass keeper connects the existing key ring to the house tag, placing its printed face in front of the native palm instead of inside the hand.
raws=list(root.children);holder=new_em('Printed fob on short brass keeper',root,(-.10,-.08,.43))
for child in raws:child.parent=holder
curve=b.data.curves.new('Short flat key lanyard','CURVE');curve.dimensions='3D';curve.resolution_u=1;curve.bevel_depth=.038;curve.bevel_resolution=2;sp=curve.splines.new('POLY');sp.points.add(3)
for pt,vv in zip(sp.points,[(.04,.025,.015),(-.055,-.018,.19),(-.07,-.09,.33),(-.10,-.13,.47)]):pt.co=(*vv,1)
strap=b.data.objects.new('Brass label connector',curve);s.collection.objects.link(strap);strap.parent=root;strap.data.materials.append(mat('B89649'))
oldtag=b.data.objects['Mint house-key fob']
for obj,blank in [(oldtag,False)]+[(q,True) for q in root.children_recursive if q.type!='EMPTY']:
 for fr,isfix in ((1,False),(start+1,True),(end+2,False)):
  val=(not isfix) if blank else isfix;obj.hide_render=val;obj.keyframe_insert('hide_render',frame=fr);obj.hide_viewport=val;obj.keyframe_insert('hide_viewport',frame=fr)
for i in range(start,end+1,2):
 s.frame_set(i+1);sw=env(i,kn);theta=math.radians(-6+8*math.sin(.095*(i-start)));normal=V((math.sin(theta),math.cos(theta),.06)).normalized();up=V((0,0,1));right=up.cross(normal).normalized();up=normal.cross(right).normalized()
 rot=Matrix([right,up,normal]).transposed().to_euler();root.rotation_euler=rot;root.keyframe_insert('rotation_euler',frame=i+1)
 # Coupon unfolds down only after rising above the coffee table, and tucks up again as the hand lowers.
 fold.rotation_euler.x=math.radians(-154*(1-sw));fold.keyframe_insert('rotation_euler',frame=i+1)
 holder.rotation_euler.x=math.radians(-78*(1-sw));holder.keyframe_insert('rotation_euler',frame=i+1)
oldcam=next(m.camera for m in s.timeline_markers if m.frame==start+1);dc=b.data.cameras.new('V1 husband and toll of the keys');dc.sensor_fit='VERTICAL';dc.sensor_height=32;dc.clip_start=.055;dc.clip_end=140;cam=b.data.objects.new('V1 same cut husband and rental key tag',dc);s.collection.objects.link(cam)
next(m for m in s.timeline_markers if m.frame==start+1).camera=cam
# Keep the original lead-facing axis, but place the lens between the financial statement and the two foreground actors, not inside a hand. Verify all marks on evaluated geometry.
cands=[V((x,y,z)) for x in (.55,.95,1.35,1.75,2.15,.15,-.35) for y in (3.20,3.72,4.28,4.9,2.70) for z in (4.10,4.45,4.75,3.75,5.08)]
scores=[0.]*len(cands);fam={root,*root.children_recursive};hfamily={H,b.data.objects['Son Head']}
for ii in (1139,1146,1157,1166,1172):
 s.frame_set(ii+1);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get();mat4=holder.matrix_world;fm=fold.matrix_world;mh=H.matrix_world
 targetlist=[(mh@V((-.21,-.36,.06)),'head'),(mh@V((.21,-.36,0)),'head'),(mat4@V((0,-.37,.07)),'tag'),(mat4@V((-.35,-.42,.07)),'tag'),(fm@V((-.30,-.37,.035)),'tag'),(fm@V((.19,-.38,.055)),'tag'),(fm@V((.13,-.09,.04)),'tag')]
 for j,origin in enumerate(cands):
  for target,typ in targetlist:
   vec=target-origin;hit=s.ray_cast(deps,origin,vec.normalized(),distance=vec.length+.25)
   if hit[0] and ((typ=='head' and (hit[4] in hfamily or 'Son | Head' in hit[4].name)) or (typ=='tag' and hit[4] in fam)):scores[j]+=1
j=max(range(len(cands)),key=lambda j:scores[j]-.12*abs(cands[j].x-1.15)-.08*abs(cands[j].y-3.7)-.09*abs(cands[j].z-4.15));station=cands[j];print('TAG station',tuple(station),'score',scores[j],'/35',flush=True)
for i in sorted({start,end,*range(start,end+1,2)}):
 s.frame_set(i+1);b.context.view_layer.update();h=H.matrix_world.translation.copy();k=key.matrix_world.translation.copy();card=k+V((0,.035,-.58));e=station.copy();e.y-=.06*(i-start)/(end-start)
 aim=h*.48+card*.52;cam.location=e;point(cam,aim);cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1)
 # Fit both full face and the unfolded secondary prop without cutting to a paper insert like V2.
 dc.shift_y=-.035;dc.lens=46;b.context.view_layer.update()
 marks=[h+V((.55,0,.5)),h+V((-.55,0,.43)),h+V((0,0,-.42))]
 for x,y in ((-.70,-.37),(.70,-.37),(-.55,-1.18),(.55,-1.18),(0,.08)):marks.append(holder.matrix_world@V((x,y,.04)))
 pix=[world_to_camera_view(s,cam,t) for t in marks];fac=min([.455/max(abs(q.x-.5),.005) for q in pix]+[.437/max(abs(q.y-.5),.005) for q in pix]);dc.lens=46*fac;dc.keyframe_insert('lens',frame=i+1)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out/'WIFE_V1.blend'),compress=True,check_existing=False);print('RENTAL_TAG_RETAKE_BUILT 1127 1183',flush=True)
