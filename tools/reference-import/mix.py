"""Offline German speech over the approved V1 recording. No score or FX synthesis."""
from pathlib import Path
import hashlib,gzip,subprocess as sp,os,json,sys,wave,tarfile,io

import numpy as np
import soundfile as sf
assert __debug__ and os.environ['GITHUB_ACTIONS']=='true'
ep=sys.argv[1]
sl=ep=='slipper'
end=1380 if sl else 1134
src=Path('v1/production-assets/source')/(ep+'-audio-original')
target=Path('converted')/ep
target.mkdir(parents=True,exist_ok=True)
def verified(data,digest):
    assert hashlib.sha256(data).hexdigest()==digest
    return data
if sl:
    group=json.loads((src/'TRANSPORT.json').read_text())['groups']['audio']
    archive=verified(b''.join(verified((src/p['path']).read_bytes(),p['sha256']) for p in group['parts']),group['archive']['sha256'])
    with tarfile.open(fileobj=io.BytesIO(sp.check_output(['zstd','-qdc','--long=27'],input=archive))) as tar:
        bed=verified(tar.extractfile('wav/Slipper_original_picture_sync_master.wav').read(),'4581eb795d37449bb96dce0d0ed4877bf38039f8f6c6646ad2b92ef2709cca81')
else:
    data=b''.join(p.read_bytes() for p in sorted((src/'transport').glob('PD_original_picture_sync_master.wav.gz.part*')))
    bed=verified(gzip.decompress(data),'2c366861cea312a4d142b7f65e7d3ba2160517d42d7c6eaebc1d08463e55016a')
back,hz=sf.read(io.BytesIO(bed),dtype='float32')
assert hz==48000 and back.shape==(end*1600,2)
# The previous mix is a known linear sum. Exact V1 bed, known silence
# between cues and the saved PCM track let us recover the same German take.
from tiger import TIGER,model,session,separate,signal
old=Path('saved')/ep
dub,sr=sf.read(old/'dub.wav',dtype='float32')
cues=json.loads((old/'timing.json').read_text())
assert sr==48000 and dub.shape==back.shape
silent=np.ones(len(dub),bool)
for c in cues:silent[c['start']*1600:c['start']*1600+c['samples']]=False
u=back[silent].astype(float)
v=dub[silent].astype(float)
scale=np.sum(u*v)/np.sum(u*u)
assert .08<scale<.361
de=(dub-scale*back)*(.36/scale)
assert np.max(abs(de[silent]))<.00002 and np.std(de[:,0]-de[:,1])<.00002
de[silent]=0
de=de.mean(axis=1)
assert np.std(de)>.01
reference=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',os.environ['SOURCE_DIR']+'/'+ep+'.m4a',
  '-map','0:a:0','-ar','44100','-ac','2','-f','f32le','-']),'f').reshape(-1,2)
assert abs(len(reference)-end*1470)<4410
net=session(model(Path('.'),'tiger.int8.onnx',TIGER))
english,music,fx=separate(reference,net,Path('separator-cache')/ep)
# Keep all non-speech information including residual room tone, at original speed.
base=signal.resample_poly(reference-english,160,147,axis=0)[:len(de)]
if len(base)<len(de):base=np.pad(base,((0,len(de)-len(base)),(0,0)))
assert np.std(base)>.001 and np.std(english)>.001
result=base+de[:,None]
gain=min(1.,.94/np.max(abs(result)))
assert np.isfinite(result).all()
sf.write(target/'dub.wav',result*gain,48000,subtype='PCM_24')
(target/'timing.json').write_bytes((old/'timing.json').read_bytes())
(target/'mix.json').write_text(json.dumps(dict(source='owner upload before V1',prior_de_run=53085681874,
    previous_scale=float(scale),common_gain=float(gain),samples=len(de),timing_unchanged=True),indent=2))
print(ep,len(de),scale,gain)
