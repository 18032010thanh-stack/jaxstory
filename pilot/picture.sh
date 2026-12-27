set -eo pipefail
mkdir -p out frames
xvfb-run -a blender -b -t 4 --disable-autoexec --python-exit-code 1 -P pilot/take.py -- "$1" > /tmp/film.log 2>&1 || { tail -40 /tmp/film.log; exit 1; }
tail -10 /tmp/film.log
ffmpeg -loglevel error -framerate 24 -i frames/%04d.png -pix_fmt yuv420p -crf 14 -preset veryfast out/$1.mp4
