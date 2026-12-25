"""Paint five new R6 atlases from a blank canvas, in the image-space UV convention."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

ROOT = Path(__file__).resolve().parent
# cotton, shadow, highlight, piping, pants, stitch
PALETTE = {
    "mimi": ("0abc73","047451","57e79b","ccff91","212036","fff1c6"),
    "ziggy": ("ffbe21","ca7019","ffdc4c","ff613c","ea3b4d","fff8de"),
    "father_new": ("374e81","1c3054","7187a8","a8bbcb","222d46","d3d6c6"),
    "lead_m": ("e56038","94343a","ff9059","72e2dd","293b52","fff4d2"),
    "lead_f": ("7951bb","483274","b291e1","ffc551","303052","fff4e1")
}
SKIN='#ffd1ac'

def fabric(w,h,c):
    y,x=np.mgrid[:h,:w]
    u=x/w
    folds=0.
    for side in (u,1-u):
        for start,slope in ((.12,.81),(.78,-.48),(.9,-.71)):
            t=y/h-start-slope*side
            folds+=np.exp(-6*side)*(12*np.exp(-800*(t-.03)**2)-17*np.exp(-1150*t*t))
    grain=1.8*np.sin((x+y)*2.1)+1.6*np.sin((x-y)*1.7)
    val=folds+grain-10*(2*u-1)**8-5*np.cos(y/38)
    return Image.fromarray(np.clip(np.array(list(bytes.fromhex(c[1:])))+val[:,:,None],0,255).astype('uint8'))

def panel(name,front=True,arm=0):
    c,d,l,a,_,w=['#'+x for x in PALETTE[name]]
    width=128 if arm else 256
    im=fabric(width,256,c)
    p=ImageDraw.Draw(im)
    def line(pts,col,size=2):p.line(pts,col,size,joint='curve')
    def seam(pts):
        line(pts,d,5);line([(x,y-2) for x,y in pts],l,2)
    def ellipse(x,y,r,col):p.ellipse((x-r,y-r,x+r,y+r),col)
    def rib(y,h):
        p.rectangle((0,y,width,y+h),d)
        for i in range(1,width,4):line([(i,y),(i,y+h)],c,2)
        for i in [y+3,y+h-3]:line([(0,i),(width,i)],l,1)
    if arm:
        p.rectangle((0,202,128,255),SKIN)
        rib(182,20)
        if name=='father_new':
            line([(0,13),(128,13)],l,7)
            if front:
                p.rounded_rectangle((23,139,90,189),7,l,d,3)
                for x in range(31,86,9):
                    line([(x,142),(x+3,151)],w)
                    line([(x,176),(x+3,185)],w)
        else:
            y={'ziggy':57,'mimi':30,'lead_f':77,'lead_m':90}[name]
            line([(0,y),(128,y)],a,13)
            line([(0,y+12),(128,y+12)],w,4)
            if front and name=='mimi':
                for s in [-1,1]:p.ellipse((64+19*s-16,62,64+19*s+16,86),a)
                line([(64,73),(64,98)],w,4)
            if front and name=='ziggy':
                p.polygon([(67,84),(36,121),(61,117),(50,144),(93,102),(69,107),(87,84)],w)
        seam([(6,6),(6,176)])
        return im
    rib(232,24)
    for s in [-1,1]:
        seam([(128+s*75,0),(128+s*117,47),(128+s*119,230)])
    if not front:
        if name=='father_new':
            seam([(0,27),(128,45),(255,27)])
            line([(16,18),(125,31),(239,18)],l,6)
        else:
            p.rounded_rectangle((27,-68,229,95),68,d)
            p.rounded_rectangle((32,-71,224,89),66,l)
            p.rounded_rectangle((34,-76,222,85),65,c)
            seam([(128,1),(128,79)])
            if name=='ziggy':line([(20,108),(128,167),(236,108)],a,13)
        return im
    if name=='father_new':
        line([(129,0),(129,230)],d,12)
        for y in range(43,228,39):ellipse(128,y,4,w)
        for s in [-1,1]:
            x=128+s*65
            line([(128+s*90,9),(128+s*121,18)],l,9)
            p.polygon([(128,34),(128+s*43,0),(128+s*64,51),(128+s*28,42)],l,d)
            p.polygon([(x-34,82),(x+34,82),(x+34,139),(x,151),(x-34,139)],c,d,3)
            line([(x-33,88),(x+33,88)],a,3)
        return im
    if name=='lead_m':
        p.polygon([(6,45),(248,132),(248,160),(6,73)],a)
        line([(9,83),(247,167)],d,4)
    if name=='lead_f':
        for x,y,r in [(57,89,27),(83,61,11),(191,119,16)]:
            p.polygon([(x,y-r),(x+r*.32,y-r*.31),(x+r,y),(x+r*.32,y+r*.31),(x,y+r),(x-r*.32,y+r*.31),(x-r,y),(x-r*.32,y-r*.31)],a)
    if name=='ziggy':
        line([(9,89),(128,135),(246,89)],a,17)
        line([(9,77),(128,123),(246,77)],w,5)
    for s in [-1,1]:
        def pts(data):return [(128+s*x,y) for x,y in data]
        p.polygon(pts([(7,152),(60,152),(91,193),(91,222),(7,222)]),l if name=='mimi' else c,d,3)
        line(pts([(60,154),(88,194)]),a,8)
        line(pts([(9,217),(85,217)]),w,1)
        p.polygon(pts([(0,41),(78,0),(50,0),(0,23)]),d)
        line(pts([(0,33),(73,0)]),l,6)
        x=128+s*30
        y=102 if s==1 else 93
        ellipse(x,28,8,d);ellipse(x,28,5,w)
        path=[(x,28),(x+s*4,53),(x+s*2,y)]
        line(path,d,9);line(path,w,5)
        line([(x+s*2,y-6),(x+s*2,y+6)],a,7)
    line([(128,35),(128,232)],d,10)
    for y in range(39,232,4):line([(125,y),(131,y)],l,2)
    p.rounded_rectangle((121,39,135,63),4,w,d,2)
    p.rectangle((125,49,131,58),d)
    return im

def atlas(name):
    c,d,l,a,pants,w=['#'+x for x in PALETTE[name]]
    sheet=Image.new('RGB',(2048,1024),SKIN)
    def place(im,x,y,flip=False):
        tile=im.transpose(Image.Transpose.TRANSVERSE if flip else Image.Transpose.ROTATE_270)
        sheet.paste(tile,(x,y))
    for y in [0,384,768]:
        side=fabric(128,256,c)
        side.paste(panel(name,False).crop((0,232,128,256)),(0,232))
        place(side,64,y)
    place(panel(name),64,128,True)
    place(panel(name,False),64,512)
    for u,front,side in [(464,384,1),(864,128,-1)]:
        for v in range(0,640,128):
            place(panel(name,v==front,side),u,v,v==front)
        leg=fabric(128,256,pants)
        p=ImageDraw.Draw(leg)
        p.line([(4,3),(4,205)],'#322a45',3)
        p.rectangle((0,203,128,255),'#fff8ee')
        p.rectangle((0,241,128,248),'#dfdacd')
        for v in range(0,640,128):place(leg,u+800,v)
    p=ImageDraw.Draw(sheet)
    for x,y,dx,col in [(396,650,264,c),(666,650,264,d),(396,800,136,c),(1804,652,136,c),(940,652,136,pants),(1084,652,136,pants),(1228,652,136,'#dfdacd'),(1372,652,136,'#dfdacd')]:
        p.rectangle((x,y,x+dx,y+135),col)
    p.ellipse((454,669,602,765),d)
    p.ellipse((464,677,592,755),SKIN)
    # Extend side panel colours to bevels and the first mip footprint.
    for x,y,h in [(64,0,896),(464,0,640),(864,0,640),(1264,0,640),(1664,0,640)]:
        for i in range(1,9):
            for u,s in [(x,-1),(x+255,1)]:sheet.paste(sheet.crop((u,y,u+1,h)),(u+i*s,y))
    return sheet

if __name__=='__main__':
    for role in PALETTE:atlas(role).save(ROOT/(role+'.png'))
