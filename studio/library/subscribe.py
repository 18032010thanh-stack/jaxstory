"""Lower-screen prompt at the EP01 master scale on a 1080 x 1920 canvas."""
from stage import *
def overlay(im):
 a=np.array(im);return a[:,:,:3],a[:,:,3:4].astype(np.float32)/255
def stamp(img,layer,x,y,alpha=1):
 fg,m=layer;bg=img[y:y+len(fg),x:x+fg.shape[1]]
 bg[:]=bg+(fg.astype(np.float32)-bg)*(m*alpha)
def subscribe():
 im=Image.new('RGBA',(610,216));p=ImageDraw.Draw(im)
 p.rounded_rectangle((40,23,570,165),80,'#391523')
 p.rounded_rectangle((40,13,570,155),80,'#f51b31','white',9)
 p.polygon([(92,52),(92,114),(143,83)],fill='white')
 p.text((339,84),'SUBSCRIBE','white',font=font(53),anchor='mm')
 return overlay(im)
cta=subscribe()
def pointer():
 im=Image.new('RGBA',(158,172));p=ImageDraw.Draw(im)
 pts=[(14,9),(41,142),(69,108),(100,161),(127,144),(95,94),(139,86),(14,9)]
 p.polygon(pts,'white');p.line(pts,'#21141c',8,joint='curve')
 return overlay(im)
cursor=pointer()

def bottom_prompt(im,f,start,end,rapid=False):
 if not start<=f<end:return im
 if rapid:
  age=f-start
  beat=age%5
  stamp(im,cta,235,1245+(6 if beat==0 else 0))
  x,y=669,1322+int(16*cos(beat*1.2566))
  stamp(im,cursor,x,y)
  cv2.circle(im,(x+15,y+12),17+beat*14,(255,255,255),6-beat,cv2.LINE_AA)
  return im
 # Keep the original movement and timing relative to the isolated click run.
 f=884+(f-start)
 k=ease((f-883)/6)
 stamp(im,cta,235,1245+int(75*(1-k)),k)
 x=684;y=1331+int(99*(1-ease((f-884)/13))+13*sin(.39*f))
 stamp(im,cursor,x,y,k)
 t=((f-896)%20)/20
 if f>=896:
  cv2.circle(im,(x+17,y+12),int(20+143*t),(255,255,255),max(1,int(7*(1-t))),cv2.LINE_AA)
 cv2.rectangle(im,(307,1510),(771,1529),(255,255,255),-1)
 cv2.rectangle(im,(311,1514),(311+int(456*(f-884)/(end-start-1)),1525),(251,25,43),-1)
 return im
