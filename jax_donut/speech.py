from piper import PiperVoice
import imageio_ffmpeg as ff
import wave
import numpy as np
import subprocess
from pathlib import Path

# Caption phrases follow the approved Vietnamese script.
lines = [
 (0, 2.94, 1, 'Hôm quỹ lớp|mất hai trăm ngàn,|Ben đứng lên|nhận là nó lấy.'),
 (2.98, 3.97, 1, 'Xong túi nó|kêu cạch.'),
 (4, 5.95, 1, 'Ở xóm tôi,|cứ nói dối|là trong túi|mọc ra một viên bi.'),
 (5.95, 7.99, 1, 'Tôi biết rõ lắm,|tại hôm qua|tôi mới chối|vụ ăn bánh của nó.'),
 (8, 10.78, 1, 'Mà sáng nay,|chính mắt tôi|thấy Ben cầm|phong bì quỹ.'),
 (10.8, 11.99, 1, 'Tôi còn là đứa|mách cô.'),
 (12, 13.59, .94, 'Nếu em lấy,|sao lại có bi?'),
 (13.69, 15.48, 1.085, 'Dạ…|cái đó em|mang từ nhà.'),
]
if __name__ == '__main__':
    Path('views').mkdir(exist_ok=True)
    voice = PiperVoice.load('vi_VN-vais1000-medium.onnx')
    sr = 24000
    track = np.zeros(16 * sr)
    for i,(start,end,pitch,script) in enumerate(lines):
        with wave.open('line.wav','wb') as w:
            voice.synthesize_wav(script.replace('|',' '),w)
        with wave.open('line.wav') as w:
            rate=w.getframerate()
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2')
        active=np.flatnonzero(np.abs(x)>140)
        x=x[max(0,active[0]-400):active[-1]+720]
        speed=len(x)/rate/(end-start)
        print(i, speed, flush=True)
        result=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-f','s16le','-ar',str(round(rate*pitch)),'-i','pipe:0','-af',f'atempo={speed/pitch},acompressor=threshold=0.11:ratio=3:makeup=2','-ar',str(sr),'-f','f32le','pipe:1'],input=x.tobytes())
        y=np.frombuffer(result,'<f4')[:round((end-start)*sr)]
        y=y*.8/max(abs(y))
        y[-240:]*=np.linspace(1,0,240)
        track[round(start*sr):round(start*sr)+len(y)]+=y
    rng=np.random.default_rng(23)
    def click(at,freq,level,duration=.14):
        t=np.arange(int(duration*sr))/sr
        sound=np.exp(-38*t)*(np.sin(6.283*freq*t)+.47*np.sin(6.283*freq*2.38*t)+.22*rng.normal(size=len(t)))
        track[round(at*sr):round(at*sr)+len(t)]+=level*sound
    for t in [3.46,15.51]:
        for offset,gain in [(0,.4),(.18,.19),(.27,.09)]:click(t+offset,1520,gain)
    click(7.44,1110,.18)
    click(9.35,320,.10)
    click(15.85,180,.25)
    with wave.open('mix.wav','wb') as w:
        w.setparams((1,2,sr,0,'NONE',''))
        w.writeframes((np.tanh(track*1.45)*32000).astype('<i2').tobytes())
