"""Object-slot art direction. Run in Blender after the canonical rigs, skin and MISC are posed."""
import bpy, numpy as np, json
from pathlib import Path
from functools import lru_cache
P=Path(__file__).parent
# Base, contrasting yarn, accent, pattern. Never address Lead or any head.
LOOK={
 'Davis':('344F9F','628ACA','FFB63A','oxford'),
 'Orange':('167F82','FCF0D6','FFD15B','varsity'),
 'Redhead':('4A3875','C8B5F5','FDE697','rugby'),
 'Brunette':('DB6571','FFF1D4','953250','knit'),
 'LeftStudent':('247F9A','D3EFF2','FFE287','varsity'),
 'Sport':('117F7B','F9EAB7','F9B740','rugby'),
 'BlondDark':('CF542F','FFD387','352E59','varsity'),
 'BlondWhite':('7563B8','FFF1CA','45398D','knit'),
 'Nerd':('E49928','FFEDBC','363263','oxford'),
 'CatBlack':('4275AE','B8E8E1','143558','rugby'),
 'AuburnPlaid':('8F4260','E2938D','FED98C','knit'),
 'SkyBlue':('327975','C9EDC1','FFBC53','varsity')}
BOOKS=dict(zip(('ALGEBRA','GEOMETRY','CALCULUS','MATH 2','STATS','TRIG','NUMBERS'),
 ('2E537B','BD5343','168888','9E4970','4452A1','C07818','197776')))
def rgb(h):return np.array(list(bytes.fromhex(h)),np.float32)
def linear(x):
 a=np.clip(x/255.,0.,1.)
 return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
@lru_cache(None)
def textile(role,part):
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
 elif style=='oxford':
  # Three-colour Argyle intarsia with twin diagonal yarn lines.
  g=2.65 if role=='Davis' else 3.2
  xx=(u-.5)*g;yy=(v-.535)*g
  diamond=np.abs(xx-np.round(xx))+np.abs(yy-np.round(yy))
  ink((diamond<.465)&(v>.23)&(v<.87)&~top,second)
  ink((diamond>.54)&(v>.23)&(v<.87)&~top,'263F84' if role=='Davis' else 'C47B25')
  stripe=(np.abs((xx+yy)%1-.08)<.011)|(np.abs((xx-yy)%1-.92)<.011)
  ink(stripe&(v>.235)&(v<.87)&~top,'BBD8FA' if role=='Davis' else 'FFF2BC')
  ink((v>.884)&~top,'223C7D' if role=='Davis' else '98502E')
  ink((v>.903)&(v<.921)&~top,second)
  ink((v>.94)&(v<.951)&~top,'FAE5AB')
  edge=v+1.49*dx
  ink(front&(edge<.448),'1A305E')
  ink(front&(edge<.42),'EDDCB7')
  ink(front&(edge<.401),main)
  ink(front&(edge<.37),'FDF9ED')
  ink(front&(edge<.37)&(v<dx*.61+.041),'CCDDF3')
  ink(front&(dx<.039+.092*v)&(v>.081)&(edge<.367),'DD7823' if role=='Davis' else trim)
  ink(front&(dx<.032+.09*v)&(v>.081)&(edge<.353),trim)
  ink(front&(dx<.072-.21*(v-.044))&(v>.044)&(v<.148),trim)
  ink(front&(dx<.056)&(v>.14)&(v<.153),'C57020' if role=='Davis' else '232749')
  ink(front&(dx<.052)&(v>.242)&(v<.261),'FFE09A')
 elif style=='varsity':
  ink(front&(dx<.15),second)
  ink(front&(dx>.15)&(dx<.177),trim)
  ink(front&(dx>.177)&(dx<.19),'203445')
  ink((v>.87)&~top,second);ink((v>.91)&(v<.94)&~top,main)
  for h in [.26,.46,.66,.8]:button(.297,h,.016,'FBF3D8')
  button(.795,.31,.092,'253450');button(.795,.31,.078,trim);button(.795,.31,.055,main)
  ink(front&(np.abs(u-.795)+np.abs(v-.31)<.038),'FFF9CC')
 elif style=='rugby':
  ink((v>.285)&(v<.555)&~top,second)
  ink((v>.32)&(v<.35)&~top,trim)
  ink((v>.79)&(v<.82)&~top,second)
  ink(front&((v+dx)<.24),trim);ink(front&(dx<.026)&(v<.245),'FAF5E3')
  button(.50,.175,.012,'303669')
  button(.75,.44,.065,main);button(.75,.44,.042,trim)
 else:
  ink(((v*5)%1<.215)&~top,second)
  ink(((v*5)%1>.90)&~top,trim)
  ink(front&(dx*dx+(v+.07)**2<.052),trim)
  ink(front&(dx*dx+(v+.07)**2<.031),second)
 # Low-contrast knit ribs, steady in garment UV coordinates.
 a*= (1.+.013*np.sin(2.37*x)+.009*np.sin(1.75*y)+.011*np.sin(.125*x+.16*y))[:,:,None]
 pix=np.ones((640,960,4),np.float32);pix[:,:,:3]=linear(a[::-1])
 im=bpy.data.images.new('JAX textile '+role+' '+part,width=960,height=640,alpha=True,float_buffer=True)
 im.pixels.foreach_set(pix.ravel());im.update()
 return im
def setup(s):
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
