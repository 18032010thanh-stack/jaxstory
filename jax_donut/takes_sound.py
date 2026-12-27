"""Three short, self-contained takes. Timings in frames at 30 fps."""
from pathlib import Path
import json,wave,subprocess
import imageio_ffmpeg as ff
import numpy as np
from piper import PiperVoice
voice=PiperVoice.load('vi_VN-vais1000-medium.onnx')
cuts=[
(258,[(1,78,1,'Sáng nay thằng Ben gọi tô phở đặc biệt, thêm bò viên, thêm trứng.'),
(80,120,1,'Tính tiền nó đưa bài Toán ba điểm.'),
(125,157,1,'Cô bán phở nhìn nó một hồi.'),
(159,234,1.06,'Con ăn hành không cô cho thêm, chứ thịt là hết tiền rồi đó!')]),
(222,[(1,69,1,'Tối đó ba tôi phải ở lại nhà hàng rửa chén.'),
(72,105,1,'Đang rửa thì gặp người quen.'),
(109,140,.98,'Ông giám đốc công ty ba!'),
(152,213,.91,'Ủa, sếp cũng bị giữ lại rửa chén hả?')]),
(303,[(1,85,1,'Chiều đó tôi lấy bài Văn mười điểm mua ly trà sữa bốn chục ngàn.'),
(86,137,1,'Chị bán hàng thối lại bài Văn sáu điểm.'),
(142,193,1,'Đọc hai dòng đầu tôi suýt phun hết trân châu.'),
(202,295,1,'Jax mười lăm tuổi, ngủ vẫn ôm cái gối hình con vịt từ hồi mẫu giáo.')])]
sr=24000
rng=np.random.default_rng(286)
Path('sound').mkdir(exist_ok=True)
for number,(duration,lines) in enumerate(cuts):
    track=np.zeros(duration*800)
    for f,g,pitch,line in lines:
        with wave.open('line.wav','wb') as w:voice.synthesize_wav(line.replace('Jax','Giắc'),w)
        with wave.open('line.wav') as w:
            rate=w.getframerate()
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2')
        a=np.where(np.abs(x)>120)[0]
        x=x[max(0,a[0]-350):a[-1]+800]
        tempo=len(x)/rate*30/(g-f)/pitch
        print(round(tempo,2),line,flush=True)
        args=[ff.get_ffmpeg_exe(),'-v','error','-f','s16le','-ar',str(round(rate*pitch)),'-i','pipe:0','-af',f'atempo={tempo},acompressor=threshold=0.1:ratio=3:makeup=2','-ar',str(sr),'-f','f32le','pipe:1']
        y=np.frombuffer(subprocess.check_output(args,input=x.tobytes()),'<f4').copy()
        y=y[:(g-f+1)*800];y*=.74/max(abs(y));y[-150:]*=np.linspace(1,0,150)
        track[f*800:f*800+len(y)]+=y
    def effect(frame,kind,vol=.1,dur=.18):
        pos=frame*800
        t=np.arange(min(int(dur*sr),len(track)-pos))/sr
        n=rng.standard_normal(len(t))
        if kind=='ceramic':y=np.exp(-21*t)*(np.sin(1470*6.28*t)+.52*np.sin(2300*6.28*t)+.24*n)
        elif kind=='pop':y=np.exp(-32*t)*np.sin(6.28*t*(340+2070*t))
        elif kind=='beat':y=np.exp(-16*t)*np.sin(6.28*t*(154-240*t))
        else:
            y=np.convolve(n,np.ones(6)/4,'same')*np.sin(np.pi*t/dur)**.5
            if kind=='water':y=y*(1+.35*np.sin(91*t))
            if kind=='sip':y=y*(.48+.42*np.sin(104*t))+.3*np.sin(6.28*t*(460+140*t))*np.sin(3.14*t/dur)
            if kind=='rub':y*=.6+.4*np.sin(53*t)
        track[pos:pos+len(t)]+=vol*y
    if number==0:
        effect(41,'ceramic');effect(87,'paper',.08,.31);effect(114,'beat',.22)
        for j in [149,166,183,199]:effect(j,'pop',.16);effect(j+7,'ceramic',.085)
        effect(221,'beat',.24)
    elif number==1:
        effect(0,'water',.034,7.38)
        for j in [1,13,25,37,49,62,111,124,192,205]:
            effect(j,'rub',.063,.31);effect(j+5,'ceramic',.06)
        effect(87,'paper',.052,.52);effect(111,'beat',.22);effect(148,'pop',.13)
    else:
        effect(22,'paper',.08,.33);effect(62,'pop');effect(91,'paper',.084,.37)
        effect(130,'sip',.082,1.13)
        for j in [146,152,157,162]:effect(j,'pop',.15)
        effect(168,'beat',.31);effect(180,'rub',.07,.3);effect(244,'pop')
    with wave.open('sound/%d.wav'%number,'wb') as w:
        w.setparams((1,2,sr,0,'NONE',''));w.writeframes((np.tanh(track*1.42)*32000).astype('<i2').tobytes())
Path('sound/times.json').write_text(json.dumps(cuts,ensure_ascii=False))
