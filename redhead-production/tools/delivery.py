"""Assemble native scene masters with an authorized German mix on GitHub Actions."""
import argparse
import os
import re
import subprocess
from pathlib import Path

from plan import json_file, need, sha, subtitles, validate


def run(*args):
    return subprocess.check_output(args, text=True)


def video_info(path):
    info = run('ffprobe','-v','error','-show_streams','-of','json',str(path))
    import json
    return json.loads(info)['streams']


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('plan',type=Path)
    cli.add_argument('scene_artifacts',type=Path,help='directory with one verified artifact folder per scene ID')
    cli.add_argument('approved_mix',type=Path,help='authorized final de-CH 48 kHz stereo WAV')
    cli.add_argument('--mix-sha256',required=True)
    cli.add_argument('--output',required=True,type=Path)
    a=cli.parse_args()
    need(os.environ.get('GITHUB_ACTIONS')=='true','Assemble only in GitHub Actions')
    plan=validate(json_file(a.plan))
    a.output.mkdir(parents=True,exist_ok=False)
    need(sha(a.approved_mix)==a.mix_sha256,'Mix bytes differ from the approved input')
    audio=video_info(a.approved_mix)
    need(len(audio)==1 and audio[0]['codec_type']=='audio' and audio[0]['sample_rate']=='48000'
         and audio[0]['channels']==2 and audio[0]['time_base']=='1/48000'
         and int(audio[0]['duration_ts'])==plan['frames']*1600,'WAV must have exact episode sample clock')
    filenames=[]
    for scene in plan['scenes']:
        folder=a.scene_artifacts/scene['id']
        picture=folder/(scene['id']+'-master.mp4')
        receipt=json_file(folder/'native-qa.json')
        inp=receipt['input']
        need(receipt['status']=='NATIVE_PREFLIGHT_PASS' and inp['scene']==scene['id']
             and inp['native_sha256']==scene['native']['sha256']
             and inp['plan_sha256']==sha(a.plan) and inp['profile']=='master','Stale render receipt')
        render=json_file(folder/'render-result.json')
        need(render['picture_sha256']==sha(picture) and render['commit']==inp['commit'], 'Scene picture identity mismatch')
        streams=video_info(picture)
        need(len(streams)==1,'Expected a single silent picture stream')
        v=streams[0]
        need(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and [v['width'],v['height']]==[1080,1920]
             and v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==scene['frames'][1]-scene['frames'][0],
             'Incompatible master or missing scene frames')
        path=str(picture.resolve())
        need(re.fullmatch(r'/[A-Za-z0-9_./-]+',path),'Use a clean artifact directory name')
        filenames.append("file '"+path+"'")
    concat=a.output/'concat.txt'
    concat.write_text('\n'.join(filenames)+'\n')
    out=a.output/(plan['id']+'-de-CH.mp4')
    run('ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(concat),
        '-i',str(a.approved_mix),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k',
        '-metadata:s:a:0','language=deu','-movflags','+faststart',str(out))
    streams=video_info(out)
    need(len(streams)==2 and int(streams[0]['nb_frames'])==plan['frames']
         and streams[1]['tags']['language']=='deu','Final MP4 clock or language mismatch')
    run('ffmpeg','-nostdin','-v','error','-xerror','-i',str(out),'-f','null','-')
    srt=out.with_suffix('.srt')
    srt.write_text(subtitles(plan))
    (a.output/'SHA256SUMS').write_text(f'{sha(out)}  {out.name}\n{sha(srt)}  {srt.name}\n')
    concat.unlink()
    print('DECODE_PASS; visual and audio release approval remains separate')


if __name__=='__main__':
    main()
