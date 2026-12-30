"""Derive handset silhouette and front graphics from CC0 rones original public vector.
Replace screen contents with authored monochrome clock, add own source-linked name
marking and physical keypad geometry in Blender; no reference video pixels."""
from pathlib import Path
import hashlib,json,os
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
src=P/'Nokia_3310.svg';assert hashlib.sha1(src.read_bytes()).hexdigest()=='bd37eabfd2d0cc3731ca091cd49f19191a15451f'
im=Image.open(P/'shape_reference.png').convert('RGBA');w,h=im.size
a=im.getchannel('A');pix=a.load();left=[];right=[]
for y in sorted(set([0,1,2,3,4,6,9,14,21,32]+list(range(42,h-30,12))+[h-x for x in [30,21,14,9,6,4,3,2,1]])):
 xs=[x for x in range(w) if pix[x,y]>180]
 if xs:left.append([min(xs)/w,y/h]);right.append([max(xs)/w,y/h])
outline=left+right[::-1]
(P/'outline.json').write_text(json.dumps({'source':'Nokia 3310.svg, rones / CC0','source_ratio':w/h,'outline':outline},indent=2)+'\n')
# Replace SVG's decorative LCD pixel scene with a faithful 2000s phone clock/UI.
fg=Image.new('RGB',im.size,(37,53,86));fg.paste(im,(0,0),im)
# Source navy case should stay dark; preserve silver bezel, white keycaps, LCD green.
px=fg.load()
for y in range(im.height):
 for x in range(im.width):
  r,g,b=px[x,y]
  if b>g+12 and g>r+3 and r<110:px[x,y]=(int(r*.57),int(g*.62),int(b*.69))
d=ImageDraw.Draw(fg);d.rounded_rectangle((37,160,218,287),radius=10,fill=(120,193,97),outline=(47,68,48),width=3)
d.rectangle((43,171,213,278),fill=(126,194,102));d.rectangle((47,175,209,180),fill=(105,171,84))
d.rounded_rectangle((88,116,166,134),radius=2,fill=(35,47,65))
font=ImageFont.truetype(os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf'),17)
d.text((127,124),'NOKIA',font=font,fill=(239,241,224),anchor='mm')
p=ImageFont.load_default();d.text((176,183),'16:52',font=p,fill=(17,38,18))
for i in range(4):d.rectangle((48+i*4,197-i*4,50+i*4,205),fill=(26,81,35))
d.rectangle((196,195,208,201),outline=(34,83,38),width=1);d.rectangle((208,197,210,199),fill=(34,83,38));d.rectangle((198,197,205,199),fill=(34,83,38))
d.text((126,267),'Menu     Names',font=p,anchor='mm',fill=(30,63,28))
fg.save(P/'telephone_front_authored.png')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(P/'source_manifest.json').write_text(json.dumps({'source_title':'Nokia 3310.svg / cellphone1','creator':'rones','license':'CC0 1.0 / OpenClipart public domain','source_page':'https://commons.wikimedia.org/wiki/File:Nokia_3310.svg','creator_source':'https://openclipart.org/detail/70567/cellphone1','direct_public_download':'https://upload.wikimedia.org/wikipedia/commons/4/45/Nokia_3310.svg','original_bytes':src.stat().st_size,'original_sha1':hashlib.sha1(src.read_bytes()).hexdigest(),'sha256':sha(src),'derivative':'derive actual shell silhouette from downloaded vector alpha contour, use green LCD clock and authored text, physical bevel shell and raised oval button meshes. No protected original soundtrack or reference pixels.','alternatives_rejected':'Exact Sketchfab CC BY records had no established authorized download; Free3D personal-only, CGTrader restrictive and paid. Wrong generic phone donors excluded.','derived_outline_sha256':sha(P/'outline.json'),'authored_front_sha256':sha(P/'telephone_front_authored.png')},indent=2)+'\n')
(P/'CREDIT.txt').write_text('Nokia 3310.svg (cellphone1), rones, OpenClipart; CC0 1.0 / public domain. https://commons.wikimedia.org/wiki/File:Nokia_3310.svg ; https://openclipart.org/detail/70567/cellphone1 . Adapted vector silhouette and front colour graphic into original 3D solid handset with raised keypad and authored clock display.\n')
