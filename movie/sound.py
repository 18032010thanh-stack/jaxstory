import subprocess,os
assert os.environ.get('GITHUB_ACTIONS')=='true'
fx=[('ui_pop_0',39.9,.76,.85),('ui_pop_0',19.4,1.05,1),('ui_maximize_0',22.76,.46,.8),('ui_toggle_1',24.48,.8,1),('ui_confirm_0',24.64,.76,1.04),('ui_drop_0',23.38,.58,.65),('ui_pop_0',37.45,.55,.75),('ui_pop_0',37.67,.48,1.12)]
for k in range(13):fx.append(('step_tile_'+str(1+2*(k%2)),38.15+k*.15,.26+k*.021,1.04+.06*(k%3)))
cmd=['ffmpeg','-y','-loglevel','error','-i','out/silent.mp4','-i','input/track.m4a']
cmd+=['-i','input/laugh.mp3']
fs=["[1:a]aresample=48000,volume='0.89-0.69*clip(min((t-1.34)/0.1,(2.54-t)/0.18),0,1)':eval=frame[bed]", "[2:a]atrim=start=0.34:end=1.26,asetpts=PTS-STARTPTS,aresample=48000,volume=21dB,acompressor=threshold=0.44:ratio=5:attack=1:release=60:makeup=1.28,adelay=1440:all=1[laugh]"]
streams='[bed][laugh]'
for j,(name,t,vol,rate) in enumerate(fx):
 cmd+=['-i','input/'+name+'.wav']
 fs.append(f'[{j+3}:a]aresample=48000,asetrate={round(48000*rate)},aresample=48000,volume={vol},adelay={int(t*1000)}:all=1[f{j}]')
 streams+=f'[f{j}]'
fs.append(streams+f'amix=inputs={len(fx)+2}:duration=first:normalize=0,alimiter=limit=0.94:level=0:latency=1,afade=t=out:st=40.57:d=0.23[a]')
subprocess.run(cmd+['-filter_complex',';'.join(fs),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-t','40.8','-movflags','+faststart','out/EP01.mp4'],check=True)
