"""S04 ordinary school exterior reacts to public announcement, F672–742. Reuse exact approved S01 R4 school, not the metaphor props."""
from pathlib import Path
import sys,json,math,random,bpy as b
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
import sets_and_cast as kit
from sets_and_cast import st,piece,empty,ellipse,cyl,tube,simple_mesh
from sh01_solid_guard import Solid
from containment import enclosed
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene04_r1');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
p=T/'scene01_work/scene01_r4/snapshots/S01_Yard_0239.blend';b.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={}
S.frame_start=673;S.frame_end=743;S.cycles.seed=718
G=b.data.objects['S01 Westview hand-built exterior']
def delete(o):
 for q in tuple(o.children_recursive):b.data.objects.remove(q,do_unlink=True)
 b.data.objects.remove(o,do_unlink=True)
for root in tuple(o for o in S.objects if o.get('cast_id')):delete(root)
for nm in ('Cartoon silhouette group','Davis cartoon cutaway roll','Source comic yellow shape','Local animated warm fire bounce'):
 o=b.data.objects.get(nm)
 if o:delete(o)
M=json.loads((T/'scene01_work/yard_fit_solution_level.json').read_text())['physical'];BX=M['school_x'];BY=M['school_y'];ROOF=M['roof'];DW=M['door_w'];PAT=.36
# School building and sign remain exact; ordinary entrance stairs formerly obscured by the metaphor audience.
steps=[]
for i,(yy,top,ww) in enumerate(((BY-.63,.79,DW+.70),(BY-1.42,.65,DW+1.08),(BY-2.16,.50,DW+1.42))):
 p=piece('School ordinary connected entrance concrete tread',(BX,yy,(PAT+top)/2),(ww,.90,top-PAT),'d8d7d0',G,.014);steps.append(p)
# Small source flower planters under lower windows, hand built simple fixtures; no external downloads.
for x in (BX-7.9,BX+7.9):
 q=empty('Source real school low flower planter',(x,BY-.54,PAT),G);piece('Concrete planter base',(0,0,.24),(2.35,.87,.48),'e9e7dd',q,.021);piece('Planter matte soil',(0,0,.485),(2.19,.70,.08),'754729',q,.011)
 for i in range(7):
  xx=-.9+i*.3;yy=.19*math.sin(i*2.1);z=.56+.15*(i%3);tube('Tiny living planter stem',(xx,yy,.51),(xx,yy,z+.10),.018,'327c32',q)
  ellipse('Small leafy planter foliage',(xx-.06,yy,z),(.12,.08,.075),'4a963d',q,12,8)
  ellipse('Small red ornamental flower',(xx,yy,z+.12),(.092,.085,.066),'d93638',q,14,8)
# Physically rendered procedural sky, visible camera ray only: keep R4 actual world illumination and sun/fill.
world=S.world;nt=world.node_tree;old=nt.nodes.get('Background');out=nt.nodes.get('World Output');nodes=nt.nodes;links=nt.links
sky=nodes.new('ShaderNodeBackground');sky.inputs['Strength'].default_value=.82
tex=nodes.new('ShaderNodeTexCoord');noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.0;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.55;links.new(tex.outputs['Normal'],noise.inputs['Vector'])
r=nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.64;r.color_ramp.elements[0].color=(.12,.53,.85,1);r.color_ramp.elements[1].position=.86;r.color_ramp.elements[1].color=(.80,.91,.97,1);r.color_ramp.interpolation='EASE';links.new(noise.outputs['Fac'],r.inputs[0]);links.new(r.outputs['Color'],sky.inputs['Color'])
path=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader');links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);links.new(old.outputs[0],mix.inputs[1]);links.new(sky.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs['Surface'])
# Original prior authored roof bird geometry used in normal school scene. No original video pixels.
birds=sorted([o for o in G.children if o.name.startswith('School roof bird graphic')],key=lambda q:q.location.x)
def duplicate_bird(src,x):
 r=empty('Original school roof small bird extra',(x,src.location.y,src.location.z),G)
 for ch in src.children:
  o=ch.copy();o.data=ch.data.copy();S.collection.objects.link(o);o.parent=r;o.location=ch.location
 return r
