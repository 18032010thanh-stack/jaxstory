"""Check the video stream, frame rate and every packet timestamp after assembly."""
import subprocess, sys, json, hashlib
from pathlib import Path
from fractions import Fraction

def verify(path, report):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == report['sha256'], digest
    data = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_packets',
        '-show_entries', 'packet=pts,dts,duration', '-of', 'json', str(path)]))
    stream, = data['streams']
    assert stream['codec_type'] == 'video' and stream['codec_name'] == 'h264'
    from story import TOTAL,SHOTS
    size = (1080,1920)
    assert (stream['width'], stream['height']) == size
    assert report['scenes']==35 and report['shots']==len(SHOTS) and report['review']==3*len(SHOTS)
    assert Fraction(stream['avg_frame_rate']) == Fraction(stream['r_frame_rate']) == 30
    packets = data['packets']
    assert len(packets) == int(stream['nb_frames']) == report['frames'] == TOTAL
    unit = Fraction(stream['time_base'])
    assert stream['duration_ts'] * unit == Fraction(TOTAL,30)
    for i, packet in enumerate(packets):
        assert packet['pts'] == packet['dts'] and packet['pts'] * unit == Fraction(i,30), i
        assert packet['duration'] * unit == Fraction(1,30), i
    print(f'H.264 | {size[0]} × {size[1]} | 30 fps | {TOTAL} frames | {TOTAL/30:.3f} s | video only')
    print('SHA-256', digest)

if __name__ == '__main__':
    verify(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))
