import csv,subprocess as sp
from pathlib import Path
base=Path('.')
base.mkdir(exist_ok=True)
def export(name,a,b,filters):
    n=b-a
    sp.run(['ffmpeg','-v','error','-y','-i','voice.m4a','-af',f'atrim=start={a}:end={b},asetpts=PTS-STARTPTS,pan=mono|c0=c0-c1,{filters},afade=t=in:d=0.008,afade=t=out:st={n-.045}:d=0.045,alimiter=limit=0.84:level=0:latency=1','-c:a','flac',str(base/(name+'.flac'))],check=True)
rows=[
('NF01',0,8.92,'Nền giới thiệu','Đặt dưới giọng kể khi giới thiệu luật chơi',-18),
('NF02',9.23,9.97,'Phản ứng đám đông','Đặt sau khi cả lớp nhận ra sự cố',-15),
('NF03',11.18,16.3,'Nền đối lập','Đệm cho đoạn hé lộ tính cách',-18),
('NF04',17.61,24.04,'Nền hội thoại','Đệm đối thoại ngắn',-18),
('NF05',25.61,26.27,'Âm xẹt kim loại','Đặt theo cú giật hoặc chuyển động đột ngột',-17),
('NF06',26.58,27.19,'Âm trầm rung','Nhấn lúc xuất hiện sự cố',-16),
('NF07',29.48,37.99,'Nền đoạn kết','Hạ nền trước câu cuối',-18)]
with open(base/'index.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['id','start_s','end_s','sound','usage','gain_dB','file','type'])
 for name,a,b,desc,use,gain in rows:
    bed='Nền' in desc
    export(name,a,b,'lowpass=f=760:p=2,lowpass=f=820:p=2,volume=6dB' if bed else 'highpass=f=45,lowpass=f=5100,volume=3dB')
    w.writerow([name,a,b,desc,use,gain,name+'.flac','side_filtered' if bed else 'side_mixed'])
