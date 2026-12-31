set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg python3-numpy python3-venv espeak-ng >/dev/null
python3 -m venv voice
if voice/bin/pip install -q 'piper-tts==1.3.0'; then
  voice/bin/python -m piper.download_voices vi_VN-vais1000-medium || echo 'Offline voice fallback available'
fi
python3 library/production-v2/audio-library/original/restore.py --output sounds
/usr/bin/python3 astra/pa10/mix.py
mkdir result
printf "file 'clips/%s.mp4'\n" 0 1 2 3 4 > join.txt
ffmpeg -v error -f concat -safe 0 -i join.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -t 10 -movflags +faststart result/Teacher.mp4
ffmpeg -v error -i result/Teacher.mp4 -filter_complex 'fps=10,scale=288:512:flags=lanczos,split[u][v];[u]palettegen=max_colors=192[p];[v][p]paletteuse=dither=bayer:bayer_scale=4' -loop 0 result/Teacher.gif
ffprobe -v error -show_streams -of json result/Teacher.mp4 > info.json
python3 - <<'PY'
import json
v,a=json.load(open('info.json'))['streams']
assert v['nb_frames']=='300' and v['width']==1080 and v['height']==1920
assert a['codec_type']=='audio' and abs(float(a['duration'])-10)<.06
PY
