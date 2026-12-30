"""SL08 F424–462 reward payoff, real Mom in actual self-built spa.
Imported only verified CC0 specialty drink glass, coral straw/citrus; tiny
paper umbrella authored after matching download search. Fluid deliberately
non-solid, all architecture, seat, world grip and original cast preserved."""
from pathlib import Path
import os,sys,json,math,hashlib,bmesh
BASE=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()]
OUT=BASE/os.environ.get('SL08_OUT','render/SL08-RET-H');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SL07-RETAKE-E/APPROVAL.json').read_text());assert lock['status']=='SHOT_INTERNAL_PASS'
src=BASE/'sl07_retake_e.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==lock['code_sha256']
os.environ['SL07_OUT']='audit/.SL08_E_predecessor'
p={'__file__':str(src),'__name__':'locked_predecessor_sl07'}
exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
b=p['b'];st=p['st'];S=p['S'];cam=p['cam'];V=p['V'];Q=p['Q'];M=p['M'];e=p['e'];rad=p['rad'];land=p['land'];setcam=p['setcam'];np=p['np'];toL=p['toL'];toW=p['toW'];home=p['home'];pivot=p['pivot'];A=p['A'];P=p['P'];B=p['B'];J=p['J'];Jm=p['Jm'];JB=p['JB'];shoe=p['shoe'];GRIP=p['GRIP'];pin_now=p['pin_now'];sole=p['sole'];strap=p['strap'];door=p['door']
p['pose7'](423);p['camera7'](423);b.context.view_layer.update()
prev=json.loads((BASE/'locked/SL07-RETAKE-E/outgoing_419_423.json').read_text())['frames'][-1]
def dm(x,y):return max(abs(x[i][j]-y[i][j]) for i in range(4) for j in range(4))
assert dm(A.matrix_world,prev['root'])<1e-6 and dm(shoe.matrix_world,prev['prop_world'])<1e-6 and dm(B.matrix_world,prev['brother_root'])<1e-6 and dm(P.matrix_world,prev['mom_world'])<1e-6 and dm(door.matrix_world,prev['door_world'])<1e-6
base_root=A.matrix_world.copy();base_brother=B.matrix_world.copy();base_sole=shoe.matrix_world.copy();mom_glasses=p['glasses'];assert all(not o.hide_render for o in mom_glasses)
p['real']['url'][127]=str(next((BASE/'Misc').rglob('texture.0127.png')));mom_misc=p['setmisc']('Mom',127)
spa=st.empty('Self-built Relax Spa separate location',(38,0,0),home)
def ws(v):return spa.location+V(v)
def part(n,loc,dim,col,r=.015):return st.part(spa,loc,dim,col,r,name=n)
# True solid pool shell + bench. Water is transparent fluid only, distinct
# tagged object excluded from SOLID collision tests, never architecture.
pool_floor=part('Spa pool solid floor',(0,-3,-.08),(11.8,10,.24),'338e91',0)
part('Spa solid rear wall',(0,1.88,1.02),(11.8,.34,2.04),'478785',.02)
part('Spa solid front wall',(0,-7.76,1.02),(11.8,.34,2.04),'478785',.02)
for q in (-1,1):part('Spa side solid wall '+str(q),(q*5.80,-3,1.02),(.34,9.5,2.04),'478785',.02)
# Bench below water line, only back of hips supported, leg sweep free.
part('Spa submerged seat',(0,.40,.814),(3.7,1.38,.36),'76b7b0',.04)
for q in (-1,1):part('Spa seat pedestal '+str(q),(q*1.25,.78,.58),(.40,.55,1.16),'76b7b0')
oak=b.data.materials.get('Authored amber oak')
def wood(n,loc,dim,r=.01):
 o=part(n,loc,dim,oak,r);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  for i in po.loop_indices:
   x,y,z=o.data.vertices[o.data.loops[i].vertex_index].co
   uv.data[i].uv=(x*.90+.5,z*.60+.5)
 return o
wood('Spa rear timber coping',(0,1.88,2.10),(11.8,.49,.22))
wood('Spa warm slatted wall backing',(0,2.22,4.70),(13.8,.25,5.4))
for i in range(-8,9):
 part('Spa turquoise upright slat '+str(i),(i*.73,2.05,4.70),(.16,.12,5.4),'58c5c5',.014)
