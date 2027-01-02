"""Draw one reusable wardrobe for the character: actual fabric atlas only (no source pixels, face or audio)."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,math
PINK='#fa59b1';DARK='#88295f';PALE='#ffa2cc';IVORY='#fff9e9';SKIN='#f3d8ae';COL=['#fef386','#e86b81','#62d3e4','#9378d5']
def patch(tag,skin):
 T=320;S=2;im=Image.new('RGB',(T*3*S,T*2*S));tiles=[]
 for side in range(6):
  tilesurf=Image.new('RGB',(T*S,T*S),PINK);d=ImageDraw.Draw(tilesurf)
  def xy(t):return tuple(round(a*S) for a in t)
  def ell(r,c):d.ellipse(xy(r),fill=c)
  def line(r,c,w):d.line(xy(r),fill=c,width=max(1,round(S*w)),joint='curve')
  for j,(rh,x,y) in enumerate([(35,27,43),(49,160,46),(35,278,87),(40,67,158),(33,206,166),(45,6,265),(38,137,276),(36,292,263)]):
   x=(x+side*27)%T;y=(y+side*11)%T;d.arc(xy((x-rh,y-rh,x+rh,y+rh)),188,351,fill=COL[1],width=7*S)
   for k,c in enumerate([COL[0],COL[2],COL[3]]):rr=rh-6*(k+1);d.arc(xy((x-rr,y-rr,x+rr,y+rr)),188,351,fill=c,width=6*S)
   for east in (-1,1):
    xx=x+east*(rh-4);ell((xx-14,y-8,xx+2,y+7),IVORY);ell((xx-5,y-14,xx+10,y+6),IVORY);ell((xx+5,y-6,xx+17,y+6),IVORY)
  if tag=='torso':
   line((2,288,318,288),PALE,7);line((2,295,318,295),DARK,2)
   if side==0:
    d.polygon(xy((102,-3,215,-3,163,49)),fill=skin);line((99,0,162,51,217,0),DARK,4)
    line((163,49,163,286),DARK,4)
    for y in (85,144,202,258):ell((168,y,176,y+8),IVORY);ell((171,y+3,173,y+5),DARK)
  elif tag=='arm':
   # Story wrist cuff, then actual skin-color palm, not article-wide retinting of the actual actor.
   d.rectangle(xy((0,180,T,T)),fill=skin);d.rectangle(xy((0,167,T,186)),fill=PALE);line((0,173,319,173),DARK,3)
   if side==5:d.rectangle(xy((0,0,T,T)),fill=skin)
  elif tag=='leg':
   d.rectangle(xy((0,279,T,T)),fill=PALE);line((0,283,319,283),DARK,3);line((0,302,319,302),IVORY,4)
  tiles.append(tilesurf)
 for i,x in enumerate(tiles):im.paste(x,(i%3*T*S,i//3*T*S))
 return im.resize((960,640),Image.Resampling.LANCZOS)
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 for tag in ['torso','arm','leg']:patch(tag,SKIN).save(a.out/('mom-rainbow-'+tag+'.png'),compress_level=7)
if __name__=='__main__':main()
