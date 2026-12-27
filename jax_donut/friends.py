"""Guest rigs use the same arm, leg and expression controls as the main cast."""
from stage import *
def jacket(m,h):
 box(m@T(0,0,.511),.82,1.99,.032,'fff4df')
 for s in [-1,1]:
  box(m@T(s*.48,0,.532),.055,1.98,.033,'96a0dc')
  box(m@T(s*.59,.60,.56)@Z(-s*29),.35,.84,.077,'414569')
  b=h@T(s*.825,.04,-.06)@Z(90)
  cyl(b,.67,.27,.67,'17162d')
  cyl(b@T(0,-.142*s,0),.49,.05,.49,'a278ff')
  cyl(b@T(0,-.18*s,0),.32,.05,.32,'32274c')
 for ang in range(-90,91,10):
  box(h@Z(ang)@T(0,.917,-.09),.174,.10,.23,'242139')
 box(h@T(-.77,-.172,.36)@X(15),.061,.06,.9,'242139')
 box(h@T(-.51,-.281,.789),.55,.06,.06,'242139')
 ball(h@T(-.225,-.283,.789),.21,.15,.145,'13142a')
def varsity(m,h):
 box(m@T(0,0,.52),.065,1.99,.049,'d7fbff')
 for s in [-1,1]:
  box(m@T(s*.6,-.49,.52)@Z(-s*30),.51,.07,.035,'075381')
  ball(m@T(s*.35,.631,.605),.5,.53,.26,'f6fcff')
  ball(m@T(s*.35,.631,.696),.345,.38,.15,'35dfe1')
  box(m@T(s*.75,.894,.525)@Z(-s*19),.214,.251,.11,'e8faff')
 for y in [-.72,-.38,-.04,.3]:ball(m@T(.09,y,.55),.079,.079,.04,'ffffff')
def register():
 for code,name,shader,shirt,pants,props in [
  ('n','theo',([143,145,169],[1.01,.98,.88]),'262742','242239',jacket),
  ('k','ben',([0,78,174],[.40,1.15,1.24]),'039edb','345789',varsity)]:
  root=Path('../studio/library/characters')/name
  hair=json.load(open(root/'avatar.json'))['accessories'][0]
  getmesh(name,hair)
  a=np.array(Image.open(root/hair['texture']).convert('RGBA'))
  y=a[:,:,:3].mean(axis=2)
  y=(y-np.percentile(y,3))*120/max(1,np.percentile(y,95)-np.percentile(y,3))
  a[:,:,:3]=np.clip(y[:,:,None]*shader[1]+shader[0],0,255)
  texture(name,Image.fromarray(a))
  guest_cast[code]=(shirt,pants,name,props)
register()
