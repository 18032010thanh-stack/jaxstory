"""Offline source sampling. Retain measurements and observations, never source frames."""
import argparse
import json
import subprocess
from pathlib import Path
from plan import ROOT, sha, need, json_file


def sample(path, start, end):
    cmd = ['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(end-start),
           '-an','-threads','3','-vf','fps=5,scale=36:64,format=gray','-f','rawvideo','-']
    buf = subprocess.check_output(cmd)
    n = 36 * 64
    frames = [buf[i:i+n] for i in range(0,len(buf),n)]
    need(len(frames) == round((end-start)*5), 'Source interval incomplete')
    deltas = [sum(abs(a-b) for a,b in zip(x,y))/n for x,y in zip(frames,frames[1:])]
    return dict(samples=len(frames), peak_change_s=round(start+(1+deltas.index(max(deltas)))/5,2),
                mean_luma_change=round(sum(deltas)/len(deltas),2))


def learn(book, folder):
    for key,src in book['sources'].items():
        path = folder / Path(src['path']).name
        need(sha(path)==src['sha256'], f'{key}: reference changed')
        for row in book['lessons'].values():
            if row['source']==key:
                row['measurement']=sample(path,*row['seconds'])
    return book


def recommend(book, goals):
    ranked = sorted(book['lessons'].items(),key=lambda p:-len(set(goals)&set(p[1]['tags'])))
    return {k:v['principle'] for k,v in ranked if set(goals)&set(v['tags'])}


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source-dir',type=Path)
    ap.add_argument('--book',type=Path,default=ROOT/'lessons.json')
    ap.add_argument('--goal',nargs='+')
    args=ap.parse_args()
    data=json_file(args.book)
    if args.source_dir:
        learn(data,args.source_dir)
    print(json.dumps(recommend(data,args.goal) if args.goal else data,ensure_ascii=False,indent=2))


def direct(book, intentions, views):
    """Transfer shot grammar. The author controls blocking, marks and timing."""
    beats, shots = [], []
    for intent in intentions:
        ranked = recommend(book,intent['goals'])
        need(ranked, f"No references for {intent['goals']}")
        top = book['lessons'][next(iter(ranked))]
        view = top['view']
        beats.append(dict(intent, lessons=list(ranked), focus=top['focus'], view=view))
        if shots and shots[-1]['view']==view and shots[-1]['frames'][1]==intent['frames'][0]:
            shots[-1]['frames'][1]=intent['frames'][1]
        else:
            shots.append(dict(views[view],view=view,frames=list(intent['frames'])))
    return dict(beats=beats,shots=shots,book_sha256=sha(ROOT/'lessons.json'))
