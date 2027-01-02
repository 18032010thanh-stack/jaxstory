"""Create de-CH dialogue stems and mix only an authorized, separate sound bed."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import tempfile
import wave

import numpy as np
from piper import PiperVoice

from plan import json_file, need, sha, subtitles, validate


def decode(path, channels, filters='aresample=48000'):
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
        '-af',filters,'-map','0:a:0','-ac',str(channels),'-ar','48000','-f','f32le','-'])
    return np.frombuffer(data,'<f4').copy().reshape(-1,channels)


def save(path, samples):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(samples.shape[1])
        f.setsampwidth(2)
        f.setframerate(48000)
        f.writeframes(np.round(samples*32767).astype('<i2').tobytes())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--model',type=Path,required=True)
    p.add_argument('--bed',type=Path,help='Authorized music, ambience and effects aligned to this episode')
    p.add_argument('--bed-sha256')
    p.add_argument('--speech-rms',type=float,default=.13)
    a=p.parse_args()
    need(os.environ.get('GITHUB_ACTIONS')=='true','Use an authorized GitHub Actions runner')
    need(.04<=a.speech_rms<=.25,'Target speech RMS must fit the bounded sensible range')
    plan=validate(json_file(a.plan))
    need(sha(a.model)=='9df1c43c61149ef9b39e618e2b861fbe41e1fcea9390b2dac62e8761573ea4f1','Unexpected Piper model')
    need(sha(Path(str(a.model)+'.json'))=='6de734444e4c3f9e33b7ebe2746dbc19b71e85f613e79c65acf623200b99a76a','Unexpected Piper configuration')
    voice=PiperVoice.load(a.model,use_cuda=False)
    dialogue=np.zeros((plan['frames']*1600,1),dtype=np.float32)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'cue.wav'
        for scene in plan['scenes']:
            for cue in scene.get('dialogue',[]):
                with wave.open(str(f),'wb') as wav:
                    voice.synthesize_wav(cue['text'].replace('\n',' '),wav)
                audio=decode(f,1)
                active=np.flatnonzero(np.abs(audio[:,0])>.004)
                need(len(active)>0,'Empty German speech take')
                a0,z0=(scene['frames'][0]+n for n in cue['frames'])
                available=(z0-a0)*1600-480
                ratio=max(1.,(active[-1]-active[0]+480)/available)
                need(ratio<=1.28,f'{scene["id"]}: shorten the German cue or allocate more time: {cue["text"]}')
                if ratio>1:
                    audio=decode(f,1,f'atempo={ratio:.5f},aresample=48000')
                    active=np.flatnonzero(np.abs(audio[:,0])>.004)
                audio=audio[max(0,active[0]-160):active[-1]+241]
                need(len(audio)<=available,'Speech still exceeds cue')
                peak=float(np.max(np.abs(audio)))
                rms=float(np.sqrt(np.mean(np.square(audio))))
                audio*=min(a.speech_rms/rms,.88/peak)
                audio[:100]*=np.linspace(0,1,100)[:,None]
                audio[-160:]*=np.linspace(1,0,160)[:,None]
                dialogue[a0*1600+240:a0*1600+240+len(audio)]=audio
                rows.append({'scene':scene['id'],'role':cue['actor'],'frames':[a0,z0],'tempo':round(ratio,4),'samples':len(audio)})
    mix=np.repeat(dialogue,2,axis=1)
    if a.bed is not None:
        need(sha(a.bed)==a.bed_sha256,'Authorized bed identity mismatch')
        bed=decode(a.bed,2)
        need(bed.shape==mix.shape,'Authorized bed must match the exact episode clock')
        mix+=bed
    peak=float(np.max(np.abs(mix)))
    gain=min(1.,.94/max(1e-8,peak))
    a.output.mkdir(parents=True,exist_ok=False)
    save(a.output/'de-CH-dialogue.wav',dialogue)
    save(a.output/'de-CH-mix.wav',mix*gain)
    (a.output/'de-CH.srt').write_text(subtitles(plan))
    (a.output/'audio-qa.json').write_text(json.dumps(dict(
        locale='de-CH',voice_model='Piper Thorsten high (de_DE accent)',
        bed_sha256=a.bed_sha256 if a.bed else None,peak=float(np.max(np.abs(mix*gain))),
        applied_gain=gain,mix_sha256=sha(a.output/'de-CH-mix.wav'),cues=rows,
        listening_review='pending'),ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
