import cairo as c,math
P={int(a[1]):list(map(int,a[2:])) for a in map(str.split,open('/tmp/ptrack')) if a and a[0]=='TRACK'}
def curve(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
for f in list(range(97,130))+list(range(154,199)):
 src=c.ImageSurface.create_from_png('/tmp/pop/%03d.png'%f if f in P else '/tmp/quick/%03d.png'%(f//2))
 canvas=c.ImageSurface(c.FORMAT_RGB24,1280,720);p=c.Context(canvas);p.scale(4/3,4/3)
 p.save();p.scale(2,2);p.set_source_surface(src);p.get_source().set_extend(c.EXTEND_PAD);p.paint();p.restore()
 def color(h):p.set_source_rgb(*(int(h[i:i+2],16)/255 for i in (0,2,4)))
 if f in P:
  mx,my,hx,hy=P[f]
  yes=f>=164
  k=curve((f-164)/7) if yes else curve((f-97)/8)*curve((163-f)/6)
  kick=max(0,1-abs(f-(172 if yes else 106))/3)
  black='12172A';accent='FFCE32' if yes else '5EDCE7'
  if k>.025:
   X=hx+46*k;Y=max(153*k,hy-119*k-9*kick)
   w=243*k*(1+.07*kick);h=112*k*(1+.074*kick)
   p.save();p.translate(X,Y);p.scale(w/243,h/112)
   p.set_line_join(c.LINE_JOIN_ROUND);p.set_line_cap(c.LINE_CAP_ROUND)
   def bubble(offset):
    p.move_to(-146,95+offset)
    p.curve_to(-242,83+offset,-254,22+offset,-236,-33+offset)
    p.curve_to(-215,-106+offset,-111,-110+offset,-14,-110+offset)
    p.curve_to(124,-110+offset,237,-110+offset,240,-10+offset)
    p.curve_to(245,79+offset,184,103+offset,66,109+offset)
    p.curve_to(5,112+offset,-44,111+offset,-86,105+offset)
    tx=(mx+55-X)*243/w;ty=(my-Y)*112/h
    p.curve_to(-155,146+offset,tx+67,ty+6+offset,tx,ty+offset)
    p.curve_to(tx+57,ty-11+offset,-182,127+offset,-146,95+offset);p.close_path()
   for dy,fill in [(9,black),(3,accent),(-6,'FFFEF7')]:
    bubble(dy);color(fill);p.fill_preserve();p.set_line_width(7 if dy>=0 else 4);color(black);p.stroke()
   p.select_font_face('DejaVu Sans',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD)
   for j,(s,width,height) in enumerate([('YES,' if yes else 'ARE YOU',290 if yes else 350,60),('MA’AM!' if yes else 'SURE?',342 if yes else 296,77)]):
    p.save();p.set_font_size(80);a,b,cw,ch,*_=p.text_extents(s);p.translate(-width/2,(-82 if not j else -10));p.scale(width/cw,height/ch);p.move_to(-a,-b);p.text_path(s);color(black);p.fill_preserve();p.set_line_width(1.6);p.stroke();p.restore()
   p.restore()
   if kick>0:
    for i in range(3):
     x=X+w*.89+6*i;y=Y-85+23*i
     p.move_to(x,y);p.rel_line_to(kick*(21+5*i),kick*(-27+12*i));p.set_line_cap(1);p.set_line_width(7);color(black);p.stroke()
 canvas.write_to_png('/tmp/ink/%03d.png'%f)
