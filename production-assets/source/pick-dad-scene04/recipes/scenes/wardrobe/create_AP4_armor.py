"""Locally authored source-linked tactical shell texture, no original video pixels."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
D=Path(__file__).resolve().parent/'revision_E4_AP4';D.mkdir(exist_ok=True)
N=448;R=np.random.default_rng(824)
INK=(14,20,22);DARK=(26,40,51);NAVY=(30,53,73);SLATE=(98,119,128);GREY=(142,156,157);WHITE=(204,211,194);CREAM=(225,222,202);GREEN=(74,112,98);LITE=(139,166,141);GOLD=(217,163,57)
def pts(a):return [(int(N*x),int(N*y)) for x,y in a]
def plate(d,p,c,hi=None,w=7):
 P=pts(p);d.polygon(P,fill=c);d.line(P+[P[0]],fill=INK,width=w,joint='curve')
 if hi:d.line(P[:3],fill=hi,width=3,joint='curve')
def box(d,x0,y0,x1,y1,c,hi=None,cut=.035):
 plate(d,[(x0+cut,y0),(x1-cut,y0),(x1,y0+cut),(x1,y1-cut),(x1-cut,y1),(x0+cut,y1),(x0,y1-cut),(x0,y0+cut)],c,hi)
def line(d,p,c,w=3):d.line(pts(p),fill=c,width=w,joint='curve')
def rivet(d,x,y):
 r=.013;d.ellipse((int((x-r)*N),int((y-r)*N),int((x+r)*N),int((y+r)*N)),fill=CREAM,outline=INK,width=2)
def tile(zone,i,side):
 img=Image.new('RGB',(N,N),DARK);d=ImageDraw.Draw(img)
 if zone=='torso':
  if i==0:
   # dark navy curved collar and segmented shoulder/rib protectors; broad
   # pale shell panels and actual cream metal buckle in lower center.
   plate(d,[(0,.01),(.22,.01),(.35,.20),(.28,.49),(.0,.52)],GREEN,LITE)
   plate(d,[(.78,.01),(1,.01),(1,.52),(.72,.49),(.65,.20)],GREEN,LITE)
   plate(d,[(.25,0),(.39,0),(.46,.09),(.55,.10),(.61,0),(.76,0),(.71,.18),(.56,.24),(.44,.24),(.29,.18)],NAVY,SLATE)
   plate(d,[(.30,.20),(.43,.23),(.50,.31),(.57,.23),(.70,.20),(.68,.43),(.50,.49),(.32,.43)],WHITE,CREAM)
   for s in (-1,1):
    x0=.03 if s<0 else .60;x1=.40 if s<0 else .97
    for k in range(4):
     y=.25+k*.12;plate(d,[(x0,y),(x0+.10,y-.04),(x1-.045,y+.015),(x1,y+.085),(x0,y+.096)],SLATE,GREY)
   for k in range(3):
    y=.67+k*.066;box(d,.03,y,.97,y+.060,GREY,WHITE,.018)
   box(d,.02,.875,.98,.99,DARK,NAVY,.017);box(d,.35,.862,.65,.99,CREAM,WHITE,.025)
   for x in [.28,.71]:box(d,x,.875,x+.05,.97,SLATE,GREY,.014)
   for x in (.16,.82):rivet(d,x,.91)
   line(d,[(.46,.24),(.48,.29),(.50,.24),(.52,.29),(.54,.24)],GOLD,5)
  elif i==1:
   plate(d,[(.12,0),(.88,0),(.83,.33),(.61,.52),(.39,.52),(.17,.33)],GREEN,LITE)
   for k in range(6):
    y=.34+k*.09;box(d,.13,y,.87,y+.08,SLATE,GREY,.02)
   box(d,.0,.91,1,1,DARK,NAVY,.02)
  elif i in (2,3):
   plate(d,[(.0,0),(1,0),(.96,.30),(.12,.31)],GREEN,LITE)
   for k in range(5):
    y=.32+k*.124;plate(d,[(.03,y),(.16,y-.03),(.84,y),(.97,y+.08),(.91,y+.11),(.05,y+.09)],SLATE,GREY)
   box(d,.0,.91,1,1,DARK,NAVY,.02)
  else:
   box(d,.02,.02,.98,.98,SLATE,GREY,.05);box(d,.18,.18,.82,.82,GREEN,LITE,.07);line(d,[(.5,.17),(.5,.82)],INK,4)
 elif zone=='arm':
  if i in (0,1,2,3):
   plate(d,[(0,0),(.97,0),(1,.28),(.75,.38),(.11,.31),(0,.18)],GREEN,LITE)
   plate(d,[(.02,.36),(.31,.30),(.76,.37),(.98,.30),(.97,.61),(.70,.62),(.18,.58),(.02,.62)],WHITE,CREAM)
   for k in range(3):
    y=.40+k*.06;line(d,[(.02,y),(.28,y+.025),(.72,y+.065),(.98,y+.03)],INK,5)
   box(d,.025,.67,.975,.98,NAVY,SLATE,.035);box(d,.18,.74,.82,.90,DARK,SLATE,.024)
   for x in (.10,.90):rivet(d,x,.66)
   if i in (2,3):
    box(d,.06,.12,.94,.36,DARK,GREY,.025)
    # Own little heraldic white animal silhouette, not copied logo.
    plate(d,[(.28,.25),(.35,.16),(.45,.23),(.56,.17),(.65,.25),(.60,.31),(.44,.33),(.38,.29)],CREAM,None,3)
  elif i==4:box(d,.01,.01,.99,.99,GREEN,LITE,.04);box(d,.18,.15,.82,.85,SLATE,GREY,.07)
  else:box(d,0,0,1,1,DARK,NAVY,.035)
 elif zone=='legs':
  if i==0:
   plate(d,[(.05,.04),(.91,.04),(.97,.26),(.81,.39),(.22,.39),(.03,.27)],WHITE,CREAM)
   plate(d,[(0,.0),(.22,.0),(.14,.28),(0,.33)],SLATE,GREY)
   plate(d,[(.77,.02),(1,.0),(1,.34),(.86,.27)],SLATE,GREY)
   for k in range(3):box(d,.025,.34+k*.07,.975,.40+k*.07,CREAM,GREY,.02)
   box(d,.13,.40,.87,.66,NAVY,SLATE,.045);box(d,.22,.435,.78,.615,DARK,NAVY,.03)
   for x in (.12,.88):rivet(d,x,.65)
   for k in range(3):box(d,.04,.68+k*.07,.96,.74+k*.07,SLATE,WHITE,.022)
   plate(d,[(.03,.87),(.89,.87),(.99,1),(0,1)],DARK,NAVY);box(d,.42,.91,.58,.96,GOLD,CREAM,.017)
  elif i in (2,3):
   for k in range(4):
    y=k*.17;plate(d,[(0,y),(.20,y+.025),(.80,y+.025),(1,y-.015),(1,y+.14),(.8,y+.15),(.12,y+.15),(0,y+.12)],SLATE,GREY)
   box(d,.03,.72,.97,.88,NAVY,SLATE,.022);box(d,0,.89,1,1,DARK,NAVY,.018)
  elif i==1:
   box(d,.02,.02,.98,.38,SLATE,GREY,.04);box(d,.13,.41,.87,.65,DARK,NAVY,.035);box(d,.05,.70,.95,.97,GREY,SLATE,.025)
  else:box(d,.0,.0,1,1,NAVY,SLATE,.03)
 # Material micro-detail retained but visual armor signature remains clear on phone.
 a=np.array(img,dtype=np.float32);noise=R.normal(0,1.3,(N,N,1));img=Image.fromarray(np.uint8(np.clip(a+noise,0,255)));return img
for zone in ('torso','arm','legs'):
 out=Image.new('RGB',(N*3,N*2))
 for i in range(6):out.paste(tile(zone,i,'X'),(i%3*N,i//3*N))
 out.save(D/f'AP04_{zone}_X.png')
