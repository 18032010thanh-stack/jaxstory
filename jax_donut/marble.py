from stage import *
import stage, art, locations, engine
from cast_profile import actor, verify
import imageio_ffmpeg as ff
import subprocess
from speech import lines

verify(["jax", "ben", "rosa"])
assert stage.face is art.face
setup(720)
caption_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
for key,title in [('fund','QUỸ LỚP')]:
    tile=Image.new('RGB',(768,144),'#ffca49')
    ImageDraw.Draw(tile).text((384,72),title,anchor='mm',font=caption_font,fill='#773627')
    texture(key,tile)

def marble(x,y,z,color='fff6dc'):
    ball(T(x,y,z),.35,.35,.35,color)
    ball(T(x-.056,y+.079,z+.129),.079,.079,.072,'ffffff')
    cyl(T(x,.009,z),.36,.01,.27,'685344')

def fall(t,second):
    elapsed=t-(15.51 if second else 3.46)
    y=.18+2.13*(1-clamp((elapsed+.35)/.35)**2)
    for start,duration,h in [(0,.18,.36),(.18,.09,.086)]:
        u=clamp((elapsed-start)/duration)
        y+=4*u*(1-u)*h
    x=.74+max(0,elapsed)*2.35 if not second else .99-max(0,elapsed)*1.16
    marble(x,y,1.02+max(0,elapsed)*.42)

def ben(t,second):
    lower=ease((t-15.48)/.32) if second else ease((t-2.91)/.48)
    step=ease((t-15.54)/.31) if second else 0
    rise=1 if second else ease((t-.18)/.84)
    body=T(0,2.38+.62*rise,0)
    # Shift the shoe and trouser leg as one rigid link.
    old=stage.box
    def stride(m,w,h,d,c,*args):
        if second and .2<m[0,3]<.9 and m[1,3]<1.5:
            pivot=T(.5,2,0)
            m=pivot@X(-19*step)@T(-.5,-2,0)@m
        old(m,w,h,d,c,*args)
    stage.box=stride
    try:
        speaking=second and 13.73<t<15.32
        face="wow" if speaking and sin(23*t)>.1 else "sad" if lower<.6 else "panic"
        actor('ben',body,"shut" if 13.72<t<13.82 else face,sit=1-rise,
              turn=-27+37*lower+6*sin(t*5),nod=-5+39*lower+3*sin(t*7),
              arms=(13+15*sin(t*4)+57*(1-rise),14+9*cos(t*3)+59*(1-rise)),out=(3,7))
    finally:
        stage.box=old
    if t>(15.16 if second else 3.11):fall(t,second)

