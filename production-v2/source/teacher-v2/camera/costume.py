"""Object-slot art direction. Run in Blender after the canonical rigs, skin and MISC are posed."""
import bpy, numpy as np, json
from pathlib import Path
from functools import lru_cache
P=Path(__file__).parent
# Base, contrasting yarn, accent, pattern. Never address Lead or any head.
LOOK={
 'Davis':('992944','611833','FFC24A','blazer'),
}
PUPILS={'Orange','Redhead','Brunette','LeftStudent','Sport','BlondDark','BlondWhite','Nerd','CatBlack','AuburnPlaid','SkyBlue'}
BOOKS=dict(zip(('ALGEBRA','GEOMETRY','CALCULUS','MATH 2','STATS','TRIG','NUMBERS'),
 ('2E537B','BD5343','168888','9E4970','4452A1','C07818','197776')))
def rgb(h):return np.array(list(bytes.fromhex(h)),np.float32)
def linear(x):
 a=np.clip(x/255.,0.,1.)
 return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
@lru_cache(None)
def textile(role,part,hand=None):
 main,second,trim,style=LOOK[role]
 y,x=np.indices((640,960),dtype=np.float32)
 front=(x<320)&(y<320);top=(x>=320)&(y>=320)
 u=(x%320+.5)/320;v=(y%320+.5)/320
 dx=np.abs(u-.5)
 a=np.empty((640,960,3),np.float32);a[:]=rgb(main)
 def ink(sel,col):a[sel]=rgb(col)
 def button(cx,cy,r,col):ink(front&((u-cx)**2+(v-cy)**2<r*r),col)
 if part=='leg':
  a[:]=rgb('45536B')
  ink((v>.88)&~top,'263446')
  ink((u<.025)&~top,'364358')
  ink((v<.038)&~top,'394862')
  ink(front&(v>.087)&(v<.104)&(u<.46),'64758D')
  ink((x>=640)&(y>=320),'192531')
 elif part=='arm':
  ink((v>.55)&(v<.635)&~top,second)
  ink((v>=.635)&(v<.73)&~top,'FEF5DC')
  ink((v>.575)&(v<.591)&~top,'D49446')
  button(.785,.672,.022,'C47524')
 elif style=='blazer':
  # Tailored burgundy blazer with notched lapels and ivory shirt, no sweater.
  ink((v>.96)&~top,'711D36')
  ink((dx<.009)&front,'52172C')
  ink(front&(v<.61)&(dx<(.61-v)*.55),second)
  edge=v+dx*2.06
  ink(front&(edge<.67),'B7465A')
  ink(front&(edge<.625),second)
  ink(front&(v>.105)&(v<.238)&(dx>.206+np.abs(v-.16)*1.44),main)
  ink(front&(edge<.492),'FFFAE8')
  ink(front&(v<.11)&(dx<.19)&(dx<.075+v*.92),'E1D5C8')
  ink(front&(v>.043)&(v<.155)&(dx<.091-.28*v),'DD8121')
  ink(front&(v>.058)&(v<.139)&(dx<.085-.27*v),trim)
  ink(front&(v>=.153)&(dx<.025+v*.123)&(edge<.478),trim)
  ink(front&(v>=.153)&(dx<.025+v*.123)&(edge<.478)&(((v+.62*u)*8)%1<.18),'D47919')
  ink(front&(u>.717)&(u<.925)&(v>.39)&(v<.48)&(v>.3+np.abs(u-.832)*.68),'FFF2CC')
  ink(front&(u>.693)&(u<.943)&(v>.448)&(v<.493),second)
  ink(front&(u>.693)&(u<.943)&(v>.448)&(v<.458),'D48855')
  ink(front&(dx>.22)&(dx<.45)&(v>.74)&(v<.783),'761A37')
  for cy in [.661,.837]:
   button(.502,cy,.035,'461726');button(.502,cy-.005,.026,'F5B94B');button(.496,cy-.013,.011,'FFE48A')
 # Low-contrast knit ribs, steady in garment UV coordinates.
 a*= (1.+.013*np.sin(2.37*x)+.009*np.sin(1.75*y)+.011*np.sin(.125*x+.16*y))[:,:,None]
 pix=np.ones((640,960,4),np.float32);pix[:,:,:3]=linear(a[::-1])
 if hand is not None:
  skin=((v>=.73)&~top)|((x>=640)&(y>=320))
  pix[skin[::-1],:3]=hand
 im=bpy.data.images.new('JAX textile '+role+' '+part,width=960,height=640,alpha=True,float_buffer=True)
 im.pixels.foreach_set(pix.ravel());im.update()
 return im