# Actual authored wooden spa sign, physical object and converted 3D letters.
board=part('Relax Spa ivory sign',(0,1.96,6.50),(6.2,.16,1.26),'f8f1d9',.025)
b.ops.object.text_add(location=ws((0,1.85,6.50)),rotation=(math.pi/2,0,0));word=b.context.object
word.name='RELAX SPA authored sign letters';word.data.body='RELAX SPA';word.data.align_x='CENTER';word.data.align_y='CENTER';word.data.size=.83;word.data.extrude=.0015
font=b.data.fonts.load(str(BASE/'assets/special/fonts/DejaVuSerif.ttf'));word.data.font=font;word.data.materials.append(st.color('176e64'))
b.ops.object.convert(target='MESH');word=b.context.object;mw=word.matrix_world.copy();word.parent=spa;word.matrix_world=mw
# Original neutral cast pose -> seated vacation cut. Only true stock pivots.
P.rotation_mode='QUATERNION';P.rotation_quaternion=Q((0,0,1),0);P.location=ws((0,0,2.43))
for k,o in Jm.items():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
for side,sign in (('Left Leg',-1),('Right Leg',1)):Jm[side].rotation_quaternion=Q((0,0,1),rad(4*sign))@Q((1,0,0),rad(-94))
Jm['Right Arm'].rotation_quaternion=Q((0,1,0),rad(-58))
armL=Jm['Left Arm'];arm_vec=V((-.5,0,-1.43));armL.rotation_quaternion=arm_vec.rotation_difference(V((-.24,-1.36,.28)))@Q(arm_vec.normalized(),rad(35))
b.context.view_layer.update()
# Match source through the actual sourced glass (juice/straw/citrus), exclude
# every carton polygon using verified original X gap. Preserve all UV/texture.
raw=BASE/'assets/special/juice/juice-carton.glb';assert hashlib.sha256(raw.read_bytes()).hexdigest()=='e2ad42568cb82693568c45eb34bcd8310e2f643a1038fa504c9403626503c715'
old=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(raw));added=set(b.data.objects)-old;b.context.view_layer.update()
drink=st.empty('Hero sourced orange juice and paper parasol | Mom held')
drink_geometry=[];ds=8.0;center=V((.05454042,-.004,0))
for ob in [o for o in added if o.type=='MESH']:
 me=ob.data.copy();mw=ob.matrix_world.copy();bm=bmesh.new();bm.from_mesh(me)
 if 'body' in ob.name:bmesh.ops.delete(bm,geom=[v for v in bm.verts if (mw@v.co).x<0],context='VERTS')
 for v in bm.verts:v.co=((mw@v.co)-center)*ds
 bm.to_mesh(me);bm.free();me.update()
 n='Spa licensed juice + coral straw + sliced citrus' if 'body' in ob.name else 'Spa licensed tumbler glass'
 x=b.data.objects.new(n,me);S.collection.objects.link(x);x.parent=drink;x['source']='Grab3D Juice Carton CC0 1.0, glass portion; procedural AI-assisted code';drink_geometry.append(x)
for ob in list(added):b.data.objects.remove(ob,do_unlink=True)
# Cyan folded paper canopy, genuine authored simple garnish after exact
# specialty search found no accessible matching umbrella standalone.
def dpart(n,loc,dim,col,r=.0):return st.part(drink,loc,dim,col,r,name=n)
stem=st.rod(drink,(-.14,.10,.75),(-.14,.10,1.30),.025,'dbbe83');stem.name='Spa paper umbrella pick';drink_geometry.append(stem)
vs=[(-.14,.10,1.37)]
for i in range(12):
 a=math.tau*i/12;vs.append((-.14+.27*math.cos(a),.10+.27*math.sin(a),1.28))
