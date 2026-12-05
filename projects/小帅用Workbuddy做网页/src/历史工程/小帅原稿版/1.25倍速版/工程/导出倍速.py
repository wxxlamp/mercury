"""沿用本片的连续动画时间轴，原生采样 50 帧画面。"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from fractions import Fraction
import json
import re
import subprocess

delivery = Path(__file__).resolve().parents[1]
project = delivery.parent
source = project / '工程'
speed = Fraction(5, 4)
fps = 50
original_duration = Fraction(str(json.loads((source/'时钟.json').read_text())['duration']))
frames = round(original_duration*fps/speed)
duration = frames/fps
film = delivery/'小帅用WorkBuddy做网页_1.25倍速.mp4'

def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def convert_stamp(m):
    hour, minute, sec, ms = map(int, m.groups())
    total = round(((hour*3600 + minute*60 + sec)*1000 + ms)/speed)
    return f'{total//3600000:02d}:{total//60000%60:02d}:{total//1000%60:02d},{total%1000:03d}'

def audio(tmp):
    dynamics='loudnorm=I=-16:TP=-1.5:LRA=9'
    stretch=f'atempo={float(speed)},'
    cmd=['ffmpeg','-hide_banner','-nostats','-i',str(source/'新混音.wav'),'-vn','-af']
    stats=run([*cmd,stretch+dynamics+':print_format=json','-f','null','-'],capture_output=True,text=True)
    val=json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',stats.stderr).group())
    params=[dynamics,'linear=true','measured_I='+val['input_i'],'measured_LRA='+val['input_lra'],
            'measured_TP='+val['input_tp'],'measured_thresh='+val['input_thresh'],'offset='+val['target_offset']]
    filters=stretch+':'.join(params)+f',aresample=48000,apad,atrim=end_sample={round(duration*48000)},asetpts=N/SR/TB'
    run([*cmd,filters,'-v','error','-ar','48000','-c:a','aac','-b:a','192k',str(tmp/'mix.m4a')])

def render(tmp, i, start, end):
    run(['node',str(source/'render.mjs'),'clip',str(start/fps),str(end/fps),
         str(tmp/f'{i:02d}.mp4'),str(float(speed))])
    print(f'镜头段 {i+1} 完成',flush=True)

def main():
    with TemporaryDirectory(prefix='.出片-',dir=delivery/'工程') as td:
        tmp=Path(td)
        cuts=[*range(0,frames,22*fps),frames]
        with ThreadPoolExecutor(max_workers=4) as pool:
            mix=pool.submit(audio,tmp)
            futures=[pool.submit(render,tmp,i,a,b) for i,(a,b) in enumerate(zip(cuts,cuts[1:]))]
            for task in futures: task.result()
            mix.result()
        manifest=tmp/'parts.txt'
        manifest.write_text(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(cuts)-1)))
        output=tmp/'master.mp4'
        run(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(manifest),'-i',str(tmp/'mix.m4a'),
             '-map','0:v:0','-map','1:a:0','-c','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
             '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(output)])
        output.replace(film)
        srt=(project/'字幕.srt').read_text()
        (delivery/'字幕_1.25倍速.srt').write_text(re.sub(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})',convert_stamp,srt))
    print(f'{duration:.2f} s, {frames} frames',flush=True)
if __name__=='__main__': main()

