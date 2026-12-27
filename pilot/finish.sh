set -euo pipefail
mkdir -p review
D=pilot/takes
python3 pilot/mix.py
ffmpeg -hide_banner -loglevel error -y -i "$D/offer.mp4" -i "$D/pull.mp4" -i "$D/snap.mp4" -i "$D/grief.mp4" -i out/mix.wav -i out/Pilot-EN.srt \
-filter_complex "[1:v]split=3[a][b][c];[a]trim=end_frame=91,setpts=PTS-STARTPTS[punch];[b]trim=start_frame=102:end_frame=131,setpts=PTS-STARTPTS,fps=24,tpad=stop_mode=clone:stop=11[dave];[c]trim=start_frame=131,setpts=PTS-STARTPTS[return];[0:v][punch][dave][return][2:v][3:v]concat=n=6:v=1:a=0,fps=24,fade=t=out:s=710:n=10,setsar=1[v];[4:a]loudnorm=I=-16:TP=-1.5:LRA=10,aresample=48000[aud]" \
-map '[v]' -map '[aud]' -map 5:s -metadata:s:s:0 language=eng -metadata:s:a:0 language=eng -c:s mov_text -disposition:s:0 0 -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart review/JAX-Puppet-Pilot-30s.mp4
cp out/Pilot-EN.srt review/
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of json review/JAX-Puppet-Pilot-30s.mp4 >review/probe.json
cat review/probe.json
python3 - <<'PY'
import json
v,a,s=json.load(open('review/probe.json'))['streams']
assert (v['width'],v['height'],v['nb_frames'])==(1280,720,'720')
assert all(abs(float(t['duration'])-30)<.04 for t in [v,a])
PY
