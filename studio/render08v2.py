from episodes.ep08v2 import frame,phone_tap,texs,CLICK,REVEAL
from library.actions import setup,portrait_icons,font
from library.subscribe import bottom_prompt
import cv2

def finish(im,f):
    for shutter in (202,761,1179):
        if abs(f-shutter)<=2:
            level=(3-abs(f-shutter))*.25
            im=cv2.convertScaleAbs(im,alpha=1-level,beta=255*level)
    if 1155<=f<1179:
        n=str(3-(f-1155)//8)
        cv2.circle(im,(540,1360),74,(19,42,58),-1,cv2.LINE_AA)
        cv2.putText(im,n,(509,1393),cv2.FONT_HERSHEY_DUPLEX,2.8,(255,246,225),6,cv2.LINE_AA)
    return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
