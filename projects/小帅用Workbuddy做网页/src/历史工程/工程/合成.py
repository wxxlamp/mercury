"""在仓库根目录用 .venv/bin/python -B 运行。--sample 生成排版审片图。"""
import bisect
import json
import subprocess
import sys
from pathlib import Path
import wave
from concurrent.futures import ProcessPoolExecutor

from 分镜 import *

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
FPS=24
SCENES=json.loads((HERE/'场次.json').read_text())
NAMES=['一个网页','从销售表到网页','循环在哪里','合上电脑','谁能改这份文件','循环放在哪里','昨天的网页','谁能读取数据','读和写','启动前的准备','再点一次三月']
W,H=1280,720
rng=np.random.default_rng(134)
paper=np.clip(np.array(PAPER)[None,None,:]+rng.normal(0,1.7,(H,W,1)),0,255).astype('uint8')

def label(c,s,t):
    c.line([(58,64),(89,64)],TEAL,4)
    tx(c,104,64,'小帅的工作台',20,NAVY,True,True)
    tx(c,247,64,'/',18,MUTE)
    tx(c,274,64,NAMES[s],20,MUTE,False,True)
    tx(c,1107,64,'情境演示',16,MUTE)

def frame(s,b,p,t,subtitle,scene_t=1):
    im=paper.copy()
    # Keep a stable camera for reading diagrams. On the desk, move toward the object of attention.
    if s in (0,10):
        z=1+.045*ramp(scene_t,0,3.6)
        cx,cy=678,325
        c=Canvas(im,z,cx*(1-z),cy*(1-z))
    elif s==2:
        z=1+.045*(1-ramp(scene_t,0,2.2));c=Canvas(im,z,520*(1-z),295*(1-z))
    else:c=Canvas(im)
    draw(c,s,b,p,t)
    screen=Canvas(im);label(screen,s,t)
    if s not in (0,10):
        # Recurrent speaker portrait stays outside the system diagram.
        screen.oval(82,613,24,24,ICE,NAVY,1.4)
        guy(screen,82,628,.16,t)
        tx(screen,118,614,'小帅的网页任务',15,MUTE,False,True)
    if subtitle:
        screen.txt(640,657,subtitle,31,NAVY,True)
    return im

def sample():
    thumbs=[]
    for s in range(len(SCENES)):
        b=1 if s!=8 else 0;p=.71
        f=frame(s,b,p,4.2,SCENES[s][b+3][:22],3)
        thumbs.append(cv2.resize(f,(384,216),interpolation=cv2.INTER_AREA))
    thumbs.append(np.full_like(thumbs[0],PAPER))
    result=np.vstack([np.hstack(thumbs[j:j+3]) for j in range(0,len(thumbs),3)])
    Image.fromarray(result).save(HERE/'画面检查.jpg',quality=88)

def scene_data():
    meta=json.loads((HERE/'时间线.json').read_text())
    cues=meta['cues']
    starts=[min(c['start'] for c in cues if c['scene']==s) for s in range(len(SCENES))]+[meta['duration']]
    starts[0]=0
    return meta,starts

# Pin visually decisive state changes to the corresponding spoken phrase.
ANCHORS={(1,1):[('假如',.42),('没数',.83)],(1,2):[('改列名',.24),('点三月',.57),('一万五',.71)],
         (3,0):[('电脑关机',.71)],(3,1):[('再关掉电脑',.66)],
         (4,0):[('后写的',.80)],(5,1):[('递回来',.53)],
         (6,1):[('旧环境',.47),('挂回',.68)],(7,1):[('另一种',.50)],
         (8,0):[('读三月',.15),('换成',.48),('停住',.94)],
         (10,0):[('三月',.40),('一万五',.60)]}

def beat_clock(s,sc,bs,b):
    anchors=[(bs[b],0.)]
    cells=[c for c in sc if c['beat']==b]
    for word,phase in ANCHORS.get((s,b),[]):
        cue=next((v for v in cells if word in v['text']),None)
        if cue is None:continue
        u=cue['text'].find(word)/len(cue['text'])
        instant=mix(cue['start'],cue['end'],u)
        if instant>anchors[-1][0]:anchors.append((instant,phase))
    anchors.append((bs[b+1],1.))
    return np.array(anchors).T

