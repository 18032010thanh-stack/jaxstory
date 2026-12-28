"""Picture-only render, no source video, soundtrack or text overlays."""
from timing import PLAN, TIMES, SAMPLES, TOTAL
from pathlib import Path
from bisect import bisect_right
import json, sys, subprocess
import numpy as np
import engine as e
import town3 as t
import episode52 as ep
import takes, props_cc, landmarks
from cast_profile import CAST,verify
from PIL import Image,ImageDraw
from benmay import font
from imageio_ffmpeg import get_ffmpeg_exe

# The stills have single-frame camera overrides. Extend each selected framing
# across its shot with an eased push rather than flashing one different frame.
views=dict(ep.VIEWS)
views.update({733:((0,3.73,.7),6.2,-13,16,0,.71),
              3578:((0,3.51,-.2),7.4,-9,-1,0,.7),
              3010:((2.26,4.02,.94),3.83,9,4,0,.73),
              3035:((2.09,3.97,.8),4.87,-6,6,0,.73),
              1508:((.31,2.71,1.74),2.64,-8,64,0,.7),
              451:((0,3.34,0),12.85,-2,4,0,1.08)})
tracking=[(27,73,39),(111+78*236/257,212,191),
          (212,111+134*236/257,218),(433,491,451),(678,713,695),(713,748,733),
          (870,948,896),(948,999,983),(1090,1143,1139),
          (1504.84,1555,1508),(1585,1666,1591),
          (2107.18,2179,2167),(2857+79*90/111,2947,2931),
          (2985,3027,3010),(3027,3051,3035),(3196,3222.4,3210),
          (3543,3592,3578),(3711,3751,3739),(3751,3830,3754),
          (3981,4003,3983),(4629.82,4649.92,4640),
          (4748,4804,4779),(4804,4832.8,4809),(4977,5019.75,5009),
          (5052,5078,5062),(5145,5169,5164),(5235,5271.72,5252)]

def frame(f, before_render=None):
    # Keep continuous action time through the three dedicated prop routines.
    if 111<=f<348:
        takes.pho((f-111)*257/236)
        landmarks.light_set('shop','day')
    elif 2857<=f<3051:
        local=((f-2857)*111/90 if f<2947 else 201+(f-2947)*53/38
               if f<2985 else 122+(f-2985)*78/66)
        takes.boba(local)
        landmarks.light_set('shop','day')
    else:
        t.scene(f)
    for a,b,key in tracking:
        if a<=f<b:
            point,width,yaw,el,roll,lens=views[key]
            x,y,z=point
            delta=t.step(f,a,b)-t.step(key,a,b)
            if key==39:z+=(f-key)*.09
            if key==451:z+=-6+2.85*(f-348)/30
            if key==3578:z+=(f-key)*6/96
            if key==5062:z+=(f-key)*.23
            e.camera((x,y,z),width*(1-.072*delta),yaw+4*delta,el,roll,lens)
            break
    if 1998<=f<2046:
        p=t.step(f,1999,2023)
        e.camera((0,3.48+3.14*p,.88),6.58,4-11*p,4-26*p,5*p,lens=.77)
    if 433<=f<491:
        # Keep the lens on the road side of the gate.
        e.camera((0,3.42,-6+2.85*(f-348)/30),12.9-.9*t.step(f,433,490),-2,6,lens=1.18)
    assert np.isfinite(e.VP).all() and all(tex.startswith('face') for _,_,_,tex,k,_ in e.queue if k==3)
    if before_render is not None:
        before_render()
    im=e.render(water_height=-1.225 if any(r[4]==-4 for r in e.queue) else None)
    assert np.std(im[::8,::8])>8, f
    return im

def panel(rows,name):
    sheet=Image.new('RGB',(len(rows[0])*162,len(rows)*308),'#142638')
    for j,row in enumerate(rows):
        for k,(label,im) in enumerate(row):
            sheet.paste(im,(k*162,j*308))
            ImageDraw.Draw(sheet).text((k*162+3,j*308+289),label,font=font(12),fill='white')
    sheet.save(name,quality=93)

def worker():
    mode=sys.argv[1]
    proof=mode=='proof'
    verify(CAST)
    hd=mode=='fullhd'
    if hd:
        from fullhd import CAM,scenes,plan,edges as hd_edges
        import retake
    w=1080 if hd else 288 if proof else 720
    e.setup(w)
    props_cc.materials()
    out=Path('picture')
    out.mkdir(exist_ok=True)
    if proof:
        # Small motion test at the payment handoff, a shop cut and the toy drop.
        frames=sorted(SAMPLES|set(range(180,230))|set(range(2599,2642))|set(range(4975,5010)))
        key='proof'
    else:
        i=int(sys.argv[2])
        edges=[0,362,485,793,1102,1310,1562,1762,1978,2228,2523,2914,3118,3321,3407,3699,4079,4455,4851,5080,5370]
        if hd:edges=hd_edges
        frames=range(edges[i],edges[i+1])
        key=f'part-{i:02}'
    cmd=[get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{w}x{w*16//9}','-r','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast',
         '-crf','16','-threads','3','-pix_fmt','yuv420p','-g','60','-bf','0','-video_track_timescale','90000',
         '-movflags','+faststart',str(out/(key+'.mp4'))]
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    thumbs={}; records=[];prev=None
    try:
        for n,f in enumerate(frames):
            if n%25==0:print(key,n,f,flush=True)
            if hd and scenes[f] in CAM:
                im=retake.frame(scenes[f],f)
            elif hd and scenes[f] in (46,47):
                # Match the fried fish in the adjacent approved shot.
                im=frame(TIMES[f],lambda:retake.materials(scenes[f]))
            else:
                im=frame(TIMES[f])
            assert im.shape==(w*16//9,w,3) and im.dtype==np.uint8,f
            mini=im[::12,::12].astype('i2')
            diff=round(float(abs(mini-prev).mean()),2) if prev is not None else 0.
            prev=mini
            records.append([f,round(TIMES[f],4),diff,*np.round(e.eye.astype(float),4).tolist()])
            if proof and f in SAMPLES:
                thumbs[f]=Image.fromarray(im).resize((162,288),Image.Resampling.LANCZOS)
            if not proof or 180<=f<230 or 2599<=f<2642 or 4975<=f<5010:
                process.stdin.write(im.tobytes())
    finally:
        process.stdin.close()
        code=process.wait()
    assert code==0
    (out/(key+'.json')).write_text(json.dumps(records))
    if proof:
        rows=[[(f"{s['id']:03} C{s['scene']:02} · {f}",thumbs[f]) for f in s['frames']] for s in PLAN['shots']]
        for j in range(0,len(rows),8):panel(rows[j:j+8],out/f'angles-{j//8:02}.jpg')
        more=sorted(SAMPLES-{f for s in PLAN['shots'] for f in s['frames']})
        for j in range(0,len(more),40):
            page=[(str(f),thumbs[f]) for f in more[j:j+40]]
            panel([page[k:k+5] for k in range(0,len(page),5)],out/f'marks-{j//40}.jpg')
    cuts={s['start'] for s in (plan if hd else PLAN)['shots']}
    jumps=[r[:3] for p,r in zip(records,records[1:]) if r[0]==p[0]+1 and r[0] not in cuts and r[2]>28]
    summary=f'{key}: {len(records)} renders, {len(thumbs)} proof samples, high changes {jumps}'
    print(summary)
    (out/(key+'.txt')).write_text(summary+'\n')

if __name__=='__main__':worker()
