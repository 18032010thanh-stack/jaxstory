"""Reuse approved EP01 isolated clips and the uncut, pitch-lowered stem by commit."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import io,subprocess,numpy as np,soundfile as sf,json
ROOT='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a7e695e681bab026df74810e9a7d5f11dcbc7937/Royalty-Funk/'
def fetch(key,digest):
 path=Path('.inputs')/Path(key).name
 path.parent.mkdir(exist_ok=True)
 if not path.exists():subprocess.run(['curl','-fsSL','--retry','3',ROOT+key,'-o',str(path)],check=True)
 assert sha256(path.read_bytes()).hexdigest()==digest
 return ZipFile(path)
NAMES=[
 'laugh_teasing laugh_short giggle laugh_deep chuckle laugh_group laugh_light laugh_joy laugh_bass laugh_party laugh_mocking laugh_loud laugh_confident',
 'choke_up sniff whimper sob wail cry',
 'sigh disappointed relieved',
 'startle oh surprise inhale panic shock gasp',
 'hit thump swipe boom phone click_run reveal',
 'bell_1 bell_2 bell_3 bell_4 bell_5 bell_6 bell_7 bell_8 bell_9']
EXTRA=dict(zip('Uh Them_mot_sub Lia Chong_tay Chao_dao Pop Tang_so Chuyen_sang_nha Phong_to Vuot_nhe Gio_dien_thoai Cuoi_ket Can_banh Cui_dau Nga Bo_bam Me_bam Banh_khong_lo Bop Dien_thoai_roi'.split(),'grunt increment flip push_up wobble pop count_up wind grow brush raise_phone final_laugh bite bow fall tap_1 tap_2 giant puff drop'.split()))
S=44100
def samples(archive,k):
 a,rate=sf.read(io.BytesIO(archive.read(k)))
 assert rate==S
 return a
def stems():
 a=fetch('Jax-Audio-Royalty-Funk.zip','667df879d01f07ca99ea4a9883027f42c82955f5858ac428d492d0d00291c5fa')
 m=fetch('Slow/Royalty-3-Mixes.zip','3fb6cb334b75683f1451d964bbad4b0fcae10955dc3993f80f5b94ef297af0bb')
 lib={}
 for k in a.namelist():
  if '/' not in k or not k.endswith('.wav'):continue
  j=int(k[:2])
  name=EXTRA[Path(k).stem] if j==7 else NAMES[j-1].split()[int(Path(k).name[:2])-1]
  lib[name]=samples(a,k)
 return samples(m,'Royalty-Funk-Super-Slowed-0.82x.wav'),lib