def sleeves(s):
 # Use the actual skin swatch from the unmodified pose-controlled arm for each pallor state.
 for side in ['Left','Right']:
  o=s.objects.get('Davis | '+side+' Arm')
  if not o:continue
  src=o.data.materials[0].node_tree.nodes.active.image
  key='JAX sleeve '+src.name
  m=bpy.data.materials.get(key)
  if not m:
   idx=(int(src.size[1]*.535)*src.size[0]+int(src.size[0]*.165))*4
   hand=np.asarray(src.pixels[idx:idx+3],np.float32)
   if not src.is_float:hand=linear(hand*255)
   m=o.data.materials[0].copy();m.name=key
   node=next(z for z in m.node_tree.nodes if z.type=='TEX_IMAGE')
   node.image=textile('Davis','arm',tuple(hand));m.node_tree.nodes.active=node
  slot=o.material_slots[0]
  if slot.material!=m:slot.link='OBJECT';slot.material=m
def setup(s):
 sleeves(s)
 if s.get('jax_tailored'):return
 protected={o.name:tuple(m.material.as_pointer() if m.material else 0 for m in o.material_slots) for o in s.objects if o.name.startswith('Lead ') or ' | Head' in o.name or o.name.startswith('Wearable ')}
 changed=[]
 def bind(o,m):
  assert o.name not in protected
  slot=o.material_slots[0];slot.link='OBJECT';slot.material=m
  changed.append([o.name,m.name])
 def solid(o,h):
  if not o.material_slots or not o.material_slots[0].material:return
  m=o.material_slots[0].material.copy();m.name='JAX enamel '+h
  val=tuple(linear(rgb(h)))+(1.,);m.diffuse_color=val
  if m.use_nodes:
   for node in m.node_tree.nodes:
    if node.type=='BSDF_PRINCIPLED':node.inputs['Base Color'].default_value=val
  bind(o,m)
 for o in list(s.objects):
  name=o.name
  if o.type!='MESH' or name in protected:continue
  r,sep,part=name.partition(' | ')
  if r in LOOK and (part=='Torso' or (r=='Davis' and part in ('Left Leg','Right Leg'))):
   m=o.material_slots[0].material.copy();m.name='JAX '+r+' '+part
   node=next(z for z in m.node_tree.nodes if z.type=='TEX_IMAGE')
   node.image=textile(r,'torso' if part=='Torso' else 'leg')
   m.node_tree.nodes.active=node;bind(o,m)
  elif r in PUPILS and part=='Torso' and o.material_slots:
   # Keep each original V1 print, neckline, hue and cut. Mute vivid dyes only.
   original=o.material_slots[0].material
   if not original or not original.use_nodes:continue
   m=original.copy()
   node=next((z for z in m.node_tree.nodes if z.type=='TEX_IMAGE' and z.image),None)
   if not node:continue
   src=node.image
   im=src.copy()
   buf=np.empty(len(src.pixels),np.float32)
   src.pixels.foreach_get(buf)
   pix=buf.reshape(-1,4)[:,:3]
   gray=pix@np.array([.2126,.7152,.0722],np.float32)
   pix[:]=pix*.88+gray[:,None]*.12
   im.pixels.foreach_set(buf);im.update()
   m.name='V1 soft '+r;node.image=im;m.node_tree.nodes.active=node;bind(o,m)
  elif name.startswith('Mic pack rectangular matte case'):solid(o,'13616D')
  elif name.startswith('Mic pack antenna'):solid(o,'22364C')
  elif name.startswith('Silver cable pull tab'):solid(o,'FFD881')
  elif name.startswith('Book hard cover'):
   key=(o.parent.name if o.parent else '').split('.')[0].replace('Book ','')
   solid(o,BOOKS.get(key,'246288'))
  elif 'notebook' in name.lower() and not name.startswith('Lead'):
   solid(o,['DE735A','147673','9561BF','DDA32E'][sum(name.encode())%4])
 assert all(tuple(m.material.as_pointer() if m.material else 0 for m in s.objects[n].material_slots)==ids for n,ids in protected.items())
 if 'Davis | Torso' in s.objects:assert any(n=='Davis | Torso' for n,_ in changed)
 with open(P/'costume.jsonl','a') as f:f.write(json.dumps(dict(changed=changed,protected=sorted(protected)))+'\n')
 s['jax_tailored']=True
 bpy.context.view_layer.update()
