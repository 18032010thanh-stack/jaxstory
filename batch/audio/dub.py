"""Piper speech-only dubbing and edits of owner-supplied original source audio.
No generated music/SFX; source separation is approximate, not clean-stem proof.
"""
import argparse, hashlib, json, math, os, subprocess, wave
from pathlib import Path
import numpy as np
import soundfile as sf
from piper_tts.voice import PiperVoice
from piper_tts.config import SynthesisConfig
p=argparse.ArgumentParser();p.add_argument("--episode");p.add_argument("--manifest",type=Path);p.add_argument("--original",type=Path);p.add_argument("--bed",type=Path);p.add_argument("--vocals",type=Path);p.add_argument("--model",type=Path);p.add_argument("--out",type=Path);a=p.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.manifest.read_text())[a.episode]
assert sha(a.original)==m["source_audio_sha256"], "wrong original owner-supplied track"
sr=48000; n=m["frames"]*1600
a.out.mkdir(parents=True,exist_ok=False); work=a.out.parent/"voice-temp";work.mkdir(exist_ok=False)
def pcm48(path):
    z=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),"-ac","2","-ar",str(sr),"-f","s16le","-"])
    q=np.frombuffer(z,dtype="<i2").reshape(-1,2).copy()
    return np.pad(q[:n],((0,max(0,n-len(q))), (0,0))).astype(np.int32)
original=pcm48(a.original); bed=pcm48(a.bed); isolated_voice=pcm48(a.vocals)
vo=np.zeros((n,2),dtype=np.int32)
voice=PiperVoice.load(a.model)
cues=[];dense=[]
for i,r in enumerate(m["cues"]):
    st=round(r["start"]*sr);en=min(n,round(r["end"]*sr));ln=en-st
    assert ln>0 and 0<=st<en<=n and (not cues or st>=cues[-1]["end_sample"])
    rec=dict(r,start_sample=st,end_sample=en)
    if r.get("visual_only",False):
        assert not r["keep_original_nonverbal"] and not r["text"], "visual-only cue must not contain spoken text"
        rec.update(mode="visual_action_only_no_new_speech")
    elif r["keep_original_nonverbal"]:
        # Restore only the actual user-supplied original nonverbal window; not a synthetic coo.
        f=min(960,ln//3);w=np.ones(ln)
        if f:w[:f]=np.linspace(0,1,f);w[-f:]=np.linspace(1,0,f)
        bed[st:en]=np.rint((1-w[:,None])*bed[st:en]+w[:,None]*original[st:en]).astype(np.int32)
        rec.update(mode="retained_actual_source_nonverbal",potential_overlap_requires_review=True)
    else:
        raw=work/f"cue-{i:03}.wav"
        with wave.open(str(raw),"wb") as f:
            voice.synthesize_wav(r["text"],f,SynthesisConfig(length_scale=.83,noise_scale=.5,noise_w_scale=.333,volume=.85,sentence_silence=.02))
        with wave.open(str(raw),"rb") as f: dur=f.getnframes()/f.getframerate()
        tgt=max(.05,ln/sr-.025); speed=max(1.,dur/tgt)
        if speed>1.35: dense.append({"i":i,"ratio":round(speed,3),"text":r["text"]})
        chain=[];v=speed
        while v>2:chain.append("atempo=2.0");v/=2
        if v>1.0001:chain.append("atempo=%.8f"%v)
        cmd=["ffmpeg","-nostdin","-v","error","-i",str(raw)]
        if chain:cmd+=["-af",",".join(chain)]
        cmd+=["-ac","2","-ar",str(sr),"-f","s16le","-"]
        q=np.frombuffer(subprocess.check_output(cmd),dtype="<i2").reshape(-1,2).astype(np.float64)[:ln]
        if len(q):
            rms=np.sqrt(np.mean(q*q))
            bed_rms=float(np.sqrt(np.mean(bed[st:st+len(q)].astype(np.float64)**2)))
            # Local speech prominence target; never alter original-derived bed for speech loudness.
            goal=min(7000.,max(4800.,1.258925*bed_rms))
            gain=min(1.8,goal/max(1.,rms),24000/max(1.,np.max(np.abs(q))))
            q*=gain
            f=min(160,len(q)//2)
            if f:q[:f]*=np.linspace(0,1,f)[:,None];q[-f:]*=np.linspace(1,0,f)[:,None]
            # Preserve bed; attenuate new VO only if sum would clip.
            b=bed[st:st+len(q)];scale=1.
            active=q!=0
            if np.any(active):
                room=np.where(q>0,32760-b,32760+b)
                lim=np.divide(room,np.abs(q),out=np.full_like(q,100.),where=active)
                scale=max(0.,min(1.,float(np.min(lim[active]))))
            vo[st:st+len(q)]=np.rint(q*scale).astype(np.int32)
        rec.update(mode="Piper_VI_speech",raw_duration_s=round(dur,4),tempo_ratio=round(speed,4),samples=int(len(q)),dense=speed>1.35)
    cues.append(rec)
mix=bed+vo
assert np.max(np.abs(mix))<=32768 and mix.max()<=32767 and mix.min()>=-32768,"actual clipping"
for name,q in (("bed-approx-original",bed),("vo-vi",vo),("mix-vi",mix)):
    assert q.min()>=-32768 and q.max()<=32767
    sf.write(a.out/(name+".flac"),q.astype(np.int16),sr,subtype="PCM_16")
speech=np.zeros(n,dtype=bool)
for r in cues:
 if not r["keep_original_nonverbal"] and not r.get("visual_only",False):speech[r["start_sample"]:r["end_sample"]]=True
b=bed[speech].astype(np.float64).ravel();v=isolated_voice[speech].astype(np.float64).ravel()
corr=float(np.dot(b,v)/max(1,np.linalg.norm(b)*np.linalg.norm(v)))
receipt={"scope":"actual owner-supplied source audio approximate Demucs separation, Piper Vietnamese speech-only candidate; no generated music/SFX, no clean stem claim, no perceptual speech/leakage verification","source_audio_sha256":sha(a.original),"frames":m["frames"],"samples_per_channel":n,"samplerate":sr,"cues":cues,"dense_cues":dense,"approx_bed_vocal_linear_correlation_in_speech_windows":corr,"correlation_is_not_semantic_leakage_proof":True,"model":"Piper 1.9.3, vi_VN-vais1000-medium (CC BY 4.0 corpus attribution)","files":{q.name:sha(q) for q in a.out.glob("*.flac")},"status":"REVIEW_REQUIRED"}
(a.out/"audio-candidate.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
print("Actual Vietnamese speech and source-derived approximate bed, exact samples", n,"dense cues",len(dense),"review required")
