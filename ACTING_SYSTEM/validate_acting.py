import json,sys,pathlib,collections,unicodedata
D=pathlib.Path(__file__).resolve().parent
read=lambda p:json.loads(pathlib.Path(p).read_text())
def require(ok,msg):
 if not ok: raise SystemExit('Acting: '+msg)
def fold(s):
 return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)).replace('đ','d')
def search(q):
 return [i for i,a in idx.items() if all(w in fold(str(a)) for w in fold(q).split())]
def fields(a,keys):
 for k in keys.split():
  require(isinstance(a.get(k),str) and a[k].strip() not in ('','?','TODO'),str(a.get('id','shot'))+' thiếu '+k)
sources=read(D/'sources.json')
sources['Puppet30']=30
idx={}
ranges=collections.defaultdict(list)
counts=collections.Counter()
for a in read(D/'ACTION_INDEX.json')+read(D/'PILOT.json'):
 fields(a,'id source actor action gaze face cue usage group status reference')
 i=a['id'];s=a['source'];l,r=a['time']
 require(i not in idx and s in sources and 0<=l<r<=sources[s],i+' ID hoặc mốc lỗi')
 require(a['status'] in ['logged','built','reviewed'],i+' trạng thái')
 if a['status']!='logged':
  fields(a,'code')
  require((D.parent/a['code']).is_file(),i+' thiếu code')
 if a['status']=='reviewed':fields(a,'review')
 idx[i]=a;ranges[s].append((l,r));counts[a['status']]+=1
for i,a in idx.items():
 if a.get('source')!='Hv-AtzyrkmQ' or a['sample_fps']!=2:continue
 fields(a,'pose timing')
 samples=a['poses']
 require(samples and samples==sorted(set(samples)),i+' lỗi thứ tự tư thế')
 offsets=[]
 for path in samples:
  p=pathlib.Path(path)
  require(p.parent.as_posix()=='handoff/source/overview' and p.suffix=='.png' and (D.parent/p).is_file(),i+' thiếu ảnh '+path)
  t=int(p.stem)/2
  start,end=a['time']
  require(start-1<=t<end+1,i+' ảnh lệch cụm')
  if not start<=t<end:offsets.append(path)
 require(offsets==a.get('boundary_samples',[]),i+' thiếu cảnh báo ảnh sát cắt')
 for key in a.get('variants',[]):
  require(key in idx and i in idx[key].get('variants',[]) or key in idx and idx[key]['sample_fps']==12,i+' thiếu liên kết biến thể '+key)
 for k in a.get('supporting',[]):
  require(k in idx and idx[k]['related']==i and idx[k]['reference']==a['reference'],i+' thiếu vai phụ '+k)
 if 'related' in a:
  require(i in idx[a['related']]['supporting'],i+' thiếu liên kết vai gốc')
gaps={}
for s,duration in sources.items():
 t=0;gaps[s]=[]
 for l,r in sorted(ranges[s]+[(duration,duration)]):
  if l>t:gaps[s].append([t,l])
  t=max(r,t)
coverage=dict(actions=len(idx),scenes=len({(a['source'],a['reference']) for a in idx.values()}),groups=dict(collections.Counter(a['group'] for a in idx.values())),status=dict(counts),pending=[i for i,a in idx.items() if a['status']=='logged'],gaps=gaps)
coverage['by_source']={s:dict(entries=sum(a['source']==s for a in idx.values()),status=dict(collections.Counter(a['status'] for a in idx.values() if a['source']==s))) for s in sources}
coverage['awaiting_review']=[i for i,a in idx.items() if a['status']=='built']
observed=[i for i,a in idx.items() if 'poses' in a]
coverage['source_study']={
 'observations':len(observed),
 'clusters':len({idx[i]['reference'] for i in observed}),
 'supporting':sum('related' in idx[i] for i in observed),
 'uncertain':[i for i in observed if idx[i].get('uncertain')],
 'near_cuts':[i for i in observed if idx[i].get('boundary_samples')]}
versioned={i:a['face_v2'] for i,a in idx.items() if 'face_v2' in a}
if versioned:
 require(set(versioned)=={f'HM{n:03}' for n in range(10,30)},'thiếu vai Face V2')
 for i,v in versioned.items():
  fields(v,'status code face_code video note')
  l,r=[round((t-10)*12) for t in idx[i]['time']]
  require(v['frames']==[l,r-1] and v['status'] in ('built','reviewed'),i+' mốc V2')
  require(v['misc'] and v['misc'][0][0]==l and all(l<=f<r and 1<=n<=140 for f,n in v['misc']),i+' Misc')
  require(v['proof'] and all((D.parent/p).is_file() for p in [v['code'],v['face_code'],v['video'],*v['proof']]),i+' thiếu bằng chứng V2')
 coverage['dinner_v2']={'status':dict(collections.Counter(v['status'] for v in versioned.values())),
                         'awaiting_review':[i for i,v in versioned.items() if v['status']=='built']}
file=D/'COVERAGE.json'
args=sys.argv[1:]
if args==['--update']:file.write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n')
elif args[:1]==['--find']:
 for i in search(' '.join(args[1:])):print(i,idx[i]['action'],idx[i]['status'])
else:
 require(read(file)==coverage,'COVERAGE cũ, chạy --update')
 if args:
  plan=read(args[0]);require(plan.get('shots'),'thiếu cảnh')
  fields(plan,'source')
  source=plan['source']
  start,end=plan['window']
  require(source in sources and 0<=start<end<=sources[source],'nguồn hoặc mốc sai')
  expected={i for i,a in idx.items() if a['source']==source and a['group']!='cut' and a['time'][0]<end and a['time'][1]>start}
  actual={v['id'] for s in plan['shots'] for tr in s['actors'].values() for v in tr}
  require(expected and expected<=actual,'thiếu mục trong đoạn '+str(sorted(expected-actual)))
  require(not any(l<end and r>start for l,r in gaps[source]),'khoảng thời gian chưa ghi nhận')
  for shot in plan['shots']:
   fields(shot,'id focus')
   require(shot.get('cast') and set(shot['cast'])==set(shot.get('actors',{})),shot['id']+' thiếu diễn viên')
   for who,track in shot['actors'].items():
    require(track,who+' thiếu nhịp')
    prev=None
    for a in track:
     fields(a,'query id intent reaction')
     hits=search(a['query'])
     require(a['id'] in hits,who+' tra cứu không khớp '+str(hits))
     entry=idx[a['id']]
     require(entry['actor']==who and entry['reference']==shot['id'] or a.get('adaptation','').strip(),who+' cần giải thích biến thể')
     require(entry['status']!='logged',a['id']+' chưa dựng')
     if a['id']==prev or entry['group']=='hold':fields(a,'reason')
     if a.get('new') and len(hits)>1:fields(a,'reason')
     prev=a['id']
 print('OK',len(idx),dict(counts))
