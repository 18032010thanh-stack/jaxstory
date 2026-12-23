"""Guest creator, faceted award, streamer launcher and share screen."""
from library.actions import *
from library.party_room import GOLD,link

def jacket(m,h):
 for s in (-1,1):
  eye=h@T(s*.32,-.04,.709)@Y(10*s)
  box(eye,.626,.36,.069,GOLD)
  box(eye@T(0,0,.04),.555,.299,.043,'100f27')
  box(eye@T(-.105,.03,.069)@Z(-30),.037,.202,.02,'8293d3')
  box(m@T(s*.247,.56,.532)@Z(s*25),.062,1.01,.062,GOLD)
 box(h@T(0,-.04,.737),.18,.064,.08,GOLD)
 box(m@T(0,.05,.57)@Z(45),.38,.38,.09,GOLD)
 box(m@T(0,.05,.63)@Z(45),.235,.235,.05,'50edff')
 box(m@T(0,-.78,.52),1.97,.08,.025,GOLD)

def register():
 root=Path('../studio/library/characters/ben')
 hair=json.load(open(root/'avatar.json'))['accessories'][0]
 getmesh('ace',hair)
 im=np.array(Image.open(root/hair['texture']).convert('RGBA'))
 lum=im[:,:,:3].mean(2)
 im[:,:,:3]=np.clip(lum[:,:,None]*[.21,.19,.32]+[10,8,17],0,255)
 texture('ace',Image.fromarray(im))
 guest_cast['c']=('191632','18152b','ace',jacket)
 CAST['c']='Ace'
register()

def facets(name,triangles):
 pos=[];nor=[]
 for a,b,c in triangles:
  n=unit(np.cross(b-a,c-a))
  pos.extend((a,b,c));nor.extend((n,n,n))
 geo(name,pos,nor,[(0,0)]*len(pos),list(range(len(pos))))

def ring(w,h,r,z):
 points=[]
 for i,(cx,cy) in enumerate([(w-r,h-r),(-w+r,h-r),(-w+r,-h+r),(w-r,-h+r)]):
  for j in range(6):
   a=(i+j/5)*pi/2
   points.append(np.array([cx+r*cos(a),cy+r*sin(a),z]))
 return points

def join(a,b):
 for i in range(len(a)):
  yield a[i-1],a[i],b[i]
  yield b[i],b[i-1],a[i-1]

def cut_award():
 # Five polished steps around the mirror face. The inset has its own pavilion and crown.
 loops=[ring(*args) for args in [(1.21,.80,.26,-.24),(1.34,.91,.31,-.12),(1.34,.91,.31,.06),
         (1.27,.84,.31,.15),(1.13,.723,.21,.25),(.98,.618,.19,.27)]]
 tris=[]
 for a,b in zip(loops,loops[1:]):tris.extend(join(a,b))
 for i in range(24):
  tris.append((loops[0][i],loops[0][i-1],np.array([0,0,-.24])))
  tris.append((loops[-1][i-1],loops[-1][i],np.array([0,0,.27])))
 facets('silver',tris)
 base=np.array([[-.44,-.55,0],[.618,0,0],[-.44,.55,0]])
 def bevel(s,z):
  return [((1-k)*base[i]+k*base[(i+1)%3])*s+[.06,0,z] for i in range(3) for k in (.054,.5,.946)]
 facets('socket',list(join(bevel(1.16,.275),bevel(1.055,.335))))
 rim=bevel(1.044,.33)
 crown=bevel(.69,.485)
 for i in range(1,9,3):crown[i][2]+=.052
 gem=list(join(rim,crown))
 for i in range(9):gem.append((crown[i-1],crown[i],np.array([-.035,0,.565])))
 facets('ruby',gem)
cut_award()

spark_points=[]
def award(m):
 spark_points.extend([m@[x,y,z,1] for x,y,z in [(-1.16,.76,.24),(.6,0,.47),(1.18,-.74,.23),(-.33,.41,.46)]])
 draw('silver',m,'ffffff','',4)
 draw('socket',m,'555267','',4)
 draw('ruby',m,'ff1236','',5)

def popper(m,dud=0):
 cyl(m,.66,1.63,.66,'ff3e55')
 for y in [-.73,-.36,.37,.73]:cyl(m@T(0,y,0),.685,.127,.685,GOLD)
 cyl(m@T(0,.823,0),.564,.024,.564,'29134c')
 ball(m@T(0,0,.303),.44,.44,.09,'ffcf27')
 if dud>0:
  for i in range(24):
   r=i/24*dud
   box(m@T(.111*cos(8*r),.84+.39*sin(4*r)-.67*r,.055+.47*(1-(1-r)**5))@Z(27*sin(7*r)),.095,.118,.033,'34f5ff')

@lru_cache(None)
def share_screen(sent):
 key='shared'+str(sent)
 im=Image.new('RGB',(540,1040),'#fff8ed');p=ImageDraw.Draw(im)
 def word(y,text,k,color='#17152c'):p.text((270,y),text,anchor='mm',font=font(k),fill=color)
 word(67,'Ace',64)
 word(142,'100M subscribers',39)
 p.rounded_rectangle((21,208,519,784),36,fill='#e7dfff')
 im.paste(headshots['Jax'].resize((310,310)),(115,245))
 word(614,'Jax',81)
 word(712,'100 subscribers',44)
 p.rounded_rectangle((32,834,508,975),70,fill='#009e83' if sent else '#ee1642')
 word(903,'Shared!' if sent else 'Share',68,'white')
 texture(key,im)
 return key
