"""拼合纯合成段，再按新声音实际词位给镜头和字幕对齐。"""
from pathlib import Path
from difflib import SequenceMatcher
import json,math,re,subprocess,wave
import numpy as np
p=Path(__file__).resolve().parent
sr=24000
def ntext(s):
    return re.sub('[^a-z0-9\u4e00-\u9fff]','',s.lower())
def units(s):
    return len(re.findall(r'[\u4e00-\u9fff]|[A-Za-z]+',s))
def readwav(f):
    with wave.open(str(f)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(sr,1,2)
        return np.frombuffer(w.readframes(w.getnframes()),np.dtype('<i2')).astype('float32')/32768
def writewav(f,x):
    with wave.open(str(f.with_suffix('.part.wav')),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','none'));w.writeframes((np.clip(x,-.999,.999)*32767).astype('<i2').tobytes())
    f.with_suffix('.part.wav').replace(f)
def process(x,flt):
    arg=['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',flt,'-f','f32le','-ar',str(sr),'-ac','1','-']
    return np.frombuffer(subprocess.run(arg,input=x.astype('<f4').tobytes(),capture_output=True,check=True).stdout,'<f4').copy()
def timestamp(s):
    n=round(s*1000)
    return f'{n//3600000:02d}:{n//60000%60:02d}:{n//1000%60:02d},{n%1000:03d}'
def es(x):
    h=240
    return np.sqrt(np.mean(np.pad(x,(0,(-len(x))%h)).reshape(-1,h)**2,axis=1))
def charclock(target,pred,seconds):
    chars='';tms=[];pos=pred['timestamps']+[seconds]
    for j,token in enumerate(pred['tokens']):
        w=ntext(token);a,b=pos[j:j+2]
        chars+=w;tms.extend(list(np.linspace(a,b,len(w),endpoint=False)))
    t=ntext(target)
    xp=[];yp=[]
    for a,b,n in SequenceMatcher(None,t,chars,autojunk=False).get_matching_blocks():
        for k in range(n):
            xp.append(a+k);yp.append(tms[b+k])
    if not xp:raise ValueError(target)
    if xp[0]>0:xp.insert(0,0);yp.insert(0,0.04)
    xp.append(len(t));yp.append(seconds)
    vv=np.interp(np.arange(len(t)+1),xp,np.clip(yp,0,seconds))
    return vv
def local_break(t,env):
    middle=round(t*100)
    lo=max(0,middle-12);hi=min(len(env),middle+17)
    if hi<=lo:return t
    section=np.convolve(env,np.ones(4)/4,'same')[lo:hi]
    anchor=np.arange(lo,hi)/100
    score=(section/(np.percentile(env,80)+1e-6))+np.abs(anchor-t)*.75
    return float(anchor[np.argmin(score)])
def save(pth,obj):
    pth.with_suffix('.tmp').write_text(json.dumps(obj,ensure_ascii=False,indent=1))
    pth.with_suffix('.tmp').replace(pth)
takes=json.loads((p/'全新合成清单.json').read_text())
if len(takes)!=37:raise RuntimeError('音轨尚未完成')
lines=(p/'口播逐句.txt').read_text().splitlines()
asr=json.loads((p/'全新声轨识别.json').read_text())
old=json.loads((p/'旧镜头锚点.json').read_text())
marks={}
for row in (p/'词与镜头落点.txt').read_text().splitlines():
    line,oldtime,keyword=row.split('|');marks.setdefault(int(line),[]).append((float(oldtime),keyword))
ref=asr['连续参考']
raw_rate=sum(units(t['spoken']) for t in takes)/sum(t['seconds'] for t in takes)
ref_rate=units(ref['text'])/ref['duration']
# 以同一段连续参考校准音节密度。保留技术解释与英文发音的阅读余量，并保留每条生成的自然组内速度差。
tempo=float(np.clip(ref_rate*.97/raw_rate,1,1.24))
waves=[readwav(p/'全新声轨片段'/t['file']) for t in takes]
per_level=np.array([np.percentile(es(w),75) for w in waves])
typical=float(np.median(per_level))
cursor=.18
full=[np.zeros(round(sr*cursor),np.float32)]
cues=[];captions=[];points=[(0.,0.)];word_points=[];takes_out=[]
breath={2:.29,6:.36,9:.22,14:.39,18:.25,22:.34,25:.32,28:.39,32:.27,38:.25,40:.31,42:.19,48:.42,50:.28,53:.31,57:.40,61:.25,64:.32,68:.38,74:.40,77:.35,79:.16,81:.71}
for take,wave0,level in zip(takes,waves,per_level):
    first,last=take['first'],take['last']
    recognize=asr[take['file']];local_n=take['seconds']
    sim=SequenceMatcher(None,ntext(take['spoken']),ntext(recognize['text']),autojunk=False).ratio()
    if sim<.72:raise ValueError(('合成与台词差异过大',take['id'],sim,recognize['text']))
    amp=float(np.clip((typical/(level+1e-8))**.55,.78,1.28))
    z=process(wave0*amp, f'highpass=f=55,atempo={tempo:.6f}')
    envelope=es(wave0)
    words=charclock(take['text'],recognize,local_n)
    indexes=[0]
    for line in lines[first-1:last]:indexes.append(indexes[-1]+len(ntext(line)))
    edges=[0.]
    for ix in indexes[1:-1]:
        edges.append(max(edges[-1]+.22,local_break(float(words[ix]),envelope)))
    edges.append(local_n)
    duration=len(z)/sr
    mul=duration/local_n
    takes_out.append(dict(id=take['id'],source=take['file'],start=round(cursor,4),end=round(cursor+duration,4),similarity=round(sim,3)))
    for j,index in enumerate(range(first,last+1)):
        txt=lines[index-1];ca=cursor+edges[j]*mul;cb=cursor+edges[j+1]*mul
        oa,ob=old[index-1]['oldStart'],old[index-1]['oldEnd']
        # 连读分句之间保留极短过渡窗，使旧时钟两次动作能连续通过句界。
        if j+1<len(edges)-1: cb-=.045
        cue=dict(start=round(ca,4),end=round(cb,4),oldStart=oa,oldEnd=ob,text=txt,take=take['id'])
        cues.append(cue)
        points.append((ca,oa))
        candidates=[]
        for ov,kw in marks.get(index,[]):
            at=ntext(txt).find(ntext(kw))
            if at<0:raise ValueError((index,kw,txt))
            actual=cursor+float(words[indexes[j]+at])*mul
            candidates.append([ov,actual,kw])
        # A word at the extreme lip of a cut must not collapse the camera travel into one frame.
        for ov,a,kw in sorted(candidates):
            if not oa<ov<ob:continue
            last_a,last_o=points[-1]
            guard=(cb-ca)/(ob-oa)*.33
            a=np.clip(a,last_a+max(.035,(ov-last_o)*guard),cb-max(.04,(ob-ov)*guard))
            if a<cb-.015 and a>last_a+.01:
                points.append((float(a),ov));word_points.append(dict(line=index,word=kw,actual=round(float(a),4),old=ov))
        points.append((cb,ob))
        subs=re.findall(r'[^，。！？、：；]+[，。！？、：；]*',txt);groups=[]
        for sub in subs:
            if groups and len(groups[-1]+sub)<=24:groups[-1]+=sub
            else:groups.append(sub)
        off=indexes[j];split=[ca]
        for s in groups[:-1]:
            off+=len(ntext(s))
            at=cursor+local_break(float(words[off]),envelope)*mul
            split.append(float(np.clip(at,split[-1]+.18,cb-.18)))
        split.append(cb)
        captions.extend([(a,b,s) for a,b,s in zip(split,split[1:],groups)])
    full.append(z)
    pause=breath.get(last,.21)
    gap=np.zeros(round(sr*pause),np.float32);full.append(gap)
    cursor+=(len(z)+len(gap))/sr
all_a=np.concatenate(full)
# 同一话筒距离感。微量压缩后按成品干声作一次整体响度标定。
active=np.abs(all_a);up=10*np.log10(.035/max(1e-8,float(np.percentile(active,98))**2))
all_a=process(all_a,f'volume={up:.5f}dB,acompressor=threshold=.35:ratio=2.2:attack=10:release=90,alimiter=limit=.775:level=false:latency=true')
cmd=['ffmpeg','-nostats','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','loudnorm=I=-20:TP=-2:LRA=9:print_format=json','-f','null','-']
res=subprocess.run(cmd,input=all_a.astype('<f4').tobytes(),capture_output=True,check=True)
levels=json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',res.stderr.decode()).group())
all_a=process(all_a,f'volume={-20-float(levels["input_i"]):.4f}dB,alimiter=limit=.744:level=false:latency=true')
end=math.ceil(len(all_a)/sr*50)/50
all_a=np.pad(all_a,(0,round(end*sr)-len(all_a)))
points.append((end,298.84))
assert all(b[0]>a[0] and b[1]>a[1] for a,b in zip(points,points[1:])),[(a,b) for a,b in zip(points,points[1:]) if b[0]<=a[0] or b[1]<=a[1]]
writewav(p/'新旁白.wav',all_a)
save(p/'时钟.json',dict(duration=end,pairs=[[round(a,5),round(b,5)] for a,b in points]))
save(p/'对齐.json',cues)
save(p/'动作词实测.json',word_points)
save(p/'声音来源与节奏.json',dict(source='全片37组本机Qwen3-TTS生成',refFrom=248.70,refTo=255.15,refHash=__import__('hashlib').sha256((p.parent/'素材/连续音色样本.wav').read_bytes()).hexdigest(),refText=ref['text'],referenceUnitsPerSecond=ref_rate,unadjustedUnitsPerSecond=raw_rate,tempo=tempo,finalUnitsPerSecond=units(''.join(lines))/end,generatedTakes=takes_out,seconds=end,noRecordedSamplesInMaster=True))
(p.parent/'字幕.srt').write_text('\n\n'.join(f'{i}\n{timestamp(a)} --> {timestamp(b)}\n{s}' for i,(a,b,s) in enumerate(captions,1))+'\n')
(p.parent/'口播稿.md').write_text('# 小帅用 WorkBuddy 做网页\n\n'+'\n\n'.join(t['text'] for t in takes)+'\n')
print('duration',end,'tempo',tempo,'clock',len(points),'cues',len(captions),'ref/tts/final',ref_rate,raw_rate,units(''.join(lines))/end)

