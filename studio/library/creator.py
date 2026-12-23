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
 im=Image.new('RGB',(640,740),'#100e29');p=ImageDraw.Draw(im)
 p.rounded_rectangle((9,9,630,730),36,outline='#ffc552',width=11)
 p.text((320,111),'ACE',font=font(83),fill='white',anchor='mm')
 a,b,c,d,e=(89,286),(188,178),(452,178),(551,286),(320,528)
 g,h=(202,286),(438,286)
 for pts,col in [([a,b,g],'75ebff'),([b,c,g],'96f9ff'),([g,c,h],'22baff'),([c,d,h],'dcfbff'),([a,g,e],'087bf6'),([g,h,e],'6befff'),([h,d,e],'297cee')]:
  p.polygon(pts,fill='#'+col,outline='white',width=5)
 p.polygon([(276,303),(276,395),(360,349)],fill='#102b6c')
 p.text((320,618),'100M',font=font(138),fill='#ffce55',anchor='mm')
 texture('award',im)
register()

def award(m):
 box(m,2.01,2.32,.19,GOLD)
 flat(m@T(0,0,.10),1.95,2.25,'award')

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