for x in (BX-9.55,BX-6.6,BX+7.15,BX+9.85):birds.append(duplicate_bird(birds[0],x))
birds.sort(key=lambda o:o.location.x)
starts=[(o,o.location.copy(),[(x,x.rotation_euler.copy()) for x in o.children if 'wing' in x.name.lower()]) for o in birds]
# Authored rounded translucent puffs above roof for cartoon mass reaction, not a source screenshot.
FX=empty('Original school reaction puff visual effect',(0,0,0),G)
m=b.data.materials.new('Original soft chalk puff material');m.diffuse_color=(.86,.89,.91,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');pr=n.new('ShaderNodeBsdfPrincipled');pr.inputs['Base Color'].default_value=(.82,.88,.93,1);pr.inputs['Roughness'].default_value=.91;trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62;l.new(trans.outputs[0],mix.inputs[1]);l.new(pr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],o.inputs['Surface']);m.surface_render_method='DITHERED'
puffs=[]
for i in range(15):
 r=empty('Original expanding roof reaction puff',(BX-12+i*1.72,BY+.15,ROOF+.38),FX);ellipse('Soft rounded school reaction puff',(0,0,0),(.66,.49,.61),m,r,16,12)
 if i%3==0:ellipse('Small attached puff lobe',(.32,-.04,.16),(.42,.38,.35),m,r,14,10)
 puffs.append(r)
def show(root,x):
 root.hide_render=not x
 for ob in root.children_recursive:ob.hide_render=not x
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);u=smooth((f-672)/70);E=V((1.25,-18.25,14.65)).lerp(V((-.08,-18.60,14.47)),u)
 look(E,V((BX,BY-.19,M['sign_top']-M['sign_h']/2)),(268,541-4*u),26.6+.25*u)
 for i,(o,loc,wings) in enumerate(starts):
  onset=727+i%5*2;v=max(0,(f-onset)/max(1,742-onset));v=min(v,1)
  # Small original birds stay on real parapet until source cheer, then rise and flutter outward independently.
  o.location=loc+V(((-1 if i%2 else 1)*v*v*(1.5+i*.13),-.40*v,.0 if v==0 else .25*math.sin(math.pi*v*.5)+v*v*1.85))
  o.rotation_euler.y=math.radians(((-1)**i)*3*math.sin((f-672)*.10)+(-1 if i%2 else 1)*12*v)
  for j,(w,base) in enumerate(wings):
   w.rotation_euler=base.copy();w.rotation_euler.y+=math.radians(((-1)**j)*45*math.sin((f-onset)*1.3)*smooth((f-onset)/4))
 for i,o in enumerate(puffs):
  a=711+i%4;v=max(0,min(1,(f-a)/max(1,742-a)));show(o,f>=a)
  o.location=(BX-12+i*1.72+.20*math.sin(i+v*2),BY+.15-.22*v,ROOF+.24+v*(1.08+.15*math.sin(i*1.9)))
  k=(.24+.82*smooth(v))*(.88+.18*(i%4)/3);o.scale=(k*(1+.07*math.sin(i*2.1)),k,k*(.95+.10*math.sin(i+v*4)));o.rotation_euler.y=.17*v
 b.context.view_layer.update()
def guard(f):
 # Architecture retained from S01 R4; no actors/props or camera inside house. Actual steps stack safely on same apron.
 return {'f':f,'camera_outside_school':C.location.y<BY-1 and C.location.z>0.5,'same_school_sign_true_geometry':b.data.objects.get('Westview blue marquee') is not None,'same_school_no_metaphor_rope_or_fire':not any(any(k in o.name.lower() for k in ('illustration cord','animated 3d tapered flame','cartoon silhouette group')) for o in S.objects),'actual_bird_minimum_location_z':min(o.location.z for o in birds),'roof_top_base':ROOF,'normal_stair_top_heights':[o.location.z+o.dimensions.z/2 for o in steps]}
frames=range(672,743) if mode in ('full','guard') else [672,688,711,725,734,742] if mode!='snap' else [672,711,725,742];rec=[];gg=[]
for f in frames:
 frame(f);rec.append({'f':f,'camera':list(C.location),'lens':C.data.lens,'native_time_s':f/60})
 if mode=='guard':gg.append(guard(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  oo=O/'snapshots';oo.mkdir(exist_ok=True);S.render.filepath='//S04_school_native.png';b.ops.wm.save_as_mainfile(filepath=str(oo/f'S04_School_{f:04d}.blend'),compress=True)
 else:
  S.render.engine='CYCLES';S.use_nodes=True;S.view_settings.exposure=-.25;S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
  guides=O/'school_guides';guides.mkdir(exist_ok=True);S.render.engine='BLENDER_WORKBENCH';S.use_nodes=False;S.view_settings.exposure=-.07;S.render.filepath=str(guides/f'render_{f:04d}.png');b.ops.render.render(write_still=True);S.render.engine='CYCLES';S.use_nodes=True;S.view_settings.exposure=-.25
(O/f'school_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
if mode=='guard':(O/'school_guard.json').write_text(json.dumps(gg,indent=2))
print('S04 school building',mode,len(list(frames)),flush=True)
