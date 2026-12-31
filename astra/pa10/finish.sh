set -euo pipefail
echo '715de909e9ebc4b2f6cba1646d7ef805da6d8a3cd2d1f5ab3921987b9924dd03  approved/Teacher.mp4' | sha256sum -c -
sudo apt-get -o Acquire::Retries=3 update -qq
sudo apt-get install -y -qq ffmpeg python3-numpy python3-venv espeak-ng >/dev/null
python3 -m venv voice
if voice/bin/pip install -q 'piper-tts==1.3.0'; then
  voice/bin/python -m piper.download_voices vi_VN-vais1000-medium || echo 'Offline voice fallback available'
fi
python3 library/production-v2/audio-library/original/restore.py --output sounds
/usr/bin/python3 astra/pa10/episode_mix.py
mkdir result
ffmpeg -v error -i approved/Teacher.mp4 -an -c:v copy -video_track_timescale 15360 clips/start.mp4
printf "file 'clips/%s.mp4'\n" start 0 1 2 3 4 5 6 7 8 9 > join.txt
ffmpeg -v error -f concat -safe 0 -i join.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -t 50 -movflags +faststart result/Teacher50.mp4
ffprobe -v error -show_streams -of json result/Teacher50.mp4 > info.json
python3 - <<'PY'
import json
v,a=json.load(open('info.json'))['streams']
assert v['nb_frames']=='1500' and v['width']==1080 and v['height']==1920 and abs(float(v['duration'])-50)<.035
assert a['codec_type']=='audio' and abs(float(a['duration'])-50)<.06
PY
for f in approved/Teacher.mp4 result/Teacher50.mp4; do
 ffmpeg -v error -i "$f" -map 0:v -frames:v 300 -f hash -hash sha256 - > "$f.hash"
done
cmp approved/Teacher.mp4.hash result/Teacher50.mp4.hash
