"""Extract only original render numeric hash indices. The standard runner never downloads the multi-gig RGB stream, renders, touches original input media, or forwards credentials to the storage host."""
import hashlib,io,json,os,re,urllib.request as u,urllib.error as err,urllib.parse as url,zipfile
from pathlib import Path as P
base='https://api.github.com/repos/18032010thanh-stack/jaxstory/actions/artifacts/';header={'User-Agent':'Tall-final-hash-receipt','Accept':'application/vnd.github+json','Authorization':'Bearer '+os.environ['GH_TOKEN']};cfg=json.loads(P('episodes/tall-20261231/ci/native-hash-delivery.request.json').read_text());assert os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory' and cfg['canonical_native_run']==52871053559 and cfg['certificate_run']==52916697872
class NX(u.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
class Sparse:
 def __init__(self,loc,total):self.loc=loc;self.total=total;self.pos=0;self.xfer=0
 def seekable(self):return True
 def seek(self,d,w=0):
  p=(0,self.pos,self.total)[w]+d
  if p<0:raise OSError('negative position')
  self.pos=p;return p
 def tell(self):return self.pos
 def read(self,n=-1):
  a=self.pos;b=min(self.total,(self.total if n<0 else a+n))
  if b<=a:return b''
  assert b-a<600000 and self.xfer+b-a<2000000,'Never download the real FFV1 body in the metadata step.'
  try:
   with u.urlopen(u.Request(self.loc,headers={'Range':f'bytes={a}-{b-1}','User-Agent':'Tall-authorized-artifact-span'}),timeout=40) as r:
    assert r.status==206 and r.headers.get('Content-Range')==f'bytes {a}-{b-1}/{self.total}';d=r.read(b-a+1);assert len(d)==b-a
  except Exception:raise RuntimeError('The artifact host did not supply the exact requested byte range.') from None
  self.pos=b;self.xfer+=len(d);return d
D=P(os.environ['RUNNER_TEMP'])/'original-rgb-checksums';D.mkdir();rows={}
for vv in ('1','2'):
 x=cfg['variants'][vv];route=base+str(x['zip_id']);meta=json.load(u.urlopen(u.Request(route,headers=header),timeout=25));w=meta['workflow_run'];assert meta['id']==x['zip_id'] and not meta['expired'] and w['id']==52871053559 and w['head_sha']=='3311b97d42cbec0b98486c8e02d81395e3d865db' and meta['name']==f'Tall-TRUE-1080p60-V{vv}-COMPLETE-LOSSLESS-RGB' and meta['digest']=='sha256:'+x['official_zip_sha256']
 try:r=u.build_opener(NX).open(u.Request(route+'/zip',headers=header),timeout=25);r.close();raise ValueError('Expected signed artifact redirect.')
 except err.HTTPError as e:
  assert e.code in (302,303,307);loc=e.headers['Location']
 u0=url.urlsplit(loc);assert u0.scheme=='https' and (u0.hostname.endswith('.blob.core.windows.net') or u0.hostname.endswith('.actions.githubusercontent.com') or u0.hostname.endswith('.githubusercontent.com') or u0.hostname.endswith('.windows.net'));data=Sparse(loc,meta['size_in_bytes'])
 with zipfile.ZipFile(data) as z:
  ns=set(z.namelist());video=f'TALL_V{vv}_TRUE1080p60_RGB_LOSSLESS.mkv';assert ns=={'sha256.txt','per_frame_RGB_sha256.json',video};assert z.getinfo('per_frame_RGB_sha256.json').file_size<300000;list_data=z.read('per_frame_RGB_sha256.json');orig=json.loads(list_data);check=z.read('sha256.txt').decode().split();assert len(orig)==2924 and all(re.fullmatch('[a-f0-9]{64}',f) for f in orig);root=hashlib.sha256(('\n'.join(orig)+'\n').encode()).hexdigest();assert root==x['reconstructed_rgb_frame_list_root'] and check[1]==video and re.fullmatch('[a-f0-9]{64}',check[0]);name=f'TALL_V{vv}_ORDINAL_0_TO_2923_RGB24_SHA256.json';(D/name).write_bytes(list_data);rows[vv]={'scope':'Original file from authenticated ZIP; recovered with byte ranges. Full original production and independent whole 2924 RGB verified on standard separate runs; this metadata step did not re-download multi-GB videos.','source_archive_id':x['zip_id'],'source_archive_official_digest':meta['digest'],'source_original_mkv_sha256':check[0],'extracted_ordered_source_frame_list':name,'extracted_list_file_sha256':hashlib.sha256(list_data).hexdigest(),'verified_root_from_independent_certificate':root,'original_input_frames':len(orig),'actual_bytes_retrieved_from_zip':data.xfer}
(D/'sources.json').write_text(json.dumps({'native_run':52871053559,'certificate_run':52916697872,'schema':'one RGB24 SHA-256 per genuine Blender ordinal, index 0–2923; compression/container padding does not alter a decoded image.','variants':rows},indent=1));print([(v,i['original_input_frames'],i['actual_bytes_retrieved_from_zip']) for v,i in rows.items()])
