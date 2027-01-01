"""Recover SICK S05 R09-11 authoring after scratch restart. Source-faithful scene and camera edits only, no rendering.
CLI: blender -b EXACT_R08 --python-exit-code 5 --python this.py -- NEW_JOB_DIRECTORY"""
import bpy as b,math,sys,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
J=Path(sys.argv[sys.argv.index('--')+1]).resolve();J.mkdir(exist_ok=True,parents=True)
s=b.context.scene;o=s.objects;c=s.camera;t=b.context.view_layer;d=b.context.evaluated_depsgraph_get();rad=math.radians
def key(x,n,f,v):setattr(x,n,v);x.keyframe_insert(n,frame=f)
def col(hex):
 vv=[int(hex[i:i+2],16)/255 for i in (0,2,4)];return tuple(q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4 for q in vv)+(1,)
def mat(n,hex):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=col(hex);bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.77;return m
def cube(n,p,sz,m):
 b.ops.mesh.primitive_cube_add(size=1,location=p);z=b.context.object;z.name=n;z.scale=sz;z.data.materials.append(m);return z
def oval(n,parent,p,sc,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12);z=b.context.object;z.name=n;z.parent=parent;z.location=p;z.scale=sc;z.data.materials.append(m);return z
def aim(f,pp,aa,uv,lens):
 pp=Vector(pp);a=Vector(aa);key(c,'location',f,pp);key(c,'rotation_quaternion',f,(a-pp).to_track_quat('-Z','Y'));key(c.data,'lens',f,lens)
 c.data.shift_x=0;c.data.shift_y=0;t.update();b0=project(s,c,a)
 c.data.shift_x=.03;c.data.shift_y=.03;t.update();b1=project(s,c,a)
 key(c.data,'shift_x',f,(uv[0]-b0.x)*.03/(b1.x-b0.x));key(c.data,'shift_y',f,(1-uv[1]-b0.y)*.03/(b1.y-b0.y));t.update()
def ray(uv):
 bb=c.data.view_frame(scene=s);lr=[min(v.x for v in bb),max(v.x for v in bb)];bt=[min(v.y for v in bb),max(v.y for v in bb)]
 return (c.matrix_world.to_quaternion()@Vector((lr[0]+uv[0]*(lr[1]-lr[0]),bt[1]-uv[1]*(bt[1]-bt[0]),bb[0].z))).normalized()
def interp(keys,f):
 if f<=keys[0][0]:return Vector(keys[0][1:])
 for a,bb in zip(keys,keys[1:]):
  if f<=bb[0]:
   t=(f-a[0])/(bb[0]-a[0]);return (1-t)*Vector(a[1:])+t*Vector(bb[1:])
 return Vector(keys[-1][1:])
# Reference actually smiles until source frame 1979, shock begins F1980, local frame 84 not 78.
for w in ['Redhead','Mom','Grandpa']:
 nt=o[w+' | Head'].active_material.node_tree
 if nt.animation_data:
  for fc in nt.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if abs(k.co.x-78)<.01:
     k.co.x+=6;k.handle_left.x+=6;k.handle_right.x+=6
   fc.update()
g=o['sick.germ.callback'];sl=o['sick.pink-slipper.anchor'];sole=o['cream felt sole'];upper=o['pink felt upper'];A=o['Mom Left Arm']
black=mat('germ cartoon ink','2a1d21');tongue=mat('germ tongue pink','d05364');lime=mat('lively green germ','78ca22');pink=mat('vivid pink knitted felt','ef4d92')
for z in o:
 if z.name.startswith(('germ round','germ blunt')):z.data.materials[0]=lime
for sign in [-1,1]:
 ob=oval('germ scowling brow',g,(sign*.20,-.549,.285),(.166,.048,.048),black);ob.rotation_euler.y=sign*rad(-24)
