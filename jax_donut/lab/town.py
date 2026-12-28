"""Shared set in JAX coordinates. Units are studs, +Y up, +Z towards the street."""
from stage import *
def signs():
 for text in ['BÁNH MÌ','TIỆM SÁCH','PHỐ MƠ','10','SỮA']:
  a=Image.new('RGBA',(768,176),'#166061' if text!='10' else '#fff5dc')
  p=ImageDraw.Draw(a);p.rounded_rectangle((5,5,762,170),18,outline='#fadc9b',width=5)
  p.text((384,86),text,font=font(103 if text!='10' else 145),anchor='mm',fill='#fff6dc' if text!='10' else '#d33430')
  texture(text,a)
def town():
 def b(x,y,z,w,h,d,c):box(T(x,y,z),w,h,d,c)
 b(0,-.35,0,60,.46,72,'788699')
 b(-3,-.15,0,14,.30,50,'e4c8a5')
 for i in range(-8,9):
  b(3.9,-.07,3*i,.28,.18,2.97,'faf1d9')
  b(7.8,-.115,3*i,.16,.02,1.5,'fff7db')
  b(.95,-.001,3*i,5.6,.003,.022,'bc9d83')
 for side,x in [(1,-5),(-1,26)]:
  for i in range(-3,4):
   z=i*7.6; wall=['f5af60','8ad5c9','ed7d64','ffca69'][i%4]
   def block(dx,y,dz,w,h,d,c):b(x+side*dx,y,z+dz,w,h,d,c)
   block(-2.5,5,0,5,10,7.58,wall)
   for h in [.28,4.98,9.7]:block(.07,h,0,.38,.28,7.6,'fff0ce')
   for k in [-2.32,0,2.32]:
    for ht in [1.97,7.28]:
     block(.11,ht,k,.19,3,2.2,'fff6da')
     block(.23,ht,k,.12,2.72,1.95,'386278')
     block(.30,ht+.3,k,.02,1.98,1.81,'649dab')
     block(.31,ht+.84,k,.06,.09,1.91,'fff4d6')
     block(.36,ht-1.5,k,.55,.12,2.22,'fdf0c7')
   for j in range(13):
    block(.63,3.67,(j-6)*.57,1.46,.21,.574,'fff6d6' if j%2 else 'c33e38')
    block(1.30,3.48,(j-6)*.57,.13,.33,.574,'fff6d6' if j%2 else 'c33e38')
   box(T(x+side*.2,4.35,z)@Y(side*90),5.86,1.08,.22,'166061')
   flat(T(x+side*.32,4.35,z)@Y(side*90),5.8,1.08,['BÁNH MÌ','TIỆM SÁCH','PHỐ MƠ','SỮA'][i%4])
   if side==1:
    block(1.07,.48,3.34,1.03,.94,1.18,'a24f40')
    block(1.07,.92,3.34,1.16,.2,1.32,'f6ac65')
    for j in range(3):ball(T(x+1.05,1.42+.2*(j==1),z+3.34+(j-1)*.37),.92,1.1,.82,['539859','87ba50','468559'][j])
 for z in [-19,-15,12,17,21]:
  b(5.4,1.9,z,.55,4.27,.56,'905934')
  for k in range(3):ball(T(5.4+(k-1)*.98,4.54+.96*(k==1),z+.52*(k%2)),3.24,3.55,3.34,['559750','8dc746','66ac52'][k])
 for z in [-25,25]:
  for i in range(-3,4):
   b(i*5,4,z,5,12+i,4,['f3a27f','fad392','95c5cd'][i%3])
   for y in [2,5,8]:b(i*5,y,z*.91,3,2,.8,'568696')
