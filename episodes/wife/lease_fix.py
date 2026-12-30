"""Bounded diegetic V2 retake: ordinal 1127..1183 only. Run on the existing shot program."""
import bpy as b,os,pathlib,math
from mathutils import Vector as V
s=b.context.scene;out=pathlib.Path(os.environ.get('PATCH_OUT','/tmp/wife-corrected'));out.mkdir(parents=True,exist_ok=True)
start,end=1127,1183;lease=b.data.objects['Tenancy evidence envelope'];old=list(lease.children_recursive)
def rgb(h):
 vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in vals)+(1,)
def mat(c):
 n='Rent proof ink '+c;o=b.data.materials.get(n)
 if o:return o
 o=b.data.materials.new(n);o.diffuse_color=rgb(c);o.use_nodes=True;nt=o.node_tree;e=nt.nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=rgb(c);e.inputs['Strength'].default_value=1.05;nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs['Surface']);return o
def point(cam,t):cam.rotation_euler=(V(t)-cam.location).to_track_quat('-Z','Y').to_euler()
def new_em(n,par=None,loc=(0,0,0)):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=par;o.location=loc;return o
# A literal photograph of the actual approved actor in this edition, not newly designed facial geometry.
photo=b.data.scenes.new('Temporary confidential rent-card portrait');photo.render.engine='CYCLES';photo.cycles.samples=3;photo.cycles.use_denoising=False
world=b.data.worlds.new('Temporary portrait paper backdrop');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=rgb('90aaa5');photo.world=world
actor=b.data.objects['Student Gray']
for o in [actor,*actor.children_recursive]:
 if o.name in s.objects:photo.collection.objects.link(o)
for o in s.objects:
 if o.type=='LIGHT':photo.collection.objects.link(o)
cd=b.data.cameras.new('Rental-card passport optic');c=b.data.objects.new('Rental-card portrait camera',cd);photo.collection.objects.link(c);photo.camera=c;cd.type='ORTHO';cd.ortho_scale=2.9
s.frame_set(958);photo.frame_set(958);mw=b.data.objects['Student Gray | Head'].matrix_world;head=mw.translation;front=mw.to_3x3()@V((0,-1,0));front.z=0;front.normalize()
aim=head+V((0,0,-.36));c.location=aim+7.0*front+V((0,0,.15));point(c,aim)
photo.render.resolution_x=164;photo.render.resolution_y=180;photo.render.resolution_percentage=100;photo.view_settings.view_transform='Standard';photo.render.image_settings.file_format='PNG';photo.render.filepath=str(out/'confidential-cast-card.png')
b.ops.render.render(scene=photo.name,write_still=True)
im=b.data.images.load(photo.render.filepath);im.name='Packed private actual tenant portrait';im.pack();b.data.scenes.remove(photo);b.data.objects.remove(c,do_unlink=True)
white='F6ECCC';ink='263C48';blue='387E89';gold='D29935';red='AD5045';border='A6A08C'
root=new_em('R6 corner-gripped tenancy paper',lease,(.40,-.18,.51))
def plane(n,x,y,z,w,h,col):
 me=b.data.meshes.new(n);me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);o.parent=root;o.location=(x,y,z);o.data.materials.append(col if not isinstance(col,str) else mat(col));return o
def rect(n,x,y,z,w,h,col):return plane(n,x,y,z,w,h,col)
def polygon(n,coord,z,col):
 me=b.data.meshes.new(n);me.from_pydata([(x,y,0) for x,y in coord],[],[tuple(range(len(coord)))]);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);o.parent=root;o.location.z=z;o.data.materials.append(mat(col));return o
def circ(n,x,y,z,r,col):return polygon(n,[(x+r*math.cos(j*math.tau/30),y+r*math.sin(j*math.tau/30)) for j in range(30)],z,col)
def txt(n,t,x,y,z,size,col):
 d=b.data.curves.new(n,'FONT');d.body=t;d.size=size;d.align_x='CENTER';d.align_y='CENTER';d.space_character=1.01;d.materials.append(mat(col));o=b.data.objects.new(n,d);s.collection.objects.link(o);o.parent=root;o.location=(x,y,z);return o