oval('germ angry mouth',g,(0,-.526,-.155),(.215,.043,.103),black)
for x in [-.107,.107]:oval('germ tooth',g,(x,-.564,-.130),(.04,.014,.038),b.data.materials['white'])
oval('germ tongue',g,(.023,-.563,-.2),(.091,.013,.018),tongue)
sole.scale*=1.42;upper.scale*=1.37;upper.data.materials[0]=pink;felt=mat('pink and ivory knitted sole','f1dfc8');sole.data.materials[0]=felt;N=felt.node_tree.nodes;L=felt.node_tree.links;co=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Generated'],sp.inputs[0]);ra=N.new('ShaderNodeValToRGB');L.new(sp.outputs['Y'],ra.inputs[0]);r=ra.color_ramp;r.interpolation='CONSTANT';r.elements.remove(r.elements[1]);r.elements[0].color=pink.diffuse_color
for at,cc in [(.17,felt),(.27,pink),(.62,felt),(.77,pink),(.89,felt)]:r.elements.new(at).color=cc.diffuse_color
L.new(ra.outputs['Color'],N['Principled BSDF'].inputs['Base Color'])
u=Vector((12.85,0,-3.56));rail=cube('continuous sloping stair handrail',(57.55,6.72,5.74),(u.length,.14,.23),b.data.materials['cream']);rail.rotation_euler.y=math.atan2(-u.z,u.x)
# Continuous tread-side fascia closes dotted riser seams without changing canonical tread top or standing support.
st=[(52.6-.66,-.01)]
for j in range(10):
 x=52.6+1.32*j;h=4.1-.36*j;st.extend([(x-.66,h-.005),(x+.66,h-.005)])
st.append((52.6+1.32*9+.66,-.01));points=[(x,y,z) for y in [2.132,2.151] for x,z in st];m=len(st);faces=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]
me=b.data.meshes.new('single zigzag painted stair skirt mesh');me.from_pydata(points,[],faces);me.update();ob=b.data.objects.new('continuous pale stair stringer',me);s.collection.objects.link(ob);me.materials.append(b.data.materials['cream'])
binding=mat('rug royal blue','235884');sand=mat('rug sand canvas','ead6a5')
for nm,x,y,w,h in [('hall',93,-5.1,21,5),('landing',65,-1.6,10,3)]:
 cube(nm+' blue rug edge',(x,y,.00050),(w,h,.0008),binding);cube(nm+' rug centre',(x,y-.10,.0011),(w-.14,h-.22,.0004),sand)
pf=o['passage floor']
for v in pf.data.vertices:
 if v.co.y<0:v.co.y-=4.
# Source-like varying fine native grain, not a background plate. Avoid hot highlights on tabletop.
for name,lo,hi in [('oak','a65d1d','d89141'),('cedar','8a4927','a95c2c'),('floor honey','ac7548','d5aa78')]:
 m=b.data.materials[name];N=m.node_tree.nodes;L=m.node_tree.links;tc=N.new('ShaderNodeTexCoord');vm=N.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(1.1,13.,2.0);L.new(tc.outputs['Generated'],vm.inputs[0]);noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7.;noise.inputs['Detail'].default_value=3.;noise.inputs['Roughness'].default_value=.65;L.new(vm.outputs[0],noise.inputs['Vector']);rr=N.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.23;rr.color_ramp.elements[0].color=col(lo);rr.color_ramp.elements[1].position=.76;rr.color_ramp.elements[1].color=col(hi);L.new(noise.outputs['Fac'],rr.inputs[0]);bs=N['Principled BSDF'];L.new(rr.outputs[0],bs.inputs['Base Color']);bs.inputs['Specular IOR Level'].default_value=.20
top=o['honey dining tabletop']
for v in top.data.vertices:
 if v.co.y<-4.8:v.co.y+=.7
for ob in o:
 if ob.name.startswith('table apron foot') and ob.location.y<-6:ob.location.y+=1.95;ob.location.x=113.9+(2.52 if ob.location.x>113.9 else -2.52)
bo=o['family breakfast bowl 1'];bs=o['soup surface 1'];bo.scale=(1.22,1.22,1.5);bs.scale.x*=1.22;bs.scale.y*=1.22;bs.location.z=bo.location.z+.48
# Source-oriented wall fill; original key gave dark green paint and clipped white table in one shot.
def lamp(n,p,target,E,size):
 l=b.data.lights.new(n,'AREA');l.shape='DISK';l.size=size;l.energy=E;z=b.data.objects.new(n,l);s.collection.objects.link(z);z.location=p;z.rotation_euler=(Vector(target)-z.location).to_track_quat('-Z','Y').to_euler()
