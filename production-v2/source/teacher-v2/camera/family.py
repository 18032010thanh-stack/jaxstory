"""Jax Family b4cb036, Astra PA10 books and native Redhead character handoff."""
import bpy as b, math, json, numpy as np
from mathutils import Vector as V, Matrix
from pathlib import Path
from vi_scene import translate,hardware,swiss_grade,block_style,style_check
P=Path(__file__).parent
audit=json.loads((P/'replay/teacher/cast_c1/Teacher_Cast_C6_look_audit.json').read_text())['asset_set']
order='Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue Redhead Davis Principal'.split()
def recast():
    roots=[next(o for o in S.objects if o.get('cast_id')==audit[r]['id']) for r in ('Lead','Redhead')]
    def swap(a,z,attr):
        x=getattr(a,attr).copy()
        y=getattr(z,attr).copy()
        setattr(a,attr,y)
        setattr(z,attr,x)
    swap(*roots,'matrix_world')
    def part(role,k):return b.data.objects[role+' | '+k]
    for k in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:
        swap(part('Lead',k).parent,part('Redhead',k).parent,'matrix_basis')
    swap_face=[part(r,'Head').active_material.node_tree.nodes.active for r in ('Lead','Redhead')]
    a,z=swap_face
    a.image,z.image=z.image,a.image
    b.context.view_layer.update()
def books():
    old=[o for o in S.objects if o.name.startswith('Book hard cover') and o.parent and o.parent.name.startswith('Book ')]
    if not old:return
    desk=old[0].parent.parent
    slab=next(o for o in desk.children if 'desktop' in o.name)
    z=max((slab.matrix_local@V(v)).z for v in slab.bound_box)
    for cover in old:
        parent=cover.parent
        for ob in list(parent.children_recursive)+[parent]:ob.hide_render=True
    def mat(c):
        m=b.data.materials.new('School '+c)
        m.diffuse_color=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        return m
    ivory=mat('fff3d5')
    gilt=mat('ffc96b')
    ink=mat('183354')
    def place(o,p,m):
        o.parent=root
        o.location=p
        o.data.materials.append(m)
    def box(name,p,size,m,r=.005):
        b.ops.mesh.primitive_cube_add(size=1)
        o=b.context.object
        o.name=name
        for v in o.data.vertices:v.co=V([a*d for a,d in zip(v.co,size)])
        place(o,p,m)
        mod=o.modifiers.new('Soft binding','BEVEL')
        mod.width=r
        mod.segments=3
    font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    for i,(title,col,w,d,h,angle) in enumerate([('ALGEBRA','203e69',1.12,.91,.30,-2),('PHYSICS','b94c39',1.06,.84,.26,4),('SCIENCE','167778',1.09,.87,.29,-4),('MATH','315888',1.01,.81,.24,3)]):
        root=b.data.objects.new('Westview '+title,None)
        S.collection.objects.link(root)
        root.parent=desk
        root.location=(-.899+.015*(i%2),.018,z)
        root.rotation_euler.z=math.radians(angle)
        cloth=mat(col)
        for height in (.014,h-.014):box('Cloth cover',(0,0,height),(w,d,.028),cloth,.011)
        box('Paper',(0,.008,h/2),(w-.045,d-.061,h-.056),ivory)
        box('Binding',(0,-d/2+.022,h/2),(w,.066,h),cloth,.024)
        for j in range(1,5):
            box('Leaf edge',(w/2-.022,0,.028+(h-.056)*j/5),(.003,d-.08,.004),mat('d3af82'),.001)
        for x in (-w/2+.064,w/2-.064,w/2-.097):
            box('Foil',(x,-d/2-.012,h/2),(.015,.005,h-.05),gilt,.002)
        def label(t,p,sz,top=False):
            cr=b.data.curves.new(t,'FONT')
            cr.body=t;cr.font=font;cr.align_x='CENTER';cr.align_y='CENTER';cr.size=sz;cr.extrude=.001
            ob=b.data.objects.new(t,cr);S.collection.objects.link(ob)
            place(ob,p,ivory)
            if not top:ob.rotation_euler.x=math.pi/2
        label(title,(.005,-d/2-.015,h/2),.127 if i!=3 else .155)
        if i==3:
            box('Top band',(0,-.30,h+.002),(w-.025,.043,.004),gilt)
            label('MATH',(0,.08,h+.004),.235,True)
            label('WESTVIEW',(0,-.13,h+.004),.075,True)
        if i in (0,2):
            box('Ribbon',(w/2-.017,.11,h*.42),(.14,.085,.009),gilt)
        z+=h
    b.context.view_layer.update()

