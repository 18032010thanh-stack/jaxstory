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
idx={}
ranges=collections.defaultdict(list)
counts=collections.Counter()
for a in read(D/'ACTION_INDEX.json'):
 fields(a,'id source actor action gaze face cue usage group status reference')
 i=a['id'];s=a['source'];l,r=a['time']
 require(i not in idx and s in sources and 0<=l<r<=sources[s],i+' ID hoặc mốc lỗi')
 require(a['status'] in ['logged','built','reviewed'],i+' trạng thái')
 if a['status']!='logged':
  fields(a,'code')
  require((D.parent/a['code']).is_file(),i+' thiếu code')
 if a['status']=='reviewed':fields(a,'review')
 idx[i]=a;ranges[s].append((l,r));counts[a['status']]+=1
gaps={}
for s,duration in sources.items():
 t=0;gaps[s]=[]
 for l,r in sorted(ranges[s]+[(duration,duration)]):
  if l>t:gaps[s].append([t,l])
  t=max(r,t)
coverage=dict(actions=len(idx),scenes=len({(a['source'],a['reference']) for a in idx.values()}),groups=dict(collections.Counter(a['group'] for a in idx.values())),status=dict(counts),pending=[i for i,a in idx.items() if a['status']=='logged'],gaps=gaps)
file=D/'COVERAGE.json'
args=sys.argv[1:]
if args==['--update']:file.write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n')
elif args[:1]==['--find']:
 for i in search(' '.join(args[1:])):print(i,idx[i]['action'],idx[i]['status'])
else:
 require(read(file)==coverage,'COVERAGE cũ, chạy --update')
 if args:
  plan=read(args[0]);require(plan.get('shots'),'thiếu cảnh')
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
     require(entry['status']!='logged',a['id']+' chưa dựng')
     if a['id']==prev or entry['group']=='hold':fields(a,'reason')
     if a.get('new') and len(hits)>1:fields(a,'reason')
     prev=a['id']
 print('OK',len(idx),dict(counts))
