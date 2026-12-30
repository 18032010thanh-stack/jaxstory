"""Private S07 fantasy classroom, native F2017-2067; exact approved cast E.
No source images, footage or soundtrack in scene. All furniture authored."""
import bpy as b, json,sys,math,hashlib,os
from pathlib import Path
import numpy as np
from mathutils import Vector as V,Quaternion as Q,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[2];D=Path(os.environ['DAD_S07_HELPER_OUTPUT']).resolve();D.mkdir(parents=True,exist_ok=True);(D/'proof').mkdir(exist_ok=True);(D/'native').mkdir(exist_ok=True)
sys.path[:0]=[str(P/'scripts'),str(Path(os.environ['DAD_CANONICAL_REPO'])/'scripts')]
from guard import mesh_identity,world_polygon,bbox
from s05_cached_guard import RigidNativeGuard
from exact_exr import exact_exr
import stage as st
ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=ARG[0] if ARG else 'preview'
REG=json.loads((P/'cast/registry.json').read_text())
CAST=Path(os.environ['DAD_AUTHORIZED_CAST_PACK']).resolve()
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert SHA(CAST)==REG['pack_sha256']
b.ops.wm.open_mainfile(filepath=str(CAST),use_scripts=False)
S=b.context.scene;R=b.data.objects['Classroom Teacher'];ID=R['story_role_id'];assert ID=='PD_CLASSROOM_WOMAN';reg=REG['identities'][ID]
keep={R,*R.children_recursive};parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']
for o in list(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for o in keep:
 o.hide_render=False;o.hide_viewport=False
 if o.animation_data:o.animation_data_clear()
J={n:b.data.objects[R.name+' '+n] for n in parts};M={n:b.data.objects[R.name+' | '+n] for n in parts}
assert mesh_identity(R,[(J[n],M[n]) for n in parts])==reg['rig_sha256']
assert list(R.scale)==reg['scale_fixed']
# Workbench profile copied from independently passed S06 court.
camera_data=b.data.cameras.new('S07 classroom real camera');cam=b.data.objects.new('S07 classroom real camera',camera_data);S.collection.objects.link(cam);S.camera=cam
S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100;S.render.fps=60;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=4
S.display.render_aa='FXAA';sh=S.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=0.;sh.curvature_valley_factor=0.;sh.cavity_ridge_factor=.18;sh.cavity_valley_factor=.27;sh.show_specular_highlight=False;sh.show_object_outline=False;sh.background_type='WORLD';S.world.color=(.145,.505,.665)
S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0.;S.view_settings.gamma=1.
S.camera.data.type='PERSP';cam.data.sensor_fit='AUTO';cam.data.sensor_width=36.;cam.data.sensor_height=24.;cam.data.clip_start=.10;cam.data.clip_end=150.;cam.rotation_mode='QUATERNION'
S.frame_start=1;S.frame_end=51;S.timeline_markers.clear();S.timeline_markers.new('Global 2017 fantasy start',frame=1);S.timeline_markers.new('Global 2035 genuine face cue',frame=19);S.timeline_markers.new('Global 2042 paper release',frame=26);S.timeline_markers.new('Global 2047 hand emphasis',frame=31)
st.S=S;st.C=S.collection;st.cam=cam;st.cache={};st.mc={}
b.context.preferences.filepaths.save_version=0
stage=st.empty('S07 self-built classroom world')
solids=[];furniture=[]
def box(name,loc,dim,mat,bev=0.,solid=True,parent=stage):
 o=st.part(parent,loc,dim,mat,bev,name=name)
 if solid:solids.append(o)
 return o
def authored_texture(file,name,base):
 ma=st.mat(name,base);nd=ma.node_tree.nodes.new('ShaderNodeTexImage');nd.image=b.data.images.load(str(file),check_existing=True);nd.image.pack();nd.image.filepath='//'+file.name;nd.extension='REPEAT';ma.node_tree.nodes.active=nd
 ma.node_tree.links.new(nd.outputs['Color'],ma.node_tree.nodes['Principled BSDF'].inputs['Base Color']);return ma
def texbox(name,loc,dim,ma,repeat=(1,1),bev=0.,solid=True,parent=stage):
 o=box(name,loc,dim,ma,bev,solid,parent);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for face in o.data.polygons:
  n=max(range(3),key=lambda j:abs(face.normal[j]));i,j=(0,1) if n==2 else ((0,2) if n==1 else (1,2))
  for index in face.loop_indices:
   co=o.data.vertices[o.data.loops[index].vertex_index].co;uv.data[index].uv=(co[i]/repeat[0]+.5,co[j]/repeat[1]+.5)
 return o
# Procedural original wood tones, not reference pixels.
texdir=D/'scratch';texdir.mkdir(exist_ok=True)
rng=np.random.default_rng(8701)
from PIL import ImageFilter
N=512;x=np.linspace(0,1,N);y=np.linspace(0,1,N)
noise=rng.normal(0,1,(N,N));lines=rng.normal(0,1,N)
k=np.hanning(31);k/=k.sum();grain=np.convolve(lines,k,'same');grain=grain/(grain.std()+1e-6)
coarse=np.sin(np.arange(N)*.18)+.38*np.sin(np.arange(N)*.56)+.13*grain
f=np.clip((.60*coarse[:,None]+.22*noise+.18*np.sin(22*np.pi*y[:,None]+2*np.sin(4*np.pi*x[None,:])))*5,-17,17)
base=np.array([169.,145.,110.]);arr=np.clip(base[None,None,:]+f[:,:,None]*np.array([1.,.95,.75]),0,255).astype('uint8');Image.fromarray(arr).save(texdir/'classroom_wood.png')
wood=authored_texture(texdir/'classroom_wood.png','Authored fine beige classroom desk oak',(.5,.38,.23))
floorTex=authored_texture(P/'recipes/authored_current_materials/oak_floor.png','Previously authored warm classroom parquet',(.55,.34,.18))
floor=texbox('S07 actual solid oak flooring',(0,-1,-.11),(15,14,.22),floorTex,(2.7,3.8),0.)
# Flush thin visual seams above actual floor, no false structural holes.
for i,x in enumerate(np.arange(-7.0,7.1,1.18)):
 box('S07 own floor seam long %02d'%i,(float(x),-1,.0008),(.012,13.8,.0016),'99612e',0.,False)
 for j,y in enumerate(np.arange(-7.4,5.9,2.0)+(.86*(i%2))):
  box('S07 own floor seam short %02d %02d'%(i,j),(float(x)+.59,float(y),.0008),(1.16,.012,.0016),'96612e',0.,False)
# Authored physical classroom architecture. Blue panes sit on actual window recess panel.
wallY=4.9;ceiling=8.4
box('S07 rear teal wall',(0,wallY,1.60),(15,.22,3.20),'15979a')
box('S07 rear pale mint wall',(0,wallY,(3.20+ceiling)/2),(15,.22,ceiling-3.20),'b4d2b9')
box('S07 rear clean white rail',(0,wallY-.144,3.20),(15,.16,.12),'f4f7e9',.025)
for sx in (-7.5,7.5):
 box('S07 side lower wall '+str(sx),(sx,-1,1.60),(.23,14,3.20),'15989a')
 box('S07 side upper wall '+str(sx),(sx,-1,5.80),(.23,14,5.20),'b4d2b9')
 box('S07 side white rail '+str(sx),(sx-math.copysign(.12,sx),-1,3.20),(.16,14,.12),'f4f7e9',.025)
box('S07 actual ceiling',(0,-1,ceiling),(15,14,.2),'f4f1e4')
# Original gradient sky panels made from authored procedural color, not source imagery.
sky=np.zeros((256,128,3),np.uint8)
for i in range(256):
 t=i/255;sky[i,:,:]=np.asarray([58+33*t,133+41*t,195+24*t],np.uint8)
Image.fromarray(sky).save(texdir/'classroom_window.png')
blue=authored_texture(texdir/'classroom_window.png','Authored imaginary blue daylight pane',(.16,.43,.75))
for i,x in enumerate((2.15,6.45,-2.15)):
 texbox('S07 real blue window pane '+str(i),(x,wallY-.135,5.64),(2.43,.025,3.29),blue,(2.4,3.25),0.)
 for off in (-1.27,1.27):box('S07 ivory window upright %d %.1f'%(i,off),(x+off,wallY-.19,5.64),(.13,.16,3.55),'e9f3e9',.01)
 for off in (-1.695,1.695):box('S07 ivory window crossrail %d %.1f'%(i,off),(x,wallY-.19,5.64+off),(2.67,.16,.13),'eaf3e9',.01)
 box('S07 broad actual sill '+str(i),(x,wallY-.35,3.90),(2.95,.46,.16),'edf4ea',.015)

# A true seated stock-R6 hip pose angled down/forward; shoe soles are planted
# on the actual floor and the chair's small padded support follows the true
# rigid thighs. No knee invented, no scale/mesh/pivot changes.
LEG_PITCH=-60.
R.location=(0,0,3.);R.rotation_mode='QUATERNION';R.rotation_quaternion=Q((1,0,0),0)
for ob in J.values():ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Q((1,0,0),0)
for n in ('Left Leg','Right Leg'):J[n].rotation_quaternion=Q((1,0,0),math.radians(LEG_PITCH))
b.context.view_layer.update()
foot_meshes={n:[M[n]]+[o for o in J[n].children_recursive if o.type=='MESH' and 'Fixed shoe outsole' in o.name] for n in ('Left Leg','Right Leg')}
foot_min=lambda n:min(v.z for o in foot_meshes[n] for v in world_polygon(o,b.context.evaluated_depsgraph_get())[0])
R.location.z+=.002-min(foot_min(n) for n in foot_meshes);ROOT_Z=R.location.z;b.context.view_layer.update()
p0=J['Left Leg'].matrix_world@V((0,.5,-.78));p1=J['Left Leg'].matrix_world@V((0,.5,-.02))
seat_y0=p0.y-.045;seat_y1=max(.53,p1.y+.13);m=(p1.z-p0.z)/(p1.y-p0.y)
top_y0=p0.z+(seat_y0-p0.y)*m-.002;top_y1=p0.z+(seat_y1-p0.y)*m-.002
seat_bottom=min(top_y0,top_y1)-.13;seatTop=(top_y0+top_y1)/2
sv=[(-1.08,seat_y0,seat_bottom),(1.08,seat_y0,seat_bottom),(1.08,seat_y1,seat_bottom),(-1.08,seat_y1,seat_bottom),(-1.08,seat_y0,top_y0),(1.08,seat_y0,top_y0),(1.08,seat_y1,top_y1),(-1.08,seat_y1,top_y1)]
sf=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
seat=st.mesh('S07 teacher true conforming thigh chair cushion',sv,sf);seat.parent=stage;seat.data.materials.append(st.color('d8ae6b'));solids.append(seat)
box('S07 actual chair back',(0,.78,top_y1+.65),(2.03,.16,1.28),'d5aa68',.025)
for i,x in enumerate((-.88,.88)):
 for j,y in enumerate((seat_y0+.075,seat_y1-.075)):box('S07 teacher chair planted leg %d %d'%(i,j),(x,y,seat_bottom/2),(.13,.13,seat_bottom),'273b4a',.015)
for x in (-.88,.88):box('S07 chair actual rear upright '+str(x),(x,.70,(seat_bottom+top_y1+1.18)/2),(.13,.12,top_y1+1.18-seat_bottom),'273b4a',.012)
def qrot(x,y=0,z=0):return Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
# The source sheet rests exactly under the actual left stock palm at release.
J['Left Arm'].rotation_quaternion=qrot(-90,0,42)
b.context.view_layer.update();pin_local=V((-.5,.5,-1.70));release_pin=J['Left Arm'].matrix_world@pin_local
paper_thick=.020;book_left_top=.060;deskTop=release_pin.z-paper_thick-.002-book_left_top
desk=texbox('S07 actual main wooden desk top',(-.60,-2.48,deskTop-.07),(3.10,2.94,.14),wood,(2.9,2.8),.012)
for i,x in enumerate((-2.0,.77)):
 for j,y in enumerate((-3.79,-2.38)):box('S07 own solid navy desk leg %d %d'%(i,j),(x,y,(deskTop-.14)/2),(.16,.16,deskTop-.14),'273d53',.014)
# Background generic desks and real chairs: no new characters.
def bgdesk(x,y,i,color):
 t=2.53;texbox('S07 background authored oak desk %d'%i,(x,y,t-.07),(2.72,1.92,.14),wood,(2.8,2.),.012)
 for a in (-1.17,1.17):
  for z in (-.76,.76):box('S07 background navy desk leg %d %.1f %.1f'%(i,a,z),(x+a,y+z,(t-.14)/2),(.14,.14,t-.14),'243a4c',.008)
 seat0=1.24;box('S07 background chair seat %d'%i,(x,y+1.33,seat0-.07),(1.8,1.2,.14),color,.025)
 box('S07 background chair upright %d'%i,(x,y+1.88,1.94),(1.70,.15,1.40),color,.025)
 for a in (-.70,.70):
  for z in (.91,1.72):box('S07 background chair leg %d %.1f %.1f'%(i,a,z),(x+a,y+z,seat0/2),(.13,.13,seat0),'263d4b',.01)
bgdesk(-3.65,.58,1,'f5c931');bgdesk(3.60,2.12,2,'e0b178')
# Real dimensional notebook, two supported pages joined on low solid spine.
final_sheet_c=release_pin+V((.37,-.50,-paper_thick*.5));book=st.empty('S07 open workbook same physical spine',(final_sheet_c.x+.66,final_sheet_c.y,deskTop+.001),stage);book['story_prop_id']='PD.S07.CLASSROOM.BOOK'
paperwhite=st.color('eeece7');paperedge=st.color('d8d4c8')
spine=box('S07 physical book spine',(0,0,.012),(.115,1.40,.024),paperedge,.003,False,book)
book_meshes=[spine]
def leaf(n,side):
 w=1.27 if side<0 else .375;rise=.48;half=.69;near=.034 if side<0 else .02;far=.034 if side<0 else rise;v=[(side*.035,-half,near),(side*(w+.035),-half,far),(side*(w+.035),half,far),(side*.035,half,near)]
 vv=[(x,y,z)for x,y,z in v]+[(x,y,z+.025)for x,y,z in v]
 ff=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 o=st.mesh(n,vv,ff);o.parent=book;o.data.materials.append(paperwhite);book_meshes.append(o)
leaf('S07 actual book raised left page',-1);leaf('S07 actual book raised right page',1)
# Authored generic grade paper: dimensional sheet with its own ruled writing texture.
ii=Image.new('RGB',(512,512),'#eeede7');dr=ImageDraw.Draw(ii)
fn='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
dr.text((38,27),'CLASSWORK',font=ImageFont.truetype(fn,24),fill='#34404a')
for y in range(88,416,38):dr.line((40,y,466,y),fill='#a0aaa8',width=2)
dr.text((320,397),'A+',font=ImageFont.truetype(fn,64),fill='#c3252c')
ii.save(texdir/'authored_worksheet.png')
sheetmat=authored_texture(texdir/'authored_worksheet.png','Authored generic A-plus worksheet printed surface',(.87,.87,.82))
sheet=st.empty('S07 actual single marked worksheet carried then rested',(0,0,0),stage);sheet['story_prop_id']='PD.S07.CLASSROOM.WORKSHEET'
paper=texbox('S07 dimensional marked worksheet',(0,0,0),(1.18,1.24,paper_thick),sheetmat,(1.18,1.24),.001,False,sheet);paper.location=(0,0,0)
# Original face mesh / UV unchanged. A second object sharing the exact stock head
# mesh only provides mutually-exclusive keyed texture selection in Workbench.
head=M['Head'];assert head.active_material.node_tree.nodes.active.image.name=='Classroom_Teacher_Misc_47.exr'
base_material=head.active_material;face8=head.copy();face8.data=head.data;S.collection.objects.link(face8);face8.name='Classroom Teacher | Identical shared approved head / S07 genuine Misc8'
face8.material_slots[0].link='OBJECT';mat8=base_material.copy();face8.material_slots[0].material=mat8
folder=Path(os.environ['MISC_DIR']).resolve();p=folder/'texture.0008.png';src=b.data.images.load(str(p),check_existing=False);src.scale(384,384);px=np.empty(384*384*4,np.float32);src.pixels.foreach_get(px);rgba=px.reshape((-1,4));alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+np.asarray(base_material.diffuse_color[:3],np.float32)*(1-alpha);rgba[:,3]=1;b.data.images.remove(src)
gen=b.data.images.new('PD_CLASSROOM_WOMAN S07 genuine Misc 8 raw composite',384,384,float_buffer=True);gen.pixels.foreach_set(px.ravel());gen.update()
dst=texdir/'PD_CLASSROOM_WOMAN_Misc8.exr';exact_exr(dst,gen);im8=b.data.images.load(str(dst));im8.colorspace_settings.name='Linear Rec.709';im8.pack();im8.filepath='//PD_CLASSROOM_WOMAN_Misc8.exr';mat8.node_tree.nodes.active.image=im8;b.data.images.remove(gen)
# Paper underside-contact pin tied to actual stock hand. Fixed release, no teleport.
def sm(x):x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def e(f,a,z):return sm((f-a)/max(z-a,1))
def left_pose(f):
 down=e(f,2036,2042);raised=e(f,2047,2053)
 return qrot(-98+8*down-33*raised,0,7+35*down-34*raised)
def paper_carried(f):
 return J['Left Arm'].matrix_world@pin_local+V((.37,-.50,-paper_thick*.5))
J['Left Arm'].rotation_quaternion=left_pose(2042);b.context.view_layer.update();release_pos=paper_carried(2042)
# On-desk rest agrees with the actual release pose and true desktop height.
bookTop=deskTop+book_left_top
assert abs(release_pos.z-paper_thick*.5-bookTop-.002)<1e-5
rest_p=release_pos.copy();rest_p.z=bookTop+paper_thick*.5+.001
def selectface(code):
 head.hide_render=code!=47;head.hide_viewport=code!=47;face8.hide_render=code!=8;face8.hide_viewport=code!=8
def eye():
 return J['Head'].matrix_world@V((0,-.558,.73))
def proj(pt):
 v=world_to_camera_view(S,cam,pt);return [round(v.x,5),round(1-v.y,5),round(v.z,5)]
def set_camera(f):
 t=e(f,2017,2067)
 # A gentle source-like continuous push, independently anchored to real eye
 # and actor, never changing body size or desk geometry to fix framing.
 loc=V((2.65,-8.0,6.08)).lerp(V((2.52,-7.76,6.06)),t)
 aim=V((-.22,-.40,3.20));cam.location=loc;cam.rotation_quaternion=(aim-loc).to_track_quat('-Z','Y')
 cam.data.lens=37.2+2.6*t;cam.data.shift_x=0;cam.data.shift_y=0;b.context.view_layer.update()
 # A measured optical shift to place the genuine eye line near source x=.52/y=.40.
 p=world_to_camera_view(S,cam,eye());cam.data.shift_x=(p.x-.54)*(540/960);cam.data.shift_y=p.y-(1-(.392-.012*t));b.context.view_layer.update()
def apply(f):
 R.location=(0,0,ROOT_Z);R.rotation_quaternion=Q((1,0,0),0)
 for n in ('Left Leg','Right Leg'):J[n].rotation_quaternion=qrot(LEG_PITCH)
 J['Torso'].rotation_quaternion=qrot(0);cue=e(f,2035,2047);hold=e(f,2047,2056)
 J['Head'].rotation_quaternion=qrot(12-7*cue,-2*hold,11+6*cue)
 J['Left Arm'].rotation_quaternion=left_pose(f);J['Right Arm'].rotation_quaternion=qrot(2.,-3.,0.)
 selectface(47 if f<2035 else 8);b.context.view_layer.update()
 if f<=2042:sheet.location=paper_carried(f)
 elif f<=2044:sheet.location=release_pos.lerp(rest_p,e(f,2042,2044))
 else:sheet.location=rest_p
 sheet.rotation_euler=(0,0,0)
 set_camera(f);b.context.view_layer.update()
def key_all(f):
 l=f-2016
 for o,props in [(R,['location','rotation_quaternion'])]+[(o,['rotation_quaternion']) for o in J.values()]+[(head,['hide_render','hide_viewport']),(face8,['hide_render','hide_viewport']),(sheet,['location','rotation_euler']),(cam,['location','rotation_quaternion']),(cam.data,['lens','shift_x','shift_y'])]:
  for p in props:o.keyframe_insert(data_path=p,frame=l)
def guard_row(f,g):
 de=b.context.evaluated_depsgraph_get()
 actor=[(ID,o) for o in R.children_recursive if o.type=='MESH' and not o.hide_render]
 hits=g.scene(de,actor,solids,f,tol=.006)
 # Each actual near-hip underside corner must have a real supported seat ray.
 vs,faces=world_polygon(seat,de);T=BVHTree.FromPolygons(vs,faces,all_triangles=False,epsilon=0)
 support=[]
 for n in ('Left Leg','Right Leg'):
  verts,_=world_polygon(M[n],de);mn=min(v.z for v in verts);z=foot_min(n)-.002
  # Mid-proximal physical lower face point is on the actual stock rigid thigh,
  # not a fabricated proxy: ray originates at that evaluated mesh surface.
  test=J[n].matrix_world@V((0,.5,-.36));hit,*_=T.ray_cast(test+V((0,0,.02)),V((0,0,-1)),.17)
  support.append(dict(joint=n,foot_ground_gap=float(foot_min(n)),actual_seat_ray=hit is not None,ray_gap=float(test.z-hit.z) if hit else None))
 sheetmin=min(v.z for v in world_polygon(paper,de)[0]);paper_gap=sheetmin-bookTop
 touch_error=(sheet.matrix_world@V((-.37,.50,paper_thick*.5))-(J['Left Arm'].matrix_world@pin_local)).length if f<=2042 else None
 dv,dp=world_polygon(book_meshes[1],de);DT=BVHTree.FromPolygons(dv,dp,all_triangles=False)
 pv,_=world_polygon(paper,de);paper_seat_rays=0
 for v0 in pv:
  if abs(v0.z-sheetmin)>.003:continue
  hit,*_=DT.ray_cast(v0+V((0,0,.02)),V((0,0,-1)),.50)
  if hit is not None:paper_seat_rays+=1
 bookmin=min(v.z for o in book_meshes for v in world_polygon(o,de)[0]);book_gap=bookmin-deskTop
 # Exact active face exclusivity and shared immutable mesh; guard no hand/head penetration.
 active=[o.name for o in (head,face8) if not o.hide_render]
 camera_coords={'eye':proj(eye()),'hair_top':proj(R.matrix_world@V((0,.20,3.04))), 'paper':proj(sheet.location),'book':proj(book.location),'hand':proj(J['Left Arm'].matrix_world@V((-.5,0,-1.7)))}
 bad_head=[];prop_overlap=[]
 pv,pp=world_polygon(paper,de);Ptree=BVHTree.FromPolygons(pv,pp,all_triangles=False)
 for o in book_meshes:
  vv,ff=world_polygon(o,de);T0=BVHTree.FromPolygons(vv,ff,all_triangles=False)
  if Ptree.overlap(T0):prop_overlap.append(o.name)
 hverts,hpolys=world_polygon(head if not head.hide_render else face8,de);ht=BVHTree.FromPolygons(hverts,hpolys,all_triangles=False)
 for n in ('Left Arm','Right Arm'):
  vv,pp=world_polygon(M[n],de);T2=BVHTree.FromPolygons(vv,pp,all_triangles=False)
  if ht.overlap(T2):bad_head.append(n)
 return dict(frame=f,immutable_role=ID,misc=47 if f<2035 else 8,active_head=active,structural_hits=hits,head_arm_hits=bad_head,book_paper_overlap=prop_overlap,seat=support,paper_carrier='Classroom Teacher Left Arm' if f<=2042 else 'Workbook left page' if f>=2044 else 'released onto book',paper_min_gap=float(paper_gap),paper_hold_gap=float(touch_error) if touch_error is not None else None,paper_rest_actual_desk_rays=paper_seat_rays,book_true_desktop_gap=float(book_gap),screen=camera_coords,source_cast_hash=reg['rig_sha256'])
# Render a single persistent scene, not rebuilt per frame.
g=RigidNativeGuard();rows=[]
for f in range(2017,2068):
 S.frame_set(f-2016);apply(f);key_all(f);rows.append(guard_row(f,g))
# All continuous motion uses per-native evaluated poses; no interpolation across cut.
for o in [R,*J.values(),head,face8,sheet,cam,cam.data]:
 a=o.animation_data
 if a and a.action:
  for fc in a.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if 'hide_' in fc.data_path else 'LINEAR'
assert mesh_identity(R,[(J[n],M[n]) for n in parts])==reg['rig_sha256']
assert all(len(x['active_head'])==1 for x in rows)
proof={'native_range':[2017,2067],'native_count':51,'immutable_id':ID,'cast_pack_sha256':SHA(CAST),'rig_sha256':reg['rig_sha256'],'stock_scale':list(R.scale),'misc_source_sha256':{'47':SHA(folder/'texture.0047.png'),'8':SHA(folder/'texture.0008.png')},'source_timing':{'face_switch':2035,'paper_release':2042,'desk_settle':2044,'hand_emphasis_start':2047,'hold':2053},'guard_rows':rows,'cache':g.stats}
(D/'proof/physical_native.json').write_text(json.dumps(proof,indent=2)+'\n')
failed=[x for x in rows if x['structural_hits'] or x['head_arm_hits'] or x['book_paper_overlap'] or any(not s['actual_seat_ray'] or abs(s['foot_ground_gap']-.002)>.008 or s['ray_gap'] is None or abs(s['ray_gap']-.002)>.009 for s in x['seat']) or x['paper_min_gap']<-.006 or (x['paper_hold_gap'] is not None and x['paper_hold_gap']>1e-5) or (x['frame']>=2044 and (x['paper_rest_actual_desk_rays']<4 or abs(x['paper_min_gap']-.001)>.005)) or abs(x['book_true_desktop_gap']-.001)>.006]
print('NATIVE GUARD',len(rows),'fails',len(failed),'first',[(x['frame'],x['structural_hits'][:3],x['head_arm_hits'],x['seat'],x['paper_min_gap']) for x in failed[:2]],flush=True)
# Pack approved cast and authored image files; no hidden unrelated source assets.
for i in list(b.data.images):
 if not i.users:b.data.images.remove(i)
 elif i.source=='FILE' and not i.packed_file:i.pack()
S.frame_set(1);S.render.filepath='//native/f2017.png';b.ops.wm.save_as_mainfile(filepath=str(D/'classroom_component.blend'),compress=True)
frames=[2017,2037,2040,2042,2044,2053,2067] if MODE=='preview' else list(range(2017,2068))
if MODE=='full' and failed:raise RuntimeError('Physical guard failed; resolve before rendering native sequence')
out=D/('scratch/preview' if MODE=='preview' else 'native');out.mkdir(parents=True,exist_ok=True)
for f in frames:
 S.frame_set(f-2016);b.context.view_layer.update();S.render.filepath=str(out/f'f{f}.png');b.ops.render.render(write_still=True)
print('DONE',MODE,len(frames),flush=True)
