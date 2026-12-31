import os,sys,json,pathlib,subprocess as sp,shutil,math
p=pathlib.Path('episodes/parking')
if sys.argv[1]=='plan':
 key=(p/'RENDER_REQUEST.txt').read_text().strip().split()[0];mode={'FULL':'full','REVIEW':'review','SCENE':'scene','PATCH':'patch','SIGNAL':'signal','SEDAN':'sedan'}.get(key,'canary')
 records=[]
 for v in ('V1','V2'):
  if mode=='canary':records.append(dict(v=v,id=0,mode=mode,lo=1,hi=2771,w=540));continue
  if mode=='sedan':
   bounds=([(343,384),(422,453)] if v=='V1' else [(343,453)])
   for i,(a,z) in enumerate(bounds):records.append(dict(v=v,id=i,mode=mode,lo=a,hi=z,w=432,spp=2))
   continue
  if mode=='signal':
   if v=='V1':records.append(dict(v=v,id=0,mode=mode,lo=385,hi=421,w=432,spp=2))
   continue
  if mode=='patch':
   bounds=[2275,2474,2580,2772]
   for i,(a,z) in enumerate(zip(bounds,bounds[1:])):records.append(dict(v=v,id=i,mode=mode,lo=a,hi=z-1,w=432,spp=2))
   continue
  if mode=='review':
   # Source-meaningful parking chapters. Early entry, theft, taunt, squeak, nudge,
   # payoff and ID can be checked independently; only split the longest chapters.
   bounds=[1,311,521,812,1020,1280,1589,1878,2073,2275,2580,2772]
   for i,(a,z) in enumerate(zip(bounds,bounds[1:])):records.append(dict(v=v,id=i,mode=mode,lo=a,hi=z-1,w=432,spp=2))
   continue
  if mode=='full':
   # True cut/beat boundaries; isolate the most complex cart shots.
   bounds=[1,242,521,722,913,1114,1281,1461,1587,1802,1962,2107,2275,2474,2580,2772]
   for i,(a,z) in enumerate(zip(bounds,bounds[1:])):records.append(dict(v=v,id=i,mode=mode,lo=a,hi=z-1,w=1080,spp=4))
   continue
  if mode=='scene':qs=(1741,2218);num=2;w=540
  else:qs=(1,2771);num=12;w=1080
  for i in range(num):
   a=qs[0]+(qs[1]-qs[0]+1)*i//num;z=qs[0]+(qs[1]-qs[0]+1)*(i+1)//num-1
   records.append(dict(v=v,id=i,mode=mode,lo=a,hi=z,w=w))
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('matrix='+json.dumps({'include':records},separators=(',',':'))+'\nmode='+mode+'\npicture_sha='+('f4432d3d4284498373e39f0f643d69f83774082a' if mode=='full' else os.environ['GITHUB_SHA'])+'\n')
elif sys.argv[1]=='package':
 t=json.loads(os.environ['EP_TASK']);root=pathlib.Path(os.environ['RUNNER_TEMP'])/'parking';img=root/'render';out=pathlib.Path('delivery');out.mkdir();shutil.copy(img/'receipts.json',out/'receipts.json')
 if t['mode']=='canary':
  for source in img.glob('*.png'):shutil.copy(source,out/source.name)
 else:
  lo=t['lo'];hi=t['hi'];ct=hi-lo+1
  for fr,tag in [(1,'identity'),(max(1,lo-1),'before'),(hi,'last')]:shutil.copy(img/f'f_{fr:05d}.png',out/f'{tag}.png')
  # Lossless RGB movie intermediates; final H.264 conversion is done once.
  sp.run(['ffmpeg','-v','error','-framerate','60','-start_number',str(lo),'-i',str(img/'f_%05d.png'),'-frames:v',str(ct),'-c:v','libx264rgb','-crf','0','-preset','veryfast','-pix_fmt','rgb24','-an',str(out/'chunk.mkv')],check=True)
 (out/'task.json').write_text(json.dumps(t))
else:raise ValueError(sys.argv)
