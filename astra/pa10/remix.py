import csv,zipfile,subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
R=48000; N=50*R
with zipfile.ZipFile(next(Path('bank').glob('*.zip'))) as z:z.extractall('bank')
root=Path('bank')
align={Path(r['file']).stem:int(r['suggested_alignment_sample']) for r in csv.DictReader(open(root/'SFX_INDEX.csv',encoding='utf-8-sig'))}
files={p.stem:p for p in root.rglob('*.wav')}
voice=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','source/Teacher50.mp4','-vn','-ar','48000','-ac','1','-f','f32le','-']),'<f4')[:N]
assert len(voice)==N
music,sr=sf.read(next(root.glob('MUSIC_ORIGINAL/teacher*.flac')))
assert sr==R
bed=np.zeros((N,2));fx=np.zeros_like(bed)
log=open('out/Teacher50-cues.csv','w',encoding='utf-8-sig')
w=csv.writer(log);w.writerow('scene frame event asset_id gain_dB pan onset_sample'.split())
def db(g):return 10**(g/20)
def cue(scene,f,event,name,g,pan=0):
    x,sr=sf.read(files[name]);assert sr==R
    onset=align.get(name,int(np.argmax(abs(x)>abs(x).max()*.01)))
    a=f*1600-onset
    x=x[:N-a]
    fx[a:a+len(x)]+=x[:,None]*np.sqrt([1-pan,1+pan])*db(g)
    w.writerow([scene,f,event,name,g,pan,f*1600])
for scene,f,event,name,g,p in [
('hook',2,'Thầy bị mời','soft_low_pulse_v01',-8,0),
('class',100,'Giơ tay','Teacher_V2_cloth_movement_custom',-11,.2),
('live',178,'Lộ mic áo','soft_low_pulse_v02',-9,0),
('class',302,'Quay nhìn','short_whip_v01',-10,-.28),
('class',310,'Cả lớp chuyển động','cloth_fold_v02',-12,.35),
('class',350,'Phản ứng tóc đỏ','Teacher_V2_reaction_punctuation_custom',-11,0),
('call',420,'Chuyển về điện thoại','pa_crackle_v02',-15,.12),
('call',562,'Nhấn câu Ai mà biết','rubber_cartoon_v02',-14,0),
('test',608,'Giở đề','Teacher_V2_paper_flutter_custom',-7,-.18),
('test',643,'Giấy hạ xuống','Teacher_V2_paper_contact_custom',-9,-.3),
('test',747,'Lộ yêu cầu xác minh','soft_low_pulse_v01',-9,0),
('test',795,'Ngẩng mặt','short_whip_v03',-12,.12),
('test',896,'Trượt tờ đề','paper_swipe',-11,.26),
('test',907,'Cắt sang bạn cùng lớp','comedy_dry_pop',-11,.14),
('mic',995,'Nhận ra đèn đỏ','Teacher_V2_reaction_punctuation_custom',-7,0),
('mic',1012,'Thầy tái mặt','soft_low_pulse_v02',-8,0),
('answer',1150,'Giơ tay','cloth_fold_v01',-12,-.14),
('answer',1181,'Cả lớp đồng thanh','short_whip_v02',-12,.14),
('father',1237,'Bước trái','tile_v01',-10,-.4),
('father',1256,'Bước phải','tile_v02',-11,-.26),
('father',1274,'Đưa sổ','paper_flip_v02',-10,-.16),
('mother',1384,'Mời má con','comedy_dry_pop',-10,-.13),
('end',1482,'Loa phát câu cuối','Teacher_V2_pa_crackle_custom',-11,0)]:
    cue(scene,f,event,name,g,p)
# Return to the opening motif as the test is revealed, then play the full ending.
def beat(n):return round(n*R*60/138)
cut=beat(48);back=beat(24);fade=round(.06*R)
bed[:cut]=music[:cut]
bed[cut:cut+len(music)-back]=music[back:]
u=np.linspace(0,1,fade)[:,None]
bed[cut-fade:cut]=music[cut-fade:cut]*(1-u)+music[back-fade:back]*u
w.writerow(['score',0,'Opening to beat 48','Teacher_V1_138',0,0,0])
w.writerow(['score',round(cut/1600),'Return to beat 24 through finale','Teacher_V1_138',0,0,cut])
# Keep a short natural tail under the last speaker shot.
bed[cut+len(music)-back-int(.18*R):cut+len(music)-back]*=np.linspace(1,0,int(.18*R))[:,None]
sf.write('out/Teacher50-BGM.flac',bed,R,subtype='PCM_16')
with zipfile.ZipFile('out/JAX-Audio-Teacher50.zip','w') as archive:
    for f in root.rglob('*'):
        if f.is_file() and f.suffix!='.zip':archive.write(f,str(f.relative_to(root)))
    archive.write('out/Teacher50-BGM.flac','EDITS/Teacher50-BGM.flac')
    archive.writestr('EDITS/README.txt','Teacher50, 48 kHz stereo. Original Teacher V1 138 BPM score, beat 48 returns to beat 24. No speech or effects. Original manifests cover the original bank only.')
gain=min(-2,-26-20*np.log10(np.sqrt(np.mean(bed*bed))))
bed*=db(gain)
w.writerow(['music_bus',0,'Music level','Teacher_V1_138',round(gain,2),0,0])
for a,b in [(1.0,1.48),(3.21,4.23),(5.32,5.58),(5.85,6.52),(7.04,8.55),(12.91,13.96),(18.78,19.74),(24.78,26),(29.95,31.98),(38.06,38.81),(32.98,34.52),(43.12,44.5),(46.04,47.33),(48.55,49.45)]:
    i,j=round(a*R),round(b*R)
    bed[i-3600:i]*=np.linspace(1,.39,3600)[:,None]
    bed[i:j]*=.39
    bed[j:j+10080]*=np.linspace(.39,1,10080)[:,None]
    w.writerow(['duck',round(a*30),f'until {b}s','Teacher_V1_138',-8.18,0,i])
log.close()
mix=voice[:,None]+bed+fx
mix*=.87/max(.88,np.max(abs(mix)))
sf.write('stereo.wav',mix,R,subtype='PCM_24')
