"""Rebalance the owner's existing TEACHER audio only. Keep isolated stems ephemeral."""
from tiger import session,model,separate,TIGER,Path,sp,np,sf,signal
import os
assert os.environ['GITHUB_ACTIONS']=='true'
src='production-v2/delivery/teacher39-family/TEACHER-JaxFamily-39.mp4'
pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',src,'-map','0:a:0','-f','f32le','-ar','44100','-ac','2','-']),'f').reshape(-1,2)[:1180*1470]
net=session(model(Path('.'),'tiger.int8.onnx',TIGER))
speech,music,fx=separate(pcm,net,Path('cache'))
bed=signal.resample_poly(music*.53+fx*.66,160,147,axis=0)
read,hz=sf.read('de-ch.wav',dtype='float32')
assert hz==48000 and len(read)==len(bed)==1180*1600 and np.isfinite(bed).all()
mix=bed+read[:,None]
mix*=min(1,.95/np.max(abs(mix)))
sf.write('voiced/teacher-de-ch.wav',mix,48000,subtype='PCM_24')