def scene(t):
    locations.location(t,repeat_wall)
    if t<4:
        chair(0,-.72)
        if t<3.06:
            desk(-.58,2.98)
        ben(t,False)
        if t<1.18:
            actor('jax',T(-4.19,3,0)@Y(45),"cool",sit=False,turn=15)
            camera((-1.8,3.64,0),8.51-1.2*t,10-9*t,6)
        elif t<3.06:
            camera((0,4.13,0),4.94-.64*(t-1.18),-26+6*t,2)
        else:
            camera((.91+max(0,t-3.46),1.31-1.02*ease((t-3.06)/.56),1),3.11,8,10)
    elif t<8:
        q=ease((t-4.6)/1.1)
        head=actor('jax',T(-2,3,0)@Y(36),"shut" if 5.34<t<5.46 else "smile",sit=False,
                   turn=-12+15*sin(10*t),nod=7*q,arms=(5,22+13*q))
        for x,y in [(.19,-.233),(.24,-.20),(.29,-.242)]:
            ball(head@Y(-22)@T(x-.23,y,.62),.135,.125,.125,'fff4db')
        cake=T(-3.28,3.32,1.07)@Y(15)
        box(cake,1.13,.5,.75,'b56031')
        box(cake@T(0,.29,0),1.16,.18,.76,'fffbea')
        box(cake@T(0,0,.38),1.14,.09,.025,'ffb29e')
        ball(cake@T(.22,.49,0),.26,.28,.27,'d52344')
        lift=ease((t-6.1)/1.02)
        hand=T(2,3,0)@Y(-58)@T(-1.5,.58,0)@X(-87*lift)@T(0,-.58,0)
        actor('ben',T(2,3,0)@Y(-58),"cool",sit=False,turn=9,nod=12*lift,arm_pose={0:hand})
        palm=hand@T(0,-1.02,.661)
        if t>=7.08:
            drop=clamp((t-7.08)/.36)
            ball(T(-1.04*(1-drop),1.37*(1-drop*drop),0)@palm,.35,.35,.35,'178aff')
        if t<6.18:camera((-1.42,4.66,0),7.3-3.65*q,-18+28*q,1)
        else:camera((-.24,3.91,1),6.7-1.2*lift,1,10)
    elif t<10.8:
        turn=ease((t-8.1)/1.48)
        arm=T(0,3,0)@Y(-18)@T(1.5,.58,0)@X(-56-33*turn)@T(0,-.58,0)
        actor('ben',T(0,3,0)@Y(-18),"shut" if 9.5<t<9.61 else "smile",turn=31,nod=13,arm_pose={1:arm},sit=False)
        letter=arm@T(0,-1.65,.11)@X(56+33*turn)@Y(18)
        box(letter,1.87,1.19,.101,'ffca49')
        flat(letter@T(0,.02,.058),1.51,.38,'fund')
        camera((.34,4.21,1.05),6.7-2.92*turn,13-15*turn,4)
    elif t<12:
        point=ease((t-10.8)/.65)
        actor('jax',T(2,3,0)@Y(-29),"cool",turn=-21,nod=-9,sit=False,arms=(7,87*point),out=(2,34*point))
        actor('rosa',T(-2,3,0)@Y(43),"cool",turn=16*point,nod=6*point,sit=False)
        camera((0,4,0),7.2-.68*point,1,3)
    elif t<13.62:
        ask=ease((t-12)/.78)
        actor('rosa',T(0,3,0)@Y(23),"shut" if 12.83<t<12.93 else "wow" if sin(20*t)>.18 else "cool",
              turn=8,nod=9+6*ask,roll=-6*ask,sit=False,arms=(12,39*ask),out=(2,12))
        camera((0,4.2,0),5.8-2.4*ask,10,3)
    else:
        ben(t,True)
        if t<15.2:
            camera((0,4.17,0),3.81-.53*ease(t-13.62),-12+5*sin(3*t),2)
        else:
            camera((.73,1.14-.68*ease((t-15.2)/.39),1.12),2.46,-12,11)
    cameras.append(engine.VP.copy())
    return Image.fromarray(render())

def subtitle(frame,t):
    for start,end,pitch,script in lines:
        if start<=t<end:
            chunks=script.split('|')
            target=(t-start)/(end-start)*sum(len(x.split()) for x in chunks)
            for chunk in chunks:
                target-=len(chunk.split())
                if target<=0:break
            drawtext=ImageDraw.Draw(frame)
            drawtext.text((360,950 if t<15.2 else 295),chunk,font=caption_font,anchor='mm',
                          fill='#ffdb52' if 'bi' in chunk or 'cạch' in chunk else 'white',
                          stroke_width=6,stroke_fill='#161526')

repeat_wall=False
cameras=[]
output='views/Vien-bi-01-04.mp4'
proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-crf','16','-preset','veryfast','-force_key_frames','12','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','faststart',output],stdin=subprocess.PIPE)
review=Image.new('RGB',(1080,1280))
samples=[6,42,74,98,105,117,136,171,203,224,246,288,335,365,387,403,414,435,454,457,464,468,473,479]
for j in range(480):
    im=scene(j/30)
    subtitle(im,j/30)
    proc.stdin.write(im.tobytes())
    if j in samples:
        position=samples.index(j)
        review.paste(im.resize((180,320)),(position%6*180,position//6*320))
proc.stdin.close()
assert proc.wait()==0
review.save('views/Review.jpg',quality=95)
subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-ss','12','-i',output,'-ss','12','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','faststart','views/Canh-04.mp4'],check=True)

np.save('cameras.npy',cameras)

# Negative control with the same blocking, camera and captions, one wall throughout.
repeat_wall=True
control=cv2.VideoWriter('repeated.mp4',cv2.VideoWriter_fourcc(*'mp4v'),30,(720,1280))
for frame in range(480):
    timestamp=frame/30
    picture=scene(timestamp)
    subtitle(picture,timestamp)
    control.write(cv2.cvtColor(np.asarray(picture),cv2.COLOR_RGB2BGR))
control.release()
