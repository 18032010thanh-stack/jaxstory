from piper import PiperVoice
import wave,os
os.mkdir('out')
v=PiperVoice.load('vi_VN-vais1000-medium.onnx')
for i,line in enumerate(open('story.txt')):
 with wave.open(f'{i}.wav','wb') as w:v.synthesize_wav(line.strip(),w)
 with wave.open(f'{i}.wav') as w:print(i,round(w.getnframes()/w.getframerate(),2),line.strip())