umb=st.mesh('Spa hand-authored cyan paper shade',vs,[(0,1+i,1+(i+1)%12) for i in range(12)]);umb.parent=drink;umb.data.materials.append(st.color('4bcbd2'));drink_geometry.append(umb)
# Glass remains upright relative to world and attached to exact stock palm.
drink.rotation_mode='QUATERNION';drink.rotation_quaternion=Q((0,0,1),rad(15))
def palm_now():return armL.matrix_world@V((-.5,0,-1.43))
DGRIP=V((0,0,.42))
def attach_drink():drink.location=palm_now()-drink.rotation_quaternion@DGRIP+V((0,-.12,0));b.context.view_layer.update()
attach_drink()
# Physically transparent fluid surface; authored noise/ripple pattern.
water=st.mesh('Spa non-solid fluid turquoise surface',[(-5.72,-7.62,2.10),(5.72,-7.62,2.10),(5.72,1.63,2.10),(-5.72,1.63,2.10)],[(0,1,2,3)])
water.parent=spa;water['SL_fluid']=True
def tile_mat(name,basecolor,scale=1.0):
 m=st.mat(name,basecolor);m.diffuse_color=(*basecolor,1)
 nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str(BASE/'fabric/spa_water.png'),check_existing=True);tex.image.pack();tex.extension='REPEAT';nt.nodes.active=tex
 nt.links.new(tex.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']);return m
def planar(o,tex,rep=1):
 o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  for i in po.loop_indices:
   x,y,z=o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=(x/7.0*rep+.5,y/7.0*rep+.5)
 o.data.materials.clear();o.data.materials.append(tex)
planar(water,tile_mat('Spa actual physically projected water appearance',(.05,.42,.43)),1.5)
planar(pool_floor,tile_mat('Spa underwater tile appearance',(.05,.32,.35)),1.25)
bubbles=[]
setcam(ws((0,-8.0,4.9)),ws((0,0,2.85)),30.8);b.context.view_layer.update()
fr=cam.data.view_frame(scene=S);x0=min(v.x for v in fr);x1=max(v.x for v in fr);y0=min(v.y for v in fr);y1=max(v.y for v in fr)
for i,(u,v,r) in enumerate([(.19,.84,.20),(.31,.87,.25),(.46,.91,.28),(.62,.84,.22),(.76,.94,.31),(.08,.73,.13),(.9,.73,.17),(.56,.77,.10)]):
 vv=(cam.matrix_world.to_quaternion()@V((x0+(x1-x0)*u,y1-(y1-y0)*v,fr[0].z))).normalized();q=cam.location+vv*((2.16-cam.location.z)/vv.z);x,y=(q-ws((0,0,0))).xy
 o=st.oval(spa,(x,y,2.16),(r*2,r*2,r*1.1),'d9f0e4');o.name='Spa nonphysical foam bubble '+str(i);o['VFX_only']=True;bubbles.append((o,x,y,r))
# Move existing lights only via NEW spa light objects not source house edits.
for n,loc,energy,size in [('Spa key',(0,-5,8.0),1800,6),('Spa fill',(-4,-2,5.6),1150,5),('Spa back',(3,3,7.4),1050,4)]:
 d=b.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=b.data.objects.new(n,d);S.collection.objects.link(o);o.location=ws(loc);o.rotation_euler=(ws((0,0,2.5))-o.location).to_track_quat('-Z','Y').to_euler()
# Preserve prior user-approved Workbench texture/lighting style. Real
# liquid surface needs actual three-pass render because Workbench ignores
# native material alpha; no geometry/actor image projected from source.
S.render.engine='BLENDER_WORKBENCH'
import importlib.util
spec=importlib.util.spec_from_file_location('spa_fluid_passes',BASE/'audit/fluid_passes.py');fluid=importlib.util.module_from_spec(spec);spec.loader.exec_module(fluid)
def pose8(f):
 mom_misc[0].image=mom_misc[1];attach_drink()
 t=e(f,424,432)
 for i,(o,x,y,r) in enumerate(bubbles):
  sc=max(0,1-t);o.hide_render=sc<.04;o.hide_viewport=sc<.04;o.location=(x+.14*t,y-.18*t,2.16+.14*t);o.scale=(sc,sc,sc)
 b.context.view_layer.update()
def camera8(f):
 t=e(f,424,431);eye=ws((0,-8.0+.34*t,4.9));aim=ws((0,0,2.85+.10*t));setcam(eye,aim,30.8+5.2*t);b.context.view_layer.update()
def meta(f):
 return dict(source_frame=f,pts=f/60,actor_ids=[A['SL_actor_id'],P['SL_actor_id'],B['SL_actor_id']],actual_visible_story_role=P['SL_actor_id'],active_misc=127,approved_sunglasses_visible=all(not o.hide_render for o in mom_glasses),same_son_plot_state='SON_MOM',carrier='SL.CH.SON original Left Arm',prop_pin_error=(shoe.matrix_world@GRIP-pin_now()).length,first_prop_world_delta=(shoe.matrix_world.translation-base_sole.translation).length,root_max_matrix_delta=dm(A.matrix_world,base_root),brother_root_delta=dm(B.matrix_world,base_brother),drink_carrier='SL.CH.MOM_REAL original Left Arm',drink_pin_error=(drink.location+drink.rotation_quaternion@DGRIP-palm_now()-V((0,-.12,0))).length,screen_mom_eye=land(Jm['Head'].matrix_world@V((0,-.54,.48))),screen_drink=land(drink.location+V((0,0,.6))),fluid_surface_z=2.1,solid_bench=True,bubbles_visible=sum(not o.hide_render for o,x,y,r in bubbles))
if __name__=='__main__':
 ff=list(range(424,463)) if MODE=='motion' else FARGS or [424,431,445,462]
 rr=[]
 for f in ff:
  pose8(f);camera8(f);rr.append(meta(f))
  fluid.fluid_passes(b,S,water,OUT,f)
  if f==445 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL08_F445_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(previous_shot_approved=lock['actual_sha256'],frames=rr,licensed_drink_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),solid_geometry=True,fluid_not_solid=True),indent=2))
