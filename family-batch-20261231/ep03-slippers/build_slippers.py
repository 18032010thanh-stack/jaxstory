"""FAM03 replacement, Christmas slippers. Independently authored native sets/cameras only.
No prior map, audio, footage, production render, or stock b-roll. Blender 4.3+.
blender -b --factory-startup -t 2 --disable-autoexec --python-exit-code 1 -P build_slippers.py -- output.blend /path/to/earth.png
"""
import bpy as b, math as m, sys,random,json
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene
out,earth=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
S.frame_start=0;S.frame_end=1180;S.render.fps=30
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,100
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=True;S.cycles.max_bounces=5
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
b.ops.object.select_all(action='SELECT');b.ops.object.delete(use_global=False)
U=2.6
R=random.Random(21453)
def u(p):return V(p)*U
def srgb(h):
 return tuple((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def mat(n,h,r=.57,met=0,emit=0):
 q=b.data.materials.new(n);q.use_nodes=True;q.diffuse_color=(*srgb(h),1)
 bs=q.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=q.diffuse_color;bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=met
 if emit:
  bs.inputs['Emission Color'].default_value=q.diffuse_color;bs.inputs['Emission Strength'].default_value=emit
 return q
forest=mat('Fir green wall plaster','1B4332',.73);ochre=mat('Mustard wallpaper lower rail','BF8C47',.8)
trim=mat('Cream joinery','E9DECD',.59);sheet=mat('Linen ceiling','F8EBDD',.82);cream=mat('Closet warm ivory wallpaper','DAD2C5',.75)
planks=[mat(f'Honey plank series {i}',h,.43) for i,h in enumerate(('9A5335','A95B37','985136','AB663E','85432C','9E5538'))]
walnut=mat('Hand dark wood','503127',.5);brown=mat('Cabinet medium opened wood','986C48',.59);doorblue=mat('Restful navy porch door','203650')
facade=mat('Blue sage neighborhood siding','799E99',.55);roofmat=mat('Bright teal standing seam roof','3985A0',.44,.11)
brick=mat('Neighbor muted burgundy wood trim','873A38',.59);grass=mat('Summer short grass','547A43',.89)
dirt=mat('Cedar planter and tree bark','534333',.85);sidewalk=mat('Pale rolled front sidewalk','ABBAB8',.81);road=mat('Black combed asphalt','424B4E',.9)
rug=mat('Lounge deep midnight rug','172843',.91);closetrug=mat('Bedroom cool gray blue rug','58949A',.91)
couch=mat('Warm linen sofa texture','D8CBB5',.82);welt=mat('Sofa self-bound edge','BFB39B',.82)
glass=mat('Window sheet cool blue','A9DEF0',.11);bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=.94
windowyellow=mat('Warm lit window paper','F8CA68',.4,0,1.8)
gift=[mat('Gift wrap '+n,v,.52) for n,v in (('Carmine','C72939'),('Evergreen','228355'),('Cobalt','1C49AF'),('Purple','78349B'),('Copper','E59646'))]
ribbons=[mat('Satin ribbon '+n,v,.36) for n,v in (('Gold','E9AE39'),('Light cream','F4E7C5'),('Carmine','D23544'),('Silver','B7CCD2'))]
paper=mat('Off-white calendar stock','FAE8CE',.73);ink=mat('Neutral deep ink','242126',.65)
slate=mat('Gunmetal gray','5A6870',.39,.33);gold=mat('Warm gold tree star','EEB647',.31,.38)
needles=[mat(f'Fir needles {i}',h,.81) for i,h in enumerate(('1A5035','2F6840','215B36'))]
red=gift[0]
lights=[mat('Fairy bulb '+str(i),h,.3,0,4) for i,h in enumerate(('FFCF5D','FF604C','5AE98E','75C1FF'))]
def obj(n,mesh,loc,mt=None,parent=None,collision=True):
 o=b.data.objects.new(n,mesh);S.collection.objects.link(o);o.parent=parent;o.location=u(loc)
 if mesh and mt:mesh.materials.append(mt)
 o['ep03_solid']=bool(collision);return o
def box(n,loc,d,mt,bv=.0,par=None,ang=0,collision=True):
 a=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
 me=b.data.meshes.new(n);me.from_pydata([u(tuple(x[i]*d[i] for i in range(3))) for x in a],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 o=obj(n,me,loc,mt,par,collision);o.rotation_euler.z=m.radians(ang)
 if bv:
  q=o.modifiers.new('Finished edge','BEVEL');q.width=bv*U;q.segments=3;q.limit_method='ANGLE'
  q=o.modifiers.new('Weighted corners','WEIGHTED_NORMAL');q.keep_sharp=True
 return o
def cyl(n,loc,r,d,mt,par=None,r2=None,axis=None,collision=False):
 if r2 is None:b.ops.mesh.primitive_cylinder_add(vertices=16,radius=r*U,depth=d*U)
 else:b.ops.mesh.primitive_cone_add(vertices=24,radius1=r*U,radius2=r2*U,depth=d*U)
 o=b.context.object;o.name=n;o.parent=par;o.location=u(loc);o.data.materials.append(mt);o['ep03_solid']=collision
 if axis:o.rotation_euler=V(axis).to_track_quat('Z','Y').to_euler()
 for p in o.data.polygons:p.use_smooth=True
 return o
def orb(n,loc,r,mt,par=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r*U)
 o=b.context.object;o.name=n;o.parent=par;o.location=u(loc);o.data.materials.append(mt);o['ep03_solid']=False
 for p in o.data.polygons:p.use_smooth=True
 return o
def text(n,body,loc,size,mt,parent=None,spacing=1.0):
 c=b.data.curves.new(n,'FONT');c.body=body;c.size=size*U;c.align_x='CENTER';c.align_y='CENTER';c.space_line=spacing;c.extrude=.00027*U;c.materials.append(mt)
 o=obj(n,c,loc,None,parent,False);o.rotation_euler.x=m.pi/2;return o
def light(n,loc,aim,energy,scale,color):
 d=b.data.lights.new(n,'AREA');d.energy=energy*U*U;d.shape='DISK';d.size=scale*U;d.color=color
 o=obj(n,d,loc,None,None,False);o.rotation_euler=(u(aim)-o.location).to_track_quat('-Z','Y').to_euler()
def floor(n,x,y,lenx,leny,board=True,matl=None):
 box(n+' joined structural support',(x,y,-.13),(lenx,leny,.235),walnut if board else matl,.015)
 if not board:return
 nrows=round(leny/.32)
 for j in range(nrows):
  l0=x-lenx/2; l1=x+lenx/2; xx=l0; off=[.0,.65,1.22][j%3]
  while xx<l1-.002:
   span=min(l1-xx,1.7-off);off=0
   box(f'{n} wood plank {j}-{xx:.3f}',(xx+span/2,y-leny/2+(j+.5)*leny/nrows,-.007),(max(.003,span-.0015),leny/nrows-.001,.018),R.choice(planks),0,collision=False);xx+=span
def surface(n,x,y,axis,w,h,bottom,matl,th=.17):
 d=(w,th,h) if axis=='X' else (th,w,h)
 return box(n,(x,y,bottom+h/2),d,matl,.005)
def wall_piece(n,x,y,axis,w,family=True):
 surface(n+' upper',x,y,axis,w,2.21,.91,forest if family else cream)
 surface(n+' low',x,y,axis,w,.91,0,ochre if family else cream)
 surface(n+' cornice',x,y,axis,w,.105,3.07,trim,.19)
 surface(n+' base',x,y,axis,w,.11,.006,trim,.205)
def window(n,x,y,w,lo,hi,wall_y=True,lit=False):
 if wall_y:
  for i,t in enumerate((x-w/2,x,x+w/2)):
   box(n+' maple stile '+str(i),(t,y,(lo+hi)/2),(.068,.20,hi-lo),trim,.005)
  for i,t in enumerate((lo,(lo+hi)/2,hi)):
   box(n+' painted rail '+str(i),(x,y,t),(w+.067,.21,.06),trim,.005)
  if lit:box(n+' illuminated panes',(x,y+.045,(lo+hi)/2),(w,.028,hi-lo),windowyellow,.005,collision=False)
def decor_gift(n,loc,sz,col=0,rib=0,angle=0):
 root=obj(n,None,loc,None,None,False);root.rotation_euler.z=m.radians(angle)
 w,d,h=sz;c=gift[col%len(gift)];j=ribbons[rib%len(ribbons)]
 box(n+'/gift carton',(0,0,h/2),(w,d,h),c,.012,root)
 bw=.14*min(w,d)
 for i,tt in enumerate((-1,1)):
  box(n+'/vertical wrap A'+str(i),(0,tt*(d/2+.005),h/2),(bw,.009,h+.008),j,.002,root,collision=False)
  box(n+'/vertical wrap B'+str(i),(tt*(w/2+.005),0,h/2),(.009,bw,h+.008),j,.002,root,collision=False)
 box(n+'/bow crossing A',(0,0,h+.007),(w+.009,bw,.009),j,.003,root,collision=False)
 box(n+'/bow crossing B',(0,0,h+.011),(bw,d+.008,.009),j,.003,root,collision=False)
 node=orb(n+'/bow knot',(0,0,h+.046),.037,j,root);node.scale=(1.32,.69,.52)
 for k,i in enumerate((-1,1)):
  node=orb(n+'/bow loop '+str(k),(i*.077,0,h+.057),.082,j,root);node.scale=(1.09,.39,.43)
 return root
def sofa(n,x,y,z,ang=0):
 d=obj(n,None,(x,y,z),None,None,False);d.rotation_euler.z=m.radians(ang)
 box(n+' wood support',(0,0,.23),(2.60,.93,.27),welt,.049,d)
 box(n+' back',(0,.38,.65),(2.67,.22,.76),couch,.067,d)
 for i,v in enumerate((-.82,0,.82)):
  box(n+' cushion '+str(i),(v,-.06,.43),(.794,.74,.17),couch,.05,d)
  box(n+' support cushion '+str(i),(v,.26,.72),(.784,.23,.51),couch,.05,d)
 for v in (-1.23,1.23):box(n+' wide arm',(v,0,.55),(.21,.93,.43),couch,.048,d)
 return d
def tree(n,x,y,z,h):
 root=obj(n,None,(x,y,z),None,None,False)
 cyl(n+' bark',(0,0,h*.22),.088,h*.44,dirt,root)
 for j in range(6):
  a=j/6;rr=.65*(1-a)+.07
  cyl(n+' tapered branch layer '+str(j),(0,0,h*(.28+.116*j)),rr,h*.39,needles[j%3],root,.015)
 for j in range(26):
  a=j*.77;z=h*(.21+j*.024)
  rr=(.69-(z/h)*.57)*1.02
  orb(n+' glass bauble '+str(j),(m.cos(a)*rr,m.sin(a)*rr,z),.034,lights[j%4],root)
 for j in range(5):
  a=m.tau*j/5
  cyl(n+' star spoke '+str(j),(m.cos(a)*.053,0,h*1.075+m.sin(a)*.060),.037,.19,gold,root,0.003,(m.cos(a),0,m.sin(a)))
 return root
# Christmas house. The hero porch is attached to this room, not a cut-only fake wall.
floor('Christmas family room',0,0,7.0,6.24)
floor('Continuous front porch',0,-4.10,6.65,1.96,False,sidewalk)
wall_piece('North center pillar',.69,3.10,'X',.55);wall_piece('North east wing',2.90,3.10,'X',1.26);wall_piece('North west wing',-2.84,3.10,'X',1.35)
for x,w in ((-1.37,1.57),(1.68,1.47)):
 surface('North wall window lower',x,3.105,'X',w,.84,0,ochre);surface('North wall window header',x,3.105,'X',w,.76,2.38,forest)
 window('Lounge north window',x,3.10,w,.84,2.38)
wall_piece('Left lounge wall',-3.47,0,'Y',6.32)
wall_piece('East lounge partial',3.47,1.55,'Y',3.12)
for x,w in ((-2.81,1.27),(2.61,1.65)):
 wall_piece('Front door wall boundary',x,-3.10,'X',w)
for x,w in ((-1.52,1.32),(1.12,1.11)):
 surface('Front picture window lower',x,-3.10,'X',w,.78,0,facade)
 surface('Front picture window header',x,-3.10,'X',w,.68,2.43,facade)
 window('Porch sidelight',x,-3.10,w,.77,2.43)
surface('Porch door head',-.19,-3.10,'X',1.37,.72,2.44,facade)
for x in (-.91,.53):box('Painted porch door jamb',(x,-3.10,1.22),(.087,.25,2.44),trim,.007)
hinge=obj('Lounge front door hinge',None,(-.865,-3.015,.018),None,None,False)
box('Cobalt porch door leaf',(.66,0,1.19),(1.32,.081,2.38),doorblue,.011,hinge)
box('Porch door lower inset',(.67,-.046,.57),(.96,.018,.72),doorblue,.005,hinge,collision=False)
cyl('Front door handle', (1.18,-.061,1.15),.038,.075,slate,hinge,None,(0,1,0))
for f,a in ((0,5),(56,5),(62,54),(100,73),(120,15),(854,18),(915,75),(1180,75)):
 hinge.rotation_euler.z=m.radians(a);hinge.keyframe_insert('rotation_euler',index=2,frame=f)
for x in (-3.07,1.78,3.10):box('Porch post',(x,-5.04,1.53),(.19,.19,3.10),trim,.012)
box('Porch canopy',(0,-4.08,3.14),(6.87,2.15,.18),trim,.01)
# Low-key ceiling panel above shot vistas. Every camera has a real room.
box('Lounge ceiling',(0,.12,3.18),(7.17,6.50,.13),sheet)
box('Midnight lounge rug',(0,-.09,.019),(4.52,3.61,.035),rug,.024,collision=False)
sofa('Lounge sofa cream two seat',(-2.77),1.31,.01,90)
table=obj('Family wrapping table physical anchor',None,(0,1.46,0),None,None,False)
box('Family wrapping table top',(0,0,.695),(2.91,1.24,.10),walnut,.022,table)
for x in (-1.28,1.28):
 for y in (-.49,.49):box('Taper profile wrapping table leg',(x,y,.35),(.087,.087,.70),walnut,.012,table)
tree('Fir holiday tree',2.37,2.14,.01,2.61)
for i,x in enumerate([-.46,.11,.76,1.22,1.64,2.03]):
 decor_gift('Tree low gifts '+str(i),(x,2.36+(i%2)*.41,.018),(.31+i*.018,.29,.31+(i%2)*.083),i,0,i*-8)
for i in range(29):
 x=-3.32+i*.232
 orb('Lounge fairy string bulb '+str(i),(x,2.955,2.935-(i%5)*.018),.026,lights[i%4])
cyl('Clock housing',(.62,2.987,2.40),.169,.040,walnut,None,None,(0,1,0))
cyl('Clock warm paper disc',(.62,2.953,2.40),.147,.014,paper,None,None,(0,1,0))
box('Clock long black pointer',(.62,2.941,2.455),(.012,.009,.115),ink,.002,ang=0,collision=False)
n=box('Clock short black pointer',(.66,2.940,2.389),(.092,.009,.012),ink,.002,collision=False);n.rotation_euler.y=m.radians(22)
# Calendar modeled pages. Tear-off day advances at the source cuts.
cal=obj('December calendar board coordinate',None,(-3.346,-.56,1.56),None,None,False);cal.rotation_euler.z=m.pi/2
box('Calendar strong paper base',(0,0,0),(.62,.022,.78),paper,.003,cal)
box('Calendar December header',(0,-.022,.300),(.616,.023,.165),red,.002,cal,collision=False)
text('December header printing','DECEMBER',(0,-.039,.3),.097,paper,cal)
text('Unwrapping Day label','UNWRAPPING\nDAY',(0,-.039,-.256),.054,red,cal,.85)
for day,a,z in [(8,0,37),(25,134,162),(13,299,306),(14,307,314),(15,315,463)]:
 o=text('Calendar removable date '+str(day),str(day),(0,-.044,.013),.222,ink,cal)
 for f,val in ((0,a!=0),(a,False),(z,False),(z+1,True)):
  o.hide_render=val;o.keyframe_insert('hide_render',frame=f)
# Stable "December 25" circular ink ring around the date. No extraneous brand.
ring=b.data.curves.new('Calendar red circular ink','CURVE');ring.dimensions='3D';ring.bevel_depth=.007*U;ring.bevel_resolution=2
p=ring.splines.new('POLY');p.points.add(47)
for i,w in enumerate(p.points):
 a=m.tau*i/48;w.co=(*u((.175*m.cos(a),-.048,.015+.169*m.sin(a))),1)
p.use_cyclic_u=True;ring.materials.append(red);obj('Calendar red circle',ring,(0,0,0),None,cal,False)
# Closet set, physically connected walls and hinged cupboard doors; separate screen geography.
C=11.3
floor('Cream closet',C,.10,5.02,4.71)
wall_piece('Closet ivory rear wall',C,2.42,'X',5.08,False)
wall_piece('Closet ivory left wall',C-2.48,.09,'Y',4.75,False)
wall_piece('Closet ivory right wall',C+2.48,.09,'Y',4.75,False)
box('Closet blue rug',(C,.09,.015),(2.61,2.25,.03),closetrug,.027,collision=False)
cab=obj('Walnut dressing cupboard datum',None,(C,1.69,0),None,None,False)
box('Closet solid cupboard back',(0,.49,1.3),(2.18,.13,2.58),brown,.015,cab)
for t in (-1,1):box('Closet outer side '+str(t),(t*1.035,0,1.25),(.14,.95,2.50),walnut,.015,cab)
for i,z in enumerate((.11,.69,1.22,1.78,2.28,2.52)):
 box('Closet visible shelf '+str(i),(0,.05,z),(1.99,.84,.10),brown,.013,cab)
 if i not in (1,3,5):
  for j in range(3):
   box('Closet clean folded textile',(j*.35-.34,.22,z+.073),(.29,.39,.06),[closetrug,rug,ochre][j],.02,cab,collision=False)
for side in (-1,1):
 door=obj('Closet heavy hinge '+str(side),None,(side*1.03,-.455,.025),None,cab,False)
 box('Closet matching folding door '+str(side),(-side*.513,0,1.225),(1.02,.13,2.45),walnut,.015,door)
 box('Closet cabinet inset field',(-side*.513,-.074,1.225),(.84,.02,2.09),brown,.007,door)
 cyl('Closet cabinet pull',(-side*.88,-.10,1.12),.032,.086,slate,door,None,(0,1,0))
 for f,a in ((0,0),(335,0),(353,79),(410,79),(416,25),(429,72),(449,72),(1180,72)):
  door.rotation_euler.z=m.radians(side*a);door.keyframe_insert('rotation_euler',index=2,frame=f)
# Same neighborhood continuous front walk. Only two extra visible building facades, no town pre-map.
box('Yard under family porch and neighbors',(-8.8,-7.45,-.10),(31.3,8.43,.183),grass,.028)
box('Neighborhood front concrete path',(-8,-8.30,.001),(33.0,.94,.042),sidewalk,.013)
box('Neighborhood street lip',(-8,-9.13,-.020),(33.0,.67,.125),sidewalk,.011)
box('Neighborhood road',(-8,-12.33,-.12),(33.0,5.91,.173),road)
for n,x,y in [('World delivery neighbor A',-8.0,-3.22),('World delivery neighbor B',-14.3,-3.22)]:
 box(n+' framing body',(x,y+.67,1.58),(4.43,3.15,3.17),facade,.024)
 box(n+' broad raised portico',(x,y-.86,.136),(3.52,2.04,.27),sidewalk,.027)
 for xoff in (-1.65,1.65):box(n+' porch pillar',(x+xoff,y-1.38,1.495),(.19,.19,2.52),trim,.013)
 for k,dz in ((-1,-18),(1,18)):
  o=box(n+' painted main roof',(x+k*1.19,y+.57,3.53),(2.57,3.91,.20),roofmat,.021);o.rotation_euler.y=m.radians(k*19)
  o=box(n+' visible awning',(x+k*.94,y-1.18,2.66),(2.18,1.54,.12),roofmat,.02);o.rotation_euler.y=m.radians(k*16)
 box(n+' entrance trim',(x-.55,y-.936,1.35),(1.12,.10,2.14),brick,.021)
 box(n+' inner panel',(x-.55,y-.998,1.35),(.91,.07,1.95),doorblue,.018)
 window(n+' good light',x+.84,y-.98,1.11,1.04,1.98,True,True)
 for i in range(3):
  box(n+' support stair tread '+str(i),(x,y-1.97-i*.185,.238-.061*i),(2.56,.25,.145),sidewalk,.016)
 tree(n+' background evergreen',x+2.58,y+.32,0,2.38)
# Distinct small tree by the outgoing mailbox.
tree('Mailbox frame evergreen',-2.38,-6.78,0,2.37)
for x in (-2.58,1.40):
 box('Connected walk edge',(x,-6.27,.016),(1.3,.63,.042),sidewalk,.012)
# Active prop anchor map. Actual licensed props/actor attachments are inserted by stage_native.
anchors={
 'source_slippers_on_shelf':(C+.31,1.42,.75),
 'source_mailbox':(-1.04,-6.27,.008),
 'returned_mom_grip':(-.45,-.98,1.28),
 'world_globe':(24.3,2.1,2.50),
 'mom_gift_opening_center':(-.30,-.88,.035),
 'return_slippers_floor_fan':(-.14,-.75,.033),
 'wrapping_red_carton_center':(.40,-.21,.034),
 'wrapping_day_raise_sign':(.63,.08,2.60)
}
for k,v in anchors.items():obj('Anchor — '+k,None,v,None,None,False)
# Earth is a real rotating 3-D ball with official NASA surface imagery if available.
world=mat('NASA Blue Marble Earth', '2E75AC',.45,None or 0)
if earth.is_file():
 image=b.data.images.load(str(earth.resolve()));image.pack()
 n=world.node_tree.nodes.new('ShaderNodeTexImage');n.image=image
 bs=world.node_tree.nodes.get('Principled BSDF');world.node_tree.links.new(n.outputs['Color'],bs.inputs['Base Color']);world.node_tree.links.new(n.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.78
G=orb('Worldwide rotating rounded globe',anchors['world_globe'],1.15,world)
for f,a in [(0,0),(463,-35),(511,68),(892,148),(916,207),(1180,211)]:
 G.rotation_euler.z=m.radians(a);G.keyframe_insert('rotation_euler',index=2,frame=f)
for j in range(12):
 a=m.tau*j/12
 o=decor_gift('World mail graphic parcel '+str(j),(24.3+m.cos(a)*1.46,2.10+m.sin(a)*1.46,2.31+.91*m.sin(a*2)),(.145,.15,.15),j,0,15*j)
 for f,delta in [(463,-.68),(489,0),(511,.5),(891,1.8),(916,2.38)]:
  o.location=u((24.3+m.cos(a+delta)*1.54,2.10+m.sin(a+delta)*1.48,2.20+.92*m.sin(a*2+delta)))
  o.keyframe_insert('location',frame=f)
# Lighting continuity per physical zone.
S.world=b.data.worlds.new('Blue dusk above green family house');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.21,.29,.41,1);bg.inputs['Strength'].default_value=.32
light('Family honey ceiling softbox',(.10,.48,3.05),(0,1,1),420,4.48,(1,.88,.72))
light('Family window wash',(-1.55,2.84,2.03),(0,-1,1),240,1.80,(.77,.88,1))
light('Family soft reading edge',(2.91,-1.39,2.25),(0,1.08,1.2),110,2.44,(1,.80,.64))
light('Closet frosted ceiling',(C,-.1,2.92),(C,1.22,1.1),265,3.15,(1,.93,.84))
light('Closet off-camera daylight',(C-.3,-2.29,2.62),(C,1.58,1.17),70,2.20,(.82,.91,1))
light('Porch indirect fill',(0,-6.40,2.63),(-.31,-3.05,1.10),255,4.1,(.80,.90,1))
light('Neighbor afternoon bounce',(-11.50,-7.81,3.71),(-10,-4.8,.91),477,6.23,(1,.93,.83))
light('Earth inset soft key',(23.9,-.53,4.4),(24.3,2.1,2.65),155,3.0,(.84,.92,1))
sun=b.data.lights.new('Late afternoon broad sun','SUN');sun.energy=1.17;sun.angle=m.radians(19)
ob=obj('Late afternoon broad sun',sun,(0,0,0),None,None,False);ob.rotation_euler=(RAD if False else m.radians(24),m.radians(-30),m.radians(-57))
# Exact source cuts converted to output ordinals: round half up, never 60/30 integer truncation.
# Story intent, shot targets and focal work have independently authored geometric staging.
shots=[
(0,'table_family_hook',(2.33,-1.67,2.50),(0,1.43,1.02),35,'family around holiday wrapping station'),
(17,'narrator_marks_calendar',(-1.67,-1.19,1.45),(-3.02,-.56,1.43),36,'daily exchange setup; timer readable'),
(37,'narrator_wraps',(.25,-.18,1.73),(0,1.42,1.39),44,'hands close around actual wrapped gift'),
(62,'stranger_front_door',(.50,-4.84,1.65),(-.41,-3.15,1.20),39,'doorway exchange between different actors'),
(102,'redhead_carries_wrapped_blue',(.66,-2.24,1.54),(-.30,-.50,1.24),41,'keeping a sealed present'),
(134,'dec_25_reveal',(-1.66,-.596,1.56),(-3.346,-.562,1.56),53,'December 25 readable answer'),
(164,'mom_scarf_wrap',(-.68,-.35,1.65),(-.38,1.45,1.32),43,'soft scarf folds into present'),
(191,'grandma_sock_setup',(1.46,-.18,1.72),(1.02,1.41,1.30),43,'old woman takes out socks'),
(214,'grandma_sock_insert',(1.18,-.24,1.73),(1.09,1.43,1.29),49,'pair before box comes up'),
(231,'brother_sandwich',(.37,-.27,1.56),(0,1.45,1.15),42,'younger distinct boy presents sandwich joke'),
(265,'dad_mystery_parcel',(1.02,-.67,1.84),(.72,1.38,1.44),44,'muscular burgundy Dad blue parcel'),
(299,'calendar_days_advance',(-1.73,-.57,1.55),(-3.346,-.56,1.56),43,'calendar pages move quickly'),
(314,'every_day_wrap_montage',(1.48,-.83,1.76),(.60,1.42,1.21),36,'family repetitions with different gifts'),
(334,'mom_opens_closet',(C+1.50,-1.18,1.53),(C-.42,1.41,1.25),35,'door and hand share same physical volume'),
(364,'empty_closet_mom_reaction',(C+1.47,-.77,1.61),(C-.54,.52,1.25),48,'mom realizes the shelf is empty'),
(393,'mom_all_gone',(C+.08,-1.65,1.58),(C-.29,.57,1.31),40,'vacant cupboard visible over shoulder'),
(416,'dad_flashback_cupboard',(C+1.10,-1.25,1.67),(C-.42,1.31,1.36),42,'same cabinet Dad takes the intended pair'),
(446,'dad_mailbox',(-.52,-7.68,1.63),(-1.08,-6.13,1.20),39,'hand sends blue wrapped gift through real mailbox hatch'),
(464,'globe_outgoing',(24.20,-1.26,2.53),(24.30,2.12,2.52),36,'worldwide gift route visual'),
(511,'dad_holiday_sign',(1.58,-2.14,1.72),(.63,.14,1.86),39,'Dad happy in foreground, Mom astonished'),
(547,'redhead_calls_out_dad',(.19,-1.89,1.59),(-.18,.20,1.24),43,'head reacts before accusation'),
(580,'slipper_by_couch',(-.80,-.84,1.64),(-2.19,1.13,.73),48,'tiny unchanged pink prop readable'),
(620,'dad_and_redhead_accusation',(1.06,-2.13,1.64),(-.30,.19,1.38),39,'son and muscular Dad staging'),
(643,'unwrapping_day_wide',(1.33,-2.65,2.18),(-.03,.01,1.01),36,'several presents split by character'),
(692,'mom_opens_first_gift',(1.22,-1.87,1.93),(-.45,-.52,.95),44,'first blue gift opens with separation'),
(726,'slipper_shock_hold',(.72,-1.35,1.61),(-.46,-.43,1.42),48,'raised slipper and visible face'),
(740,'slipper_joy_softens',(.60,-1.31,1.64),(-.44,-.43,1.42),48,'shock becomes delight—not two identities'),
(766,'another_slipper',(.88,-1.74,1.73),(-.43,-.36,1.27),40,'serial gifts but stable room'),
(779,'another_gift_insert',(.69,-1.61,1.66),(-.40,-.39,1.31),43,'visible open second parcel'),
(791,'stranger_neighbor_a',(-6.83,-6.10,1.54),(-8.49,-5.18,1.20),38,'same gift chain beyond their house'),
(817,'stranger_neighbor_b',(-13.16,-6.23,1.55),(-14.78,-5.18,1.20),38,'different neighbor supports reversal'),
(856,'neighbors_moms_cheer',(-11.91,-7.70,1.65),(-13.59,-5.44,1.17),34,'several recipients react as part of gag'),
(891,'globe_returns',(24.21,-1.25,2.62),(24.31,2.11,2.49),36,'gifts return around same world'),
(915,'returns_at_same_home',(1.04,-6.36,1.66),(-.21,-3.51,.99),35,'door and real parcel accumulation'),
(939,'mom_by_slipper_pile',(1.24,-2.65,1.84),(-.41,-.24,1.12),38,'international slippers around Mom'),
(974,'close_flags_and_slippers',(.69,-1.27,1.15),(-.17,-.65,.24),44,'distinct slippers and colored flags'),
(1012,'dad_hides_in_present_pile',(1.74,-2.04,1.55),(.47,.06,1.24),43,'bow arrives on Dad, not a new actor'),
(1051,'mom_wraps_dad',(1.83,-2.08,1.69),(.40,-.04,1.31),38,'upward box mechanics, head remains above rim'),
(1083,'readable_dec31_tag',(.76,-2.31,1.49),(.43,-.18,1.17),40,'near-on-axis tag plus face, no side skew'),
(1126,'redhead_closes_to_camera',(.52,-2.65,1.65),(-.50,-.70,1.32),46,'Redhead close; Dad with tag stays behind'),
(1175,'closing_flash_hold',(.52,-2.65,1.65),(-.50,-.70,1.32),46,'short final source punctuation')]
for i,(f,n,eye,t,lens,why) in enumerate(shots):
 d=b.data.cameras.new(n+' lens');d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.06*U;d.clip_end=42*U
 c=obj('Camera '+n,d,eye,None,None,False);c.rotation_mode='QUATERNION';c['cause']=why
 for k in (0,1):
  c.location=u(eye).lerp(u(t),k*(.025 if 'hold' in n else .041));c.rotation_quaternion=(u(t)-c.location).to_track_quat('-Z','Y')
  frame=f if not k else (shots[i+1][0]-1 if i+1<len(shots) else 1180)
  c.keyframe_insert('location',frame=frame);c.keyframe_insert('rotation_quaternion',frame=frame)
 for fc in c.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 M=S.timeline_markers.new(n,frame=f);M.camera=c
 if f==0:S.camera=c
S.frame_set(0);S['ep03_active_source']='Dad gave away Mom’s SLIPPERS, 2361@60 to 1181@30'
S['ep03_native_scope']='selfbuilt-sets-and-draft-cameras; no actor or render approval'
S['ep03_epoch']='replacement-v11'
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
out.with_suffix('.json').write_text(json.dumps({'scope':S['ep03_native_scope'],'objects':len(S.objects),'earth_map_loaded':earth.is_file(),'frames':1181,'shot_starts':[{ 'frame':f,'camera':n,'lens_mm':l,'reason':r} for f,n,e,t,l,r in shots]},indent=2)+'\n')
print('replacement native sets only',len(S.objects),'objects',len(shots),'cameras')
