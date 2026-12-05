"""使用原录音口播和本机同音色补句，记录每一个剪辑点与新旧镜头对应。"""
import json
import re
import subprocess
import wave
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
dst=here.parent
sr=24000

def decode(file,flt=None):
    cmd=['ffmpeg','-v','error','-i',str(file),'-vn','-ac','1','-ar',str(sr)]
    if flt:cmd+=['-af',flt]
    return np.frombuffer(subprocess.check_output(cmd+['-f','f32le','-']),dtype='<f4').copy()
def process(buf,flt):
    cmd=['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',flt,'-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,input=buf.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True).stdout,dtype='<f4').copy()
def fade(buf):
    n=min(len(buf)//2,int(sr*.008))
    if n:buf[:n]*=np.linspace(0,1,n);buf[-n:]*=np.linspace(1,0,n)
    return buf
def tc(t):
    n=round(t*1000)
    return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
def level(x):
    n=len(x)//480*480
    rms=np.sqrt((x[:n].reshape(-1,480)**2).mean(1))
    return max(.0001,float(np.percentile(rms,76)))
def wav(file,arr):
    with wave.open(str(file),'wb') as f:
        f.setparams((1,2,sr,0,'NONE','not compressed')); f.writeframes((np.clip(arr,-.999,.999)*32767).astype('<i2').tobytes())
raw=decode(dst/'素材/参考人声.m4a','highpass=f=64')
real_ref=level(raw)
prior=json.loads((dst.parent/'工程/时间线.json').read_text())['cues']
locks=json.loads((here/'录音定时锚点.json').read_text())
guide=[x for x in (here/'旁白剪辑表.txt').read_text().splitlines() if x and not x.startswith('#')]
cursor=0;timeline=[];audio=[];caps=[]
for index,row in enumerate(guide):
    anchor,parts,txt=row.split('|');takes=[]
    for loc in parts.split('+'):
        if loc.startswith('V'):
            vals=decode(here/'补录'/f'{int(loc[1:]):02d}.wav','highpass=f=64')
            vals*=real_ref/level(vals)
        else:
            a,b=map(float,loc.split('-'))
            vals=raw[round(a*sr):round(b*sr)].copy()
        takes.append(fade(vals))
    sample=np.concatenate(takes)
    if ':' in anchor:
        first,stop=map(float,anchor.split(':')); olda,oldb=first,stop
        budget=stop-first
        speed=len(sample)/(budget*sr)
        speed=max(.85,speed)
        if abs(speed-1)>.011:
            sample=process(sample,f'atempo={speed:.7f}')
        fixed=int(round(budget*sr))
        if len(sample)>fixed:
            sample=sample[:fixed]
        gap=round(first*sr)-cursor
    else:
        ix=[int(i)-1 for i in anchor.split(',')];olda=prior[ix[0]]['start'];oldb=prior[ix[-1]]['end']
        gap=round((.17 if index>14 else .29)*sr)
        if index>0 and len(timeline) and olda-timeline[-1]['oldEnd']>.45:gap+=round(.12*sr)
        first,stop=locks[index]
        gap=round(first*sr)-cursor
        fixed=round(stop*sr)-round(first*sr)
        ratio=len(sample)/fixed
        if abs(ratio-1)>.012:sample=process(sample,f'atempo={ratio:.7f}')
        sample=sample[:fixed]
    assert gap>=-1
    audio.append(np.zeros(max(0,gap),np.float32));audio.append(fade(sample));audio.append(np.zeros(max(0,fixed-len(sample)),np.float32))
    cursor=round(stop*sr)
    timeline.append(dict(start=round(first,4),end=round(stop,4),oldStart=round(olda,4),oldEnd=round(oldb,4),text=txt,source=parts))
    # 长句分条，短句原样保留。平均字时只在同一条内分配，句间气口仍照录音。
    units=re.findall(r'[^，。、：！？，？]+[，。、：！？，？]*',txt)
    groups=[]
    for unit in units:
        if groups and len(groups[-1]+unit)<=25: groups[-1]+=unit
        else: groups.append(unit)
    weights=np.array([len(re.sub(r'[A-Za-z]+','aa',x)) for x in groups]);weights=weights/weights.sum()
    splits=[first,*list(first+np.cumsum(weights)*(stop-first))];splits[-1]=stop
    caps.extend([dict(start=t,end=u,text=s) for t,u,s in zip(splits,splits[1:],groups)])
audio.append(np.zeros(round(sr*.89),np.float32))
full=np.concatenate(audio)
# Retain phrase dynamics; gentle compression only catches rare peaks from proximity to the microphone.
full=process(full,'volume=14dB,acompressor=threshold=0.38:ratio=4:attack=6:release=95:knee=2,alimiter=limit=0.76:level=false:latency=true')
result=subprocess.run(['ffmpeg','-nostats','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','loudnorm=I=-20:TP=-2:LRA=9:print_format=json','-f','null','-'],input=full.astype('<f4').tobytes(),capture_output=True,check=True)
stats=json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',result.stderr.decode()).group())
gain=-20-float(stats['input_i'])
full=process(full,f'volume={gain:.2f}dB,alimiter=limit=0.749:level=false:latency=true')
actual_n=cursor+round(sr*.89)
full=np.pad(full[:actual_n],(0,max(0,actual_n-len(full))))
wav(here/'新旁白.wav',full)
(here/'对齐.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=1))
(dst/'字幕.srt').write_text('\n\n'.join(f"{i}\n{tc(r['start'])} --> {tc(r['end'])}\n{r['text']}" for i,r in enumerate(caps,1))+'\n')
(dst/'口播稿.md').write_text('# 小帅用 WorkBuddy 做网页\n\n'+'\n\n'.join(x['text'] for x in timeline)+'\n')
print('时长',len(full)/sr,'语义段',len(timeline),'字幕',len(caps),'峰值',np.max(abs(full)))

