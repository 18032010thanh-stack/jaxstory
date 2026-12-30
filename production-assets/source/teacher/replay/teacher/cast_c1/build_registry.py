"""Load one stable episode identity before posing a shot; never edit kit or rig shape."""
from pathlib import Path
from mathutils import Vector as V
from math import radians,pi,sin,cos
import bpy as b
import sys,json,hashlib
D=Path(__file__).resolve().parent; T=D.parent
sys.path.insert(0,str(T))
import sets_and_cast as k
DATA=json.loads((D/'cast_recipe.json').read_text())
BY_ALIAS={a['alias']:a for a in DATA['roles']}
DONOR=k.R/DATA['donor']
rig=json.loads(DONOR.read_text())
DIRECT={}
def make(alias,location=(0,0,0)):
 a=BY_ALIAS[alias]; w=a['wardrobe']; hair=a['hair'];name=a['alias']
 root,j=k.casting(name,a['scale'],location,w,a['skin'],hair,a.get('hair_color'))
 root['cast_id']=a['id'];root['cast_recipe']='Teacher/C1';root['base_donor']=DATA['donor']
 root['base_donor_sha256']=hashlib.sha256(DONOR.read_bytes()).hexdigest()
 for key,suffix in [('Torso','torso'),('Left Arm','arm'),('Right Arm','arm'),('Left Leg','leg'),('Right Leg','leg')]:
  p=D/'look_c2'/f'{alias}_{suffix}.png'
  if p.is_file():b.data.objects[alias+' | '+key].data.materials[0]=k.tex_material(p)
 if alias=='Lead':
  hair=b.data.objects[alias+' hair'];hair.scale.z*=1.10;hair.scale.x*=1.099
  for v in hair.data.vertices:
   x,y,z=v.co
   if y<-.16 and z<.38:
    v.co.z+=.185*max(0,min(1,(-y-.16)/.24))*(.42+.58*max(0,1-abs(x)/.65))
    v.co.y+=.045*max(0,min(1,(.44-z)/.32))
  hh=next(o for o in j['Head'].children if o.name.startswith(alias+' styled locks'))
  for i,ps in enumerate([[(-.45,-.18,.60),(-.60,-.16,.64),(-.75,-.15,.635),(-.895,-.04,.756)],
             [(.38,-.09,.67),(.55,-.04,.722),(.69,.02,.828),(.758,.074,.95)],
             [(.48,-.087,.55),(.65,-.04,.577),(.78,.024,.637),(.885,.075,.695)]]):
   k._ribbon('Lead distinct side-point '+str(i),[V(x) for x in ps],hh,('0e0a09','0a0908','080706')[i],.103,.047)
 elif alias=='Davis':
  for ob in j['Head'].children_recursive:
   if ob.type=='MESH' and ('swept scalp' in ob.name or 'tapered lock' in ob.name):
    for v in ob.data.vertices:
     x,y,z=v.co
     if y<-.17 and z<.38:
      v.co.z+=.20*max(0,min(1,(-y-.17)/.37))*max(.22,1-abs(x)/.66)
     if z>.42:
      v.co.x=x*(1.04+0.06*sin(2+x*5));v.co.z+=.037*(1-abs(x))
  hair_anc=next(o for o in j['Head'].children if o.name.startswith('Davis Cosmetic'))
  # Source has a connected soft swept fan, not two detached/spiky ears.
  for i,(x0,x1,h,back) in enumerate([(-.39,-.79,.51,.03),(-.34,-.70,.67,.10),(-.18,-.48,.80,.17),(-.08,-.26,.87,.27),(0,.14,.89,.27),(.17,.42,.79,.21),(.31,.68,.65,.13),(.37,.78,.51,.11)]):
   col=('49210d','5b2711','5d2a14','54220e','6b3313','5f2c14','55270f','4e220f')[i]
   ps=[(x0*.68,-.535,.28),(x0,-.522,.48),(x0*.63+x1*.37,-.402,.66),(x0*.39+x1*.61,-.248,(h+.69)*.5),(x1*.9,-.09,h-.024),(x1,back,h)]
   k._ribbon(f'Davis source layered sweep {i}',[V(p) for p in ps],hair_anc,col,.133,.077)
  k.headset(j)
  # Compact mic tip is in front/left of the cheek, not over the teeth or mouth.
  boom=b.data.objects.get('Headset tip')
  if boom:
   boom.location.x-=.025;boom.location.z-=.034
   boom.scale*=.76
  k.bodypack(j)
 elif alias=='Nerd':
  h=b.data.objects['Nerd hair']; h.scale.x*=1.075;h.scale.y*=1.03;h.rotation_euler.z=radians(5)
  for v in h.data.vertices:
   x,y,z=v.co
   if y<-.18 and z<.40:
    v.co.z+=.168*max(0,min(1,(-y-.18)/.28))*max(.35,1-abs(x)/.71)
  for s in ['Left Arm','Right Arm']: b.data.objects['Nerd | '+s].data.materials[0]=k.st.color('f4dabe')
  for s in (-1,1):k.piece('Nerd black suspender strap',(s*.79,-.505,.680),(.079,.014,.595),'171116',j['Torso'],.002)
  k.piece('Nerd chest seam',(0,-.506,.521),(1.5,.018,.091),'111015',j['Torso'],.002)
  # Source N3RD print has a little spectacles emblem below the paper lettering.
 elif alias=='Sport':
  for ob in j['Head'].children_recursive:
   if ob.type=='MESH' and ('swept scalp' in ob.name or 'tapered lock' in ob.name):
    for i in range(len(ob.data.materials)):ob.data.materials[i]=k.st.color(('271108','331309','2f1207','1e0b04','3a180b')[i%5])
  hh=next(x for x in j['Head'].children if x.name.startswith('Sport Cosmetic'))
  for s,hh0 in [(-1,.03),(1,.16)]:
   for i in range(3):
    verts=[V((s*(.43-i*.12),.07+.10*i,.52+i*.04)),V((s*(.64-.09*i),.09+.105*i,.671+i*.036)),V((s*(.83-.11*i),.13+.105*i,.732+i*.061))]
    k._ribbon('Sport asymmetric sculpt '+str(s)+' '+str(i),verts,hh,'1e0c05',.13,.049)
 elif alias=='CatBlack':
  k.ellipse('Source cat silhouette accessory body',(0,-.013,1.594),(.278,.187,.107),'131018',j['Head'],20,11)
  for s in (-1,1):
   x=s*.19
   k.simple_mesh('Cat ear accessory',[ (x-.095,-.091,1.60),(x+.094,-.091,1.60),(x+s*.037,-.048,1.797),(x,.100,1.667)],
              [(0,1,2),(0,2,3),(1,3,2),(0,3,1)],j['Head'],mats=('141019','342733'),ids=(0,1,1,0))
  k.ellipse('Pale round cat outfit collar center',(0,-.51,.875),(.205,.035,.117),'f0ece9',j['Torso'],22,10)
  chain=[(-.46,-.505,.41),(-.32,-.509,.33),(-.17,-.515,.32),(-.06,-.516,.39),(.024,-.518,.54),(.073,-.516,.794)]
  for a,c in zip(chain,chain[1:]):k.tube('Cat outfit draped chain',a,c,.017,'a49aa1',j['Torso'])
 elif alias=='AuburnPlaid':
  o=b.data.objects[alias+' hair'];o.scale.z*=.89;o.rotation_euler.z=radians(8)
 elif alias=='Brunette':
  for ob in j['Head'].children_recursive:
   if ob.type=='MESH' and ('swept scalp' in ob.name or 'tapered lock' in ob.name):
    for v in ob.data.vertices:
     x,y,z=v.co
     if y<-.17 and z<.43:v.co.z+=.16*max(0,min(1,(-y-.17)/.31))*max(.19,1-abs(x)/.62)
 elif alias=='LeftStudent':
  for jn in range(4):
   x=-.504+.055*jn
   ps=[(x+.18,-.309,1.10),(x-.04,-.524,.897),(x-.075,-.597,.512),(x-.077,-.559,.13),(x-.073,-.56,-.27),(x-.03,-.521,-.67+.08*jn)]
   k._ribbon('Blazer source asymmetric long front lock '+str(jn),[V(x) for x in ps],j['Head'],('654336','795044','5d3c33','6c463d')[jn],.106,.052)
 elif alias=='SkyBlue':
  o=b.data.objects[alias+' hair'];o.scale.x*=.97; o.scale.z*=1.04; o.rotation_euler.z=radians(-13)
 elif alias=='Principal':
  # Match truly open lenses, not dark shades; gray bristle accessory, not a proxy expression.
  h=j['Head']
  for side in (-1,1):
   x=side*.268
   pts=[(.214,.082),(.204,.112),(.165,.125),(-.153,.125),(-.197,.098),(-.201,.041),(-.184,-.046),(-.143,-.099),(-.086,-.117),(.094,-.114),(.155,-.091),(.193,-.044),(.214,.037),(.214,.082)]
   vs=[V((x+side*u,-.639+.145*(x+side*u)**2,.673+v)) for u,v in pts]
   for a,c in zip(vs,vs[1:]):k.tube('Spectacle open rounded rectangle',a,c,.035,'131116',h)
   k.tube('Glasses temple',(side*.475,-.605,.764),(side*.554,-.114,.71),.030,'131116',h)
  k.tube('Glasses bridge',(-.070,-.621,.682),(.070,-.621,.682),.028,'131420',h)
  k.ellipse('Principal coarse gray mustache geometry',(0,-.627,.421),(.297,.047,.080),'9d9185',h,22,12)
  for i in range(25):
   x=(i-12)*.023;z=.451+(1-abs(x)/.281)*.036
   k.tube('Fixed mustache fiber',(x,-.656+.13*x*x,z),(x+slope(x),-.671+.219*x*x,z-.084),.016,('94877c','a69a8f','8a8077')[i%3],h)
 DIRECT[alias]=(root,j)
 return root,j

