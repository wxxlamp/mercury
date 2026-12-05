"""分段绘制，然后用同一份 50 fps 时间轴合并画面和旁白。"""
import argparse
import concurrent.futures
import json
import math
from pathlib import Path
import re
import subprocess

p=Path(__file__).resolve().parent
root=p.parent
parts=p/'画面'
parts.mkdir(exist_ok=True)
# Boundaries align to frame edges, and partition points correspond to the actual voice.
duration=json.loads((p/'时钟.json').read_text())['duration']
cuts=[*range(0,math.ceil(duration),22),duration]
film=root/'小帅用WorkBuddy做网页_小帅原稿版.mp4'
def run(args,**kw):
    return subprocess.run(args,cwd=p,check=True,**kw)
def segment(i):
    target=parts/f'{i:02d}.mp4'
    temp=parts/f'{i:02d}.work.mp4'
    run(['node','render.mjs','clip',str(cuts[i]),str(cuts[i+1]),str(temp)])
    temp.replace(target)
    print(f'已完成 {cuts[i]:.2f}–{cuts[i+1]:.2f}',flush=True)
def background():
    run(['ffmpeg','-v','error','-y','-i','无旁白分轨.wav','-c:a','aac','-b:a','192k',
         '-ar','48000',str(root/'音乐环境与动作声.m4a')])
def master_audio():
    inp='新混音.wav'
    lv='loudnorm=I=-16:TP=-1.5:LRA=9'
    res=run(['ffmpeg','-hide_banner','-nostats','-i',inp,'-af',lv+':print_format=json','-f','null','-'],
            capture_output=True,text=True)
    stats=json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',res.stderr).group())
    ctl=':'.join([lv,'linear=true','measured_I='+stats['input_i'],'measured_LRA='+stats['input_lra'],
       'measured_TP='+stats['input_tp'],'measured_thresh='+stats['input_thresh'],'offset='+stats['target_offset']])
    samples=round(cuts[-1]*48000)
    ctl+=f',aresample=48000,apad,atrim=end_sample={samples},asetpts=N/SR/TB'
    run(['ffmpeg','-nostdin','-v','error','-y','-i',inp,'-af',ctl,'-ar','48000',
         '-c:a','aac','-b:a','192k','-movflags','+faststart',str(p/'立体声母带.m4a')])
def mux():
    manifest=parts/'完整顺序.txt'
    manifest.write_text(''.join("file '%02d.mp4'\n"%i for i in range(len(cuts)-1)))
    temp=parts/'总装.work.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(p/'立体声母带.m4a'),
         '-map','0:v','-map','1:a','-c:v','copy',
         '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
         '-c:a','copy','-movflags','+faststart',str(temp)])
    temp.replace(film)
def excerpt():
    # Both excerpts come from the delivered master and keep its live narration.
    captions=json.loads((p/'字幕重点.json').read_text())
    end=next(c['b'] for c in captions if c['line'].endswith('Agent Loop'))
    for start,seconds,name in [(0,round(end*50)/50,'开场试看.mp4')]:
        run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',str(film),'-t',str(seconds),'-map','0',
             '-c:v','libx264','-preset','veryfast','-crf','16','-threads','3','-video_track_timescale','50000',
             '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(root/name)])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=['render','audio','mix','excerpt'])
    parser.add_argument('which',type=int,nargs='*')
    opts=parser.parse_args()
    if opts.phase=='render':
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(segment,opts.which or range(len(cuts)-1)))
    elif opts.phase=='audio':
        background()
        master_audio()
    elif opts.phase=='mix':
        mux()
    else:
        excerpt()