# Stacked bill slips and folded tenancy agreement: all markings real layers on the physical page, not a screen overlay.
rect('Monthly bill back sheet',.025,-.045,.001,1.38,1.65,'CEB994');rect('Monthly bill folded paper',0,0,.006,1.38,1.65,white)
rect('Lease masthead separator',0,.365,.01,1.19,.028,ink)
polygon('Printed little roof',[(.34,.59),(.49,.74),(.65,.59)],.02,blue);rect('Printed house',.495,.515,.018,.215,.16,blue);rect('House door negative',.495,.494,.023,.052,.09,white)
txt('Clear RENT ink','RENT',.095,.58,.025,.275,ink)
m=b.data.materials.new('Confidential photographed ID ink');m.use_nodes=True;nt=m.node_tree;e=nt.nodes.new('ShaderNodeEmission');imnode=nt.nodes.new('ShaderNodeTexImage');imnode.image=im;imnode.interpolation='Linear';nt.links.new(imnode.outputs['Color'],e.inputs['Color']);nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
rect('ID polaroid dark edge',-.345,-.005,.017,.543,.663,ink);p=plane('ID real approved cast',-.345,-.005,.022,.507,.623,m);uv=p.data.uv_layers.new(name='Authored portrait');uvs=[(0,0),(1,0),(1,1),(0,1)]
for k,z in enumerate(uvs):uv.data[k].uv=z
txt('Tenant ink','TENANT',-.345,-.398,.026,.115,ink);txt('Signature of wife','M.',-.345,-.57,.024,.17,'60575C')
for j,y in enumerate((.205,-.087,-.38)):
 x=.094
 rect('Calendar '+str(j),x,y,.017,.285,.22,ink);rect('Calendar page',x,y-.014,.021,.246,.145,white);rect('Calendar top',x,y+.075,.023,.285,.05,blue)
 for dx in (-.085,.085):rect('Calendar binding',x+dx,y+.114,.024,.017,.052,ink)
 txt('Calendar month %d'%(j+1),f'{j+1:02d}',x,y-.018,.027,.111,ink)
 polygon('Monthly debit arrow',[(.257,y+.012),(.325,y+.012),(.325,y+.046),(.385,y),(.325,y-.044),(.325,y-.012),(.257,y-.012)],.028,blue)
 circ('Rent coin',.49,y,.019,.105,ink);circ('Rent brass',.49,y,.022,.088,gold);txt('Coin dollar','$',.49,y,.027,.135,ink)
rect('Billing rule',.291,-.569,.015,.55,.020,border);txt('Monthly bill posted','DUE',.32,-.67,.025,.175,red)
for ob in old:
 for fr,hide in ((1,False),(start+1,True),(end+2,False)):
  ob.hide_render=hide;ob.keyframe_insert('hide_render',frame=fr);ob.hide_viewport=hide;ob.keyframe_insert('hide_viewport',frame=fr)
for ob in root.children_recursive:
 for fr,hide in ((1,True),(start+1,False),(end+2,True)):
  ob.hide_render=hide;ob.keyframe_insert('hide_render',frame=fr);ob.hide_viewport=hide;ob.keyframe_insert('hide_viewport',frame=fr)
d=b.data.cameras.new('Tenant evidence / card face optic');d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.06;d.clip_end=180;o=b.data.objects.new('Tighter camera / physical lease and bills',d);s.collection.objects.link(o)
mk=next(m for m in s.timeline_markers if m.frame==start+1);mk.camera=o
def cardspace(i):
 s.frame_set(i+1);b.context.view_layer.update();m4=root.matrix_world.copy()
 normal=(m4.to_3x3()@V((0,0,1))).normalized();axis=(m4.to_3x3()@V((1,0,0))).normalized();up=(m4.to_3x3()@V((0,1,0))).normalized()
 return m4,normal,axis,up
choices=[(r,dx,dz) for r in (2.35,1.60,1.13,.82,.66,.54,.46,3.4,4.2) for dx in (0.,.10,-.32,.42,-.69,.83,-1.04,1.24,-1.68) for dz in (0.,.09,.31,-.19,.65,-.41,1.05,1.55)]
samples=[(-.34,0),(-.3,.16),(.13,.59),(.48,.55),(.10,.20),(.49,.20),(.10,-.18),(.49,-.38),(-.57,-.6),(.31,-.65)]
scores=[0.]*len(choices); family=set(root.children_recursive)
for i in (start,1140,1154,1170,end):
 mw,normal,axis,up=cardspace(i);deps=b.context.evaluated_depsgraph_get()
 for j,(dst,dx,dz) in enumerate(choices):
  origin=mw.translation+normal*dst+axis*dx+up*dz
  for x,y in samples:
   target=mw@V((x,y,.030));vec=target-origin;cast=s.ray_cast(deps,origin,vec.normalized(),distance=vec.length+.08)
   if cast[0] and cast[4] in family:scores[j]+=1
j=max(range(len(scores)),key=lambda j:scores[j]-7.0*(abs(choices[j][1])+abs(choices[j][2]))/choices[j][0]-.035*abs(choices[j][0]-2.35))
dist,dx,dz=choices[j];print("CARD camera station",choices[j],"visibility rays",scores[j],"/",len(samples)*5,flush=True)
print('CANDIDATE projection, verify picture before approval',flush=True)
for i in sorted({start,end,*range(start,end+1,3)}):
 m4,normal,axis,up=cardspace(i);t=(i-start)/(end-start);aim=m4.translation+axis*.015-up*.015
 o.location=aim+normal*(dist-.018*t)+axis*dx+up*dz;point(o,aim);o.keyframe_insert('location',frame=i+1);o.keyframe_insert('rotation_euler',frame=i+1)
 d.lens=32*(o.location-aim).length/(2.97-.10*t);d.keyframe_insert('lens',frame=i+1)
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out/'WIFE_V2.blend'),compress=True,check_existing=False)
print('LEASE_RETAKE_BUILT 1127 1183',flush=True)
