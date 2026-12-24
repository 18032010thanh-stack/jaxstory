from episodes.ep07v2 import *

def finish(im,f):
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if 270<=f<338:record(im,f)
    if 450<=f<690:
        k=0 if f<480 else 1 if f<540 else 2 if f<640 else 3
        caption(im,('@Jax','@Ben','@Theo','@Jax')[k],133)
        cv2.line(im,(112,1595),(968,1595),(235,236,244),8)
        cv2.line(im,(112,1595),(112+int(856*(f-450)/240),1595),(255,53,76),10)
        for split in (480,540,640):
            x=int(540+1080*((split-f)*STEP/5-STEP/2+.28)/4.83)
            if abs(f-split)<17:cv2.line(im,(x,0),(x,1919),(250,248,255),9)
    if f>=870:
        stamp(im,heading(f'{screens(f)[0]:,} subs'),0,1574)
        if f<930:caption(im,'1 NEW REPLY',110)
        elif f<982:
            caption(im,'@Ziggy',110)
            width=3.6+1.83*phase(f,930,980)
            for s in (-1,1):
                x=int(540+s*1080*.395/width)
                cv2.line(im,(x,320),(x,1460),(255,248,244),7)
    return im