def slope(x):return .021 if x>0 else -.021 if x<0 else 0
def attach(panel,tracks=None):
 k.face.tracks=tracks if tracks is not None else {a:[(0,BY_ALIAS[a]['misc'])] for a in DIRECT}
 change=k.face.attach(panel)
 sx,sz,_=panel
 for role in DIRECT:
  if 'uv' not in BY_ALIAS[role]:continue
  a,c,d=BY_ALIAS[role]['uv']
  ob=b.data.objects[role+' | Head'];uv=ob.data.uv_layers.active
  for p in ob.data.polygons:
   for i in p.loop_indices:
    x,y,z=ob.data.vertices[ob.data.loops[i].vertex_index].co
    uv.data[i].uv=(.5+sx*x*.92*a,.5+sz*(z+d)*.91*c) if p.center.y<-.22 else (.001,.001)
 return change
def verify(alias):
 r,j=DIRECT[alias]
 key=BY_ALIAS[alias]
 def xyz(p):return V((p[0],p[2],p[1]))
 rigproof={};
 for n,ll in rig['parts'].items():
  ob=b.data.objects[alias+' | '+n];p=j[n]
  assert ob.parent==p and p.parent==r and (p.location-xyz(ll['pivot'])).length<1e-6
  assert (ob.location-xyz(ll['center'])+xyz(ll['pivot'])).length<1e-6
  assert [tuple(p.vertices) for p in ob.data.polygons]==[tuple(x[::-1]) for x in ll['faces']]
  eps=max((v.co-xyz(z)).length for v,z in zip(ob.data.vertices,ll['verts']))
  assert eps<1e-6 and len(ob.data.vertices)==len(ll['verts'])
  rigproof[n]={'mesh_rest_error':eps,'pivot':list(p.location),'vertices':len(ll['verts']),'faces':len(ll['faces'])}
 assert max(abs(x-key['scale']) for x in r.scale)<1.e-6
 return {'id':r['cast_id'],'rig':rigproof,'original_floor_scale':key['scale'],'body_source_sha256':r['base_donor_sha256']}
def c1_digest():
 return hashlib.sha256((D/'cast_recipe.json').read_bytes()).hexdigest()
