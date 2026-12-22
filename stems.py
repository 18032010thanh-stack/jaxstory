from demucs.pretrained import get_model
from demucs.apply import apply_model
import soundfile as sf
import torch,random,os,traceback
os.mkdir('stems')
random.seed(24)
torch.set_num_threads(4)
x=torch.tensor(sf.read('mix.wav',dtype='float32')[0].T.copy())
mean=x.mean(0).mean();std=x.mean(0).std()
def run(model,shifts):
    m=get_model(model).cpu().eval()
    with torch.no_grad():
        a=apply_model(m, ((x-mean)/std)[None],shifts=shifts,overlap=.4,device='cpu',progress=True,num_workers=0)[0]*std
    return dict(zip(m.sources,a))
def save(k,t):
    print(k,t.shape,float(t.abs().max()),flush=True)
    sf.write('stems/'+k+'.flac',t.numpy().T,44100,subtype='PCM_24')
try:
    tracks=run('htdemucs',2)
except Exception:
    traceback.print_exc()
    tracks=run('mdx_extra_q',1)
for k,t in tracks.items():save(k,t)
try:
    # The vocals specialist from the fine-tuned hybrid model group.
    best=run('12c260a1',2)
    save('voices2',best['vocals'])
except Exception:
    traceback.print_exc()