lamp('stair indirect wall bounce',(59,1.5,10.5),(60,7.65,5.0),940,9);o['warm kitchen softbox'].data.energy=1125;lamp('kitchen window fill',(119,2.,8.6),(114,2,2.7),650,7)
# Make geometric artwork legible and square/portrait, rather than thin horizontal bands.
gold=mat('framed ocher top','efc748');blue=mat('framed cerulean','459fb2');red=mat('framed vermilion','d95f48');sea=mat('framed green band','268552');vio=mat('framed azurite band','357dbc')
for i in range(4):
 suffix='' if i==0 else f'.{i:03d}';fr=o.get('picture oak'+suffix);mm=o.get('mat'+suffix);ho=o.get('art horizon'+suffix);hl=o.get('art hill'+suffix)
 if not all([fr,mm,ho,hl]):continue
 for z in [fr,mm]:z.scale.z*=1.53
 mm.data.materials[0]=blue if i%3==0 else gold;ho.scale.x*=1.05;ho.scale.z*=1.9;ho.location.z-=.32;ho.data.materials[0]=[sea,red,vio][i%3];hl.location.z-=.37;hl.data.materials[0]=ho.data.materials[0]
 cube('square print stair '+str(i),(fr.location.x-.20,fr.location.y-.13,fr.location.z+.29),(.45,.03,.48),gold if i%3==0 else b.data.materials['cream'])
for i in range(3):
 fr=o.get('gallery frame '+str(i));mm=o.get('gallery mat '+str(i));stripe=o.get('gallery image '+str(i))
 if not all([fr,mm,stripe]):continue
 for z in [fr,mm]:z.scale.z*=1.43
 mm.data.materials[0]=blue if i==1 else gold;stripe.scale.z*=1.44;stripe.location.z-=.21;stripe.data.materials[0]=[sea,sea,vio][i]
 cube('square print hall '+str(i),(fr.location.x-.24,fr.location.y-.15,fr.location.z+.41),(.51,.035,.51),gold if i==1 else b.data.materials['cream'])
def payload(name):
 ob=o[name].evaluated_get(d);me=ob.to_mesh();v=[v.co.copy() for v in me.vertices];fs=[tuple(k.vertices) for k in me.polygons];ob.to_mesh_clear();return v,fs
def shape(n,mat):
 v,fs=geometry[n];return BVHTree.FromPolygons([mat@vv for vv in v],fs)
