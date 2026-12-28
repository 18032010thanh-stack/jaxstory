"""Contact sheets, depth probes and actual placement data. Warnings require human review."""
from location_views import *
from environment_plan import build,validate,EDITS
from pathlib import Path
import stage, landmarks, episode52
feet=[]
stage.foot_probe=feet.append
root=Path('proof')
root.mkdir(exist_ok=True)
verify(CAST)
setup(288)
props.materials()
plan=build()
validate(plan)
records={}
def inspect(key):
    assert e.VP is not None and np.isfinite(e.VP).all()
    faces=[]
    boxes=[]
    assets=set()
    for va,raw,c,t,k,_ in queue:
        m=np.frombuffer(raw,np.float32).reshape(4,4).T
        if k==3:
            assert t.startswith('face')
            faces.append((m[:3,3],t))
        if va is e.meshes['box']:boxes.append(m)
        if t.startswith('cc-'):assets.add(t[3:].rsplit('-',1)[0])
    alerts=[]
    gaps=[]
    # Inverse box transforms test rotated or scaled solids at the eye.
    if boxes:
        b=np.array(boxes)
        b=b[abs(np.linalg.det(b[:,:3,:3]))>1.e-7]
        if (abs(np.linalg.inv(b)@np.r_[e.eye,1])[:,:3]<.499).all(axis=1).any():
            alerts.append('eye-in-box')
        # Downward rays against wide horizontal floor, plank and pavement boxes.
        floors=b[(abs(b[:,1,3])<.5)&(abs(b[:,1,1])<1)&(abs(b[:,0,0])>4)&(abs(b[:,2,2])>1)]
        for x,y,z in feet:
            hits=[float(a[1,3]+abs(a[1,1])/2) for a in floors
                  if abs(x-a[0,3])<=abs(a[0,0])/2 and abs(z-a[2,3])<=abs(a[2,2])/2]
            gaps.append(round(float(y)-max(hits),3) if hits else None)
        if any(g is None or abs(g)>.13 for g in gaps):alerts.append('check-floor')
    feet.clear()
    image=Image.fromarray(render(water_height=-1.225 if any(r[4]==-4 for r in queue) else None))
    assert image.size==(288,512) and np.std(image)>9,key
    depth=np.frombuffer(e.zbuf.read(),np.float32).reshape(e.H,e.W)
    depths=.100033/(2.00067-2*depth)
    visible=0
    lead_clear=False
    for idx,(center,t) in enumerate(faces):
        p=e.VP@np.r_[center,1]
        if p[3]<=0 or max(abs(p[:2]))>=p[3]:continue
        x,y=((p[:2]/p[3]+1)*[e.W/2,e.H/2]).astype(int)
        # Probe the rendered depth along nine rays to each head. Hair, hands
        # and intentionally foreground props can also trigger this warning.
        crop=depths[max(0,y-5):y+6:5,max(0,x-5):x+6:5]
        if np.median(crop)>p[3]-1.07:
            visible+=1
            if idx==0:lead_clear=True
    if isinstance(key,int) and 2179<=key<2273 and not lead_clear:
        alerts.append('check-Jax')
    if faces and not visible:alerts.append('check-face-or-insert')
    if np.percentile(depths,5)<.22:alerts.append('near-lens')
    name=str(key)+'.jpg'
    image.save(root/name,quality=92)
    records[str(key)]=dict(file=name,eye=e.eye.tolist(),faces=[t for _,t in faces],
        foot_gaps=gaps,clear_centres=visible,assets=sorted(assets),alerts=alerts)
    return image

def sheets(prefix,items,cols):
    for j in range(0,len(items),8*cols):
        page=items[j:j+8*cols]
        sheet=Image.new('RGB',(cols*162,308*((len(page)+cols-1)//cols)),'#132639')
        for i,(label,im) in enumerate(page):
            x,y=i%cols*162,i//cols*308
            sheet.paste(im.resize((162,288),Image.Resampling.LANCZOS),(x,y))
            ImageDraw.Draw(sheet).text((x+4,y+289),label,font=font(12),fill='white')
        sheet.save(root/f'{prefix}-{1+j//(8*cols)}.jpg',quality=92)

plates=[]
def plate(title,view):
    original=queue.copy()
    at,width,yaw,el,roll,lens=view
    code=f'P{len(plates)//3+1:02}'
    if code in ('P01','P02','P03','P18'):
        landmarks.street_background(0,code=='P18')
        original=queue.copy()
    place={'P08':'living','P09':'dining','P12':'dining','P14':'campus'}.get(code,
        'town' if code in ('P01','P02','P03','P18') else 'shop' if code in ('P04','P05','P06','P07') else 'study')
    landmarks.light_set(place,'night' if code in ('P09','P13','P14','P17','P18','P19') else 'day')
    for i,offset in enumerate((0,-18,18)):
        queue[:]=original
        camera(at,width if not i else width*.92,yaw+offset,el,roll,lens)
        plates.append((code+' '+title,inspect(code+'-'+str(i))))
locations(plate)
assert len(plates)==57
sheets('places',plates,3)
def sample(f):
    if str(f) in records:return Image.open(root/records[str(f)]['file']).copy()
    print(f,flush=True)
    e.VP=None
    film.scene(f)
    return inspect(f)
shots=[(f"{r['id']:02} · C{r['scene']:02} · {f}",sample(f)) for r in plan for f in r['frames']]
sheets('shots',shots,3)
tests=[(str(f),sample(f)) for f in (713,720,728,735,741,747,2179,2182,2193,2208,2226,2249,2272,5077,5078,5079,5086,5105)]
sheets('retake',tests,3)
pairs=[(str(f),sample(f)) for edit in EDITS for f in (edit-1,edit)]
sheets('cuts',pairs,2)
sheets('selected',[(f'C{i:02} · {f}',sample(f)) for i,f in enumerate(episode52.FRAMES,1)],4)
assert all((root/r['file']).is_file() for r in records.values())
(root/'audit.json').write_text(json.dumps(dict(plan=plan,extra=EDITS,records=records),indent=1))
warnings=[k+' '+','.join(v['alerts']) for k,v in records.items() if v['alerts']]
summary=['V1 / 52 scenes / 60 locked ranges / 180 start-middle-end samples',
         f'{len(EDITS)} extra edit pairs / 19 sets x 3 views / {len(records)} unique images',
         f'{len(warnings)} probes for human review. Coverage is not visual approval.',*warnings]
(root/'summary.txt').write_text('\n'.join(summary))
print(*summary,sep='\n')