def setup(scene):
 global S
 S=scene
 if S.get('family39'):return
 S['family39']=True
 changed=[]
 swiss_grade(S)
 if S.objects.get('Lead | Head') and S.objects.get('Redhead | Head'):books()
 for i,role in enumerate(order):
  for part,key in [('Torso','body'),('Left Arm','arm'),('Right Arm','arm')]+([('Left Leg','L'),('Right Leg','R')] if role=='Redhead' else []):
   ob=S.objects.get(role+' | '+part)
   if not ob or not ob.active_material:continue
   m=ob.active_material.copy()
   node=next((x for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image),None)
   if not node:continue
   src=node.image
   im=b.data.images.load(str(P/'cloth'/f'{i}-{key}.png'))
   if key=='arm':
    a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a)
    buf=a.reshape(640,960,4)
    idx=4*(int(src.size[1]*.535)*src.size[0]+int(src.size[0]*.165))
    skin=tuple(src.pixels[idx:idx+3])
    buf[320:366,:,:3]=skin;buf[:46,:320,:3]=skin;buf[:320,640:,:3]=skin
    im.pixels.foreach_set(a);im.update()
   node.image=im;m.node_tree.nodes.active=node
   slot=ob.material_slots[0];slot.link='OBJECT';slot.material=m
   changed.append((ob.name,im.name))
 for o in list(S.objects):
  if o.type=='FONT':
   translate(o)
   o.scale.x*=-1
   if o.data.align_x in ('LEFT','RIGHT'):
    o.data=o.data.copy();o.data.align_x='LEFT' if o.data.align_x=='RIGHT' else 'RIGHT'
  if o.name.startswith(('Wearable live light','Wearable red inset')):continue
  if o.name.startswith(('Mic pack rectangular','Mic pack antenna','Silver cable pull tab','Wearable live light','Wearable red inset')) and o.active_material:
   m=o.active_material.copy()
   m.diffuse_color= ((.016,.081,.106,1) if 'rectangular' in o.name else (.014,.028,.05,1) if 'antenna' in o.name else (.95,.54,.16,1) if 'Silver' in o.name else (1,.009,.003,1))
   slot=o.material_slots[0];slot.link='OBJECT';slot.material=m
   changed.append((o.name,m.name))
   if 'rectangular' in o.name:
    mod=o.modifiers.new('Soft shell edge','BEVEL');mod.width=.014;mod.segments=4
 hardware(S)
 block_style(S,order)
 with open(P/'costume.jsonl','a') as out:out.write(json.dumps(dict(changed=changed))+'\n')
 b.context.view_layer.update()
def perform(s,n,f):
 global S
 S=s
 style_check(s,order)
 if n in (12,20) and "teacher_pallor_source_arm_map" in s:
  step=int(s["teacher_current_pallor_step"])
  if s.get("dye_step")!=step:
   s["dye_step"]=step
   src=b.data.images[json.loads(s["teacher_pallor_source_arm_map"])[str(step)]]
   idx=4*(int(src.size[1]*.535)*src.size[0]+int(src.size[0]*.165))
   for side in ("Left","Right"):
    im=s.objects["Davis | "+side+" Arm"].active_material.node_tree.nodes.active.image
    a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);buf=a.reshape(640,960,4)
    skin=tuple(src.pixels[idx:idx+3]);buf[320:366,:,:3]=skin;buf[:46,:320,:3]=skin;buf[:320,640:,:3]=skin
    im.pixels.foreach_set(a);im.update()
 if not (s.objects.get('Lead | Head') and s.objects.get('Redhead | Head')):return
 recast()
 restore=[]
 if n==0:
  root=next(o for o in s.objects if o.get('cast_id')==audit['Redhead']['id'])
  for k in ['Left Leg','Right Leg']:
   joint=s.objects['Redhead '+k];restore.append((joint,joint.matrix_basis.copy()))
   joint.rotation_mode='QUATERNION';joint.rotation_quaternion=(1,0,0,0)
  b.context.view_layer.update()
  low=min((o.matrix_world@V(q)).z for o in [s.objects['Redhead | Left Leg'],s.objects['Redhead | Right Leg']] for q in o.bound_box)
  restore.append((root,root.matrix_basis.copy()))
  root.location.z+=.01-low
  root.location.y+=.24
  for ob in s.objects:
   if ob.name.lower().startswith('lead chair'):ob.hide_render=True
  b.context.view_layer.update()
 return restore
def undo(restore):
 if restore is None:return
 for ob,mat in restore:ob.matrix_basis=mat
 b.context.view_layer.update();recast()
