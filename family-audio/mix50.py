import subprocess as sp
a=['ffmpeg','-y','-v','error','-i','source/Teacher50.mp4']
# id, timeline start, source in, duration, dB, balance
items=[(1,0,0,8.85,-10,0),(2,10.07,0,.74,-7,-.28),(4,10.72,0,6.41,-10,0),(3,17.14,0,4.83,-11,0),(5,20.27,0,.62,-8,.15),(7,22.08,0,8.01,-10,0),(6,32.93,0,.61,-6,0),(4,34.66,1.5,4.55,-10,0),(2,39.75,.08,.62,-12,.29),(3,40.93,0,5.05,-9,0),(6,46.94,0,.54,-10,0)]
filters=['[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[voice]']
for i,(n,t,s,d,g,p) in enumerate(items,1):
 a+=['-i',f'NF{n:02}.flac']
 fade=.29 if d>2 else .055
 onset=.09 if d>2 else .005
 filters.append(f'[{i}:a]atrim=start={s}:duration={d},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d={onset},afade=t=out:st={d-fade}:d={fade},volume={g}dB,pan=stereo|c0={1-p}*c0|c1={1+p}*c0,adelay={round(t*1000)}:all=1[x{i}]')
filters.append('[voice]'+''.join(f'[x{i}]' for i in range(1,len(items)+1))+f'amix=inputs={len(items)+1}:duration=first:normalize=0,volume=-0.7dB,alimiter=limit=0.87:attack=5:release=60:level=0:latency=1,atrim=duration=50[m]')
sp.run(a+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[m]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','Teacher50-JaxFamily.mp4'],check=True)
