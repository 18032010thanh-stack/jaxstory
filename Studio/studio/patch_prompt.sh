set -euo pipefail
file=Jax-EP03-V2-100-Subscribers-1080p.mp4
curl -fsSL --retry 3 "https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/70cc1803b34c91f5eabe3ba3544550e34f40472f/$file" -o "$file"
sha256sum -c studio/history/ep03_v2/SHA256SUMS
target=out/Jax-EP03-V2.1-1080p.mp4
ffmpeg -v error -y -i "$file" -i shot.mkv -filter_complex "[0:v]split=2[a][b];[a]trim=end_frame=848,setpts=N/(30*TB)[x];[b]trim=start_frame=928,setpts=N/(30*TB)[y];[1:v]setpts=N/(30*TB)[patch];[x][patch][y]concat=n=3:v=1:a=0[v]" -map '[v]' -map 0:a -c:a copy -c:v libx264 -preset veryfast -crf 13 -r 30 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart "$target"
cmp <(ffmpeg -v error -i "$file" -map 0:a -c copy -f hash -) <(ffmpeg -v error -i "$target" -map 0:a -c copy -f hash -)
ffprobe -v error -show_streams -show_format -of json "$target" > out/probe.json
python3 -c "import json;a,b=json.load(open('out/probe.json'))['streams'];assert (a['width'],a['height'],a['nb_frames'],a['avg_frame_rate'])==(1080,1920,'1160','30/1') and abs(float(a['duration'])-float(b['duration']))<1/30"
ffmpeg -v error -xerror -i "$target" -vf "select='eq(n,848)+eq(n,884)+eq(n,891)+eq(n,904)+eq(n,927)+eq(n,928)',scale=360:640,tile=3x2" -q:v 2 -frames:v 1 out/review.jpg
ffmpeg -v error -xerror -i "$target" -f null -
(cd out; sha256sum *.mp4 > SHA256SUMS)