gn=['cream felt sole','pink felt upper','Mom | Left Arm','Mom | Head','Mom | Torso','Mom | Right Arm','germ round body'];hairnames=[v.name for v in o if v.name.startswith('Mom hair /') and v.type=='MESH' and not v.hide_render];gn+=hairnames;geometry={n:payload(n) for n in gn};report=[];last=None
key_uv=[(47,.24,.660),(48,.216,.650),(49,.201,.594),(50,.204,.535),(51,.236,.507),(52,.251,.497),(53,.272,.488),(54,.547,.505),(55,.825,.527),(56,.888,.527),(58,.850,.495),(61,.77,.47),(64,.55,.425),(67,.428,.42),(70,.402,.424)]
for f in range(1,135):
 s.frame_set(f)
 if f<=46:
  h=o['Mom | Head'].matrix_world.translation.copy();pp=c.location.copy();pp.x+=3.8;pp.y-=.6
  for side,sign in [('Left Arm',1),('Right Arm',-1)]:
   arm=o['Mom '+side];er=arm.rotation_euler.copy();er.y+=sign*rad(13);key(arm,'rotation_euler',f,er)
  orbit=math.hypot(pp.x-h.x,pp.y-h.y);theta=rad(47);pp.x=h.x+orbit*math.sin(theta);pp.y=h.y-orbit*math.cos(theta);aim(f,pp,h,(.336,.424),30.3)
 elif f<=70:
  root=o['Mom'];head=o['Mom Head'];u=min(1,max(0,(f-49)/7));v=min(1,max(0,(f-59)/8));yaw=rad(48*(u*u*(3-2*u))*(1-.63*v*v*(3-2*v)));e=root.rotation_euler.copy();e.z+=yaw;key(root,'rotation_euler',f,e);e=head.rotation_euler.copy();e.z-=.85*yaw;key(head,'rotation_euler',f,e);t.update();aim(f,c.location.copy(),o['Mom | Head'].matrix_world.translation.copy(),(.665,.505),35)
  pos=c.matrix_world.translation;sh=A.matrix_world.translation.copy();pa=A.parent.matrix_world@A.matrix_parent_inverse;nq=A.rotation_euler.to_quaternion();local=nq.inverted()@(pa.inverted()@sole.matrix_world.translation-A.location);r=(sole.matrix_world.translation-sh).length;uv=interp(key_uv,f)
  still={n:shape(n,o[n].matrix_world) for n in ['Mom | Head','Mom | Torso','Mom | Right Arm']+hairnames};rel={n:A.matrix_world.inverted()@o[n].matrix_world for n in ['cream felt sole','pink felt upper','Mom | Left Arm']};best=None
  for dx,dy in sorted(((x,y) for x in [0,-.045,.045,-.085,.085,-.13,.13,-.18,.18,-.23,.23] for y in [0,.04,-.04,.09,-.085,.13,-.13,.17,-.17]),key=lambda xy:xy[0]**2+xy[1]**2):
   vv=ray(uv+Vector((dx,dy)));near=pos+vv*(sh-pos).dot(vv);dist=(near-sh).length;goal=near-vv*math.sqrt(max(0,r*r-dist**2)) if dist<=r else sh+(near-sh).normalized()*r;trg=pa.inverted()@goal-A.location;q0=(nq@local).rotation_difference(trg)@nq
   for roll in [0,-24,24,-50,50,80,-80]:
    q=Quaternion(trg.normalized(),rad(roll))@q0;wm=pa@Matrix.Translation(A.location)@q.to_matrix().to_4x4()@Matrix.Diagonal(Vector((*A.scale,1)));pp=project(s,c,(wm@rel['cream felt sole']).translation);err=math.hypot(pp.x-uv.x,1-pp.y-uv.y);cost=err*5+abs(roll)*.0005+(0 if last is None else last.rotation_difference(q).angle*.018)
    if best and cost>=best[0]:continue
    mv={n:shape(n,wm@mat) for n,mat in rel.items()}
    if any(mv[n].overlap(still[k]) for n in ['cream felt sole','pink felt upper'] for k in still) or mv['Mom | Left Arm'].overlap(still['Mom | Head']):continue
    best=(cost,q,err)
  if not best:raise RuntimeError(('no clean reaching grip',f))
  _,q,err=best;key(A,'rotation_euler',f,q.to_euler('XYZ'));last=q;t.update();pp=sole.matrix_world.translation.copy()
  key(g,'scale',f,(1.64,1.9,2.13));key(g,'rotation_euler',f,(0,rad(13*(f-54)),.02))
  if f<=54:dt=(54-f)/7;off=Vector((-1.73-3.45*dt,-.53-.58*dt,.205+.6*dt))
  else:dt=(f-54)/6;off=Vector((-1.73-7.5*dt,-.53-.66*dt,.205+2.6*dt+.28*dt**2))
  key(g,'location',f,pp+off);report.append([f,round(err,4)])
 elif f<=102:
  h=o['Redhead | Head'].matrix_world.translation.copy();pp=c.location.copy();pp.z=6.8;aim(f,pp,h,(.50,.451),37.)
 else:
  u=(f-103)/31;pp=c.location.copy();pp.x=92.39;pp.y-=5.5
  for w in ['Redhead','Mom']:
   q=o[w];v=q.location.copy();v.y-=6.68;key(q,'location',f,v)
  gr=o['Grandpa'];key(gr,'rotation_euler',f,(0,0,.015));key(gr,'location',f,(o['Redhead'].location.x+.45,6.38-2.85*u,2.90))
  for nm in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
   rr=o[('Mom' if nm!='Head' else 'Redhead')+' '+nm].rotation_euler.copy()
   if nm in ('Torso','Head'):rr.x+=rad(7)
   key(o['Grandpa '+nm],'rotation_euler',f,rr)
  t.update();feet=[o['Grandpa | '+a+' Leg'] for a in ['Right','Left']];mz=min((ff.matrix_world@v.co).z for ff in feet for v in ff.data.vertices);p=gr.location.copy();p.z+=.004-mz;key(gr,'location',f,p);t.update();h=o['Mom | Head'].matrix_world.translation.copy();aim(f,pp,h,(.725+.075*u,.424),35.+9.2*u)
for obj in [*o,c.data]:
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for pt in fc.keyframe_points:pt.interpolation='CONSTANT' if any(abs(pt.co.x-k)<.01 for k in [46,70,102]) else 'LINEAR'
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);(J/'physical-swat-candidate.json').write_text(json.dumps(report))