def render(s):
    meta,starts=scene_data()
    sc=[c for c in meta['cues'] if c['scene']==s]
    beats=sorted(set(c['beat'] for c in sc))
    bs=[min(c['start'] for c in sc if c['beat']==b) for b in beats]+[starts[s+1]]
    cs=[c['start'] for c in sc]
    clocks=[beat_clock(s,sc,bs,b) for b in beats]
    frames=HERE/'片段';frames.mkdir(exist_ok=True)
    end=math.ceil(starts[s+1]*FPS)
    proc=subprocess.Popen(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(frames/f'{s:02d}.mp4')],stdin=subprocess.PIPE)
    try:
        for n in range(math.ceil(starts[s]*FPS),end):
            t=n/FPS;b=max(0,min(len(beats)-1,bisect.bisect_right(bs,t)-1))
            ci=bisect.bisect_right(cs,t)-1
            sub=sc[ci]['text'] if ci>=0 and t<sc[ci]['end']+.09 else ''
            im=frame(s,b,float(np.interp(t,*clocks[b])),t,sub,t-starts[s])
            proc.stdin.write(im.tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError(s)
    return s

def cue_sound(cues,s,b,word):
    cs=[c for c in cues if c['scene']==s and c['beat']==b]
    match=next((c for c in cs if word in c['text']),cs[0])
    return match['start']+(match['end']-match['start'])*max(0,match['text'].find(word))/max(1,len(match['text']))

def mix_audio():
    meta,starts=scene_data()
    with wave.open(str(HERE/'人声.wav')) as f:
        sr=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype('float32')/32768
    sound=np.zeros_like(voice);gen=np.random.default_rng(42)
    def add(at,clip):
        start=round(at*sr)
        if start>=len(sound):return
        n=min(len(clip),len(sound)-start);sound[start:start+n]+=clip[:n]
    # Original sparse felt-key accompaniment, with room for speech and proof clicks.
    spacing=.56
    harmonies=[(146.83,220,293.66),(123.47,185,246.94),(130.81,196,261.63),(110,164.81,220)]
    for bar,at in enumerate(np.arange(.15,len(voice)/sr,spacing*8)):
        chord=harmonies[bar%4]
        for j,(beat,tone_idx) in enumerate([(0,0),(3,1),(6,2)]):
            freq=chord[tone_idx];ts=np.arange(round(sr*1.38))/sr
            env=(1-np.exp(-ts*32))*np.exp(-ts*3.7)
            snd=.022*env*(np.sin(2*pi*freq*ts)+.27*np.sin(4*pi*freq*ts))
            add(at+spacing*beat,snd)
    cues=meta['cues']
    for scene,beat,word,hz in [(0,1,'拖',740),(1,1,'没数',244),(1,2,'三月',920),(3,0,'关机',210),(4,1,'工作区',550),(6,1,'挂',620),(8,0,'放行',740),(8,0,'停住',260),(10,0,'三月',920)]:
        ts=np.arange(int(sr*.15))/sr
        tap=.085*np.exp(-ts*34)*np.sin(2*pi*hz*ts)+.02*gen.normal(size=len(ts))*np.exp(-ts*100)
        add(cue_sound(cues,scene,beat,word),tap)
    sound[-min(len(sound),sr):]*=np.linspace(1,0,min(len(sound),sr))
    mixed=np.clip(voice+sound,-.98,.98)
    with wave.open(str(HERE/'混音.wav'),'wb') as f:
        f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((mixed*32767).astype('<i2').tobytes())

def main():
    if '--sample' in sys.argv:sample();return
    meta,starts=scene_data()
    with ProcessPoolExecutor(max_workers=3) as ex:
        for s in ex.map(render,range(len(SCENES))):print('已渲染',s+1,flush=True)
    mix_audio()
    (HERE/'片段/顺序.txt').write_text('\n'.join(f"file '{i:02d}.mp4'" for i in range(len(SCENES))))
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',str(HERE/'片段/顺序.txt'),'-i',str(HERE/'混音.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=7','-ar','48000','-c:a','aac','-b:a','128k','-movflags','+faststart',str(OUT/'小帅用Workbuddy做网页.mp4')],check=True)
if __name__=='__main__':main()
