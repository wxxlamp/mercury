"""从每组实录的字词时间对齐字幕和画面，把原速品牌录音接在片尾。"""
from pathlib import Path
from difflib import SequenceMatcher
import json,math,re,subprocess,wave
import numpy as np

p=Path(__file__).resolve().parent
sr=24000
load=lambda name:json.loads((p/name).read_text())
def save(name,obj): (p/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1))
def pcm(f):
    with wave.open(str(f)) as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,sr,2)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').copy()
def clean(s):return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
def norm(text):
    return clean(text.replace('Re Act','ReAct').replace('Work Buddy','WorkBuddy'))
def stamps(sec):
    n=round(sec*1000);return f'{n//3600000:02d}:{(n//60000)%60:02d}:{(n//1000)%60:02d},{n%1000:03d}'

rows=[(float(v),s,k) for v,s,k in (l.split('|') for l in (p/'口播与画面落点.txt').read_text().splitlines())]
layout={float(l.split('|')[0]):l.split('|')[1] for l in (p/'字幕定稿.txt').read_text().splitlines()}
assert len(layout)==len(rows)
plan=load('合成计划.json');asr=load('录音识别.json')
chunks=[];length=0;caps=[];pairs=[];takes=[]
def add(a):
    global length
    chunks.append(a);length+=len(a)
def pause(t):add(np.zeros(round(t*sr),dtype='<i2'))
def cue(index,start,end):
    v,t,_=rows[index];marked=layout[v];runs=[]
    for m in re.finditer(r'【([^】]+)】|([^【】]+)',marked):runs.append(dict(text=m[1] or m[2],key=m[1] is not None))
    line=''.join(r['text'] for r in runs)
    assert any(r['key'] for r in runs) and not re.search(r'[，。！？：；、,.!?]$|嗯|呃|哎',line),(v,line)
    caps.append(dict(a=round(start,4),b=round(end,4),line=line,runs=runs))
    pairs.append([start,16.1 if v==21.5 else v])
# These spoken actions carry a second, more precise landmark inside their sentence.
landmarks={-32:[('分析数据',-30.2),('生成',-28.8),('网页',-25.6)],-24:[('拆步骤',-22.9),('调用工具',-21.1),('检查结果',-19.35)],
           0:[('分析这份',4.3)],9:[('三月',11.4)],21.5:[('需求',20.60),('相关信息',21.10),('发给',21.92),('模型',22.16)],
           32.8:[('打开浏览器',35.55)],36.7:[('报错',39.1)],49:[('Agent Loop',55.84)],
           79.3:[('远程控制',81.05)],82.9:[('开着',84.6)],
           178.7:[('重新挂载',181.55)],215:[('网关',217.2),('认证信息',222.07)],
           233.75:[('写权限',234.65),('修改数据',236.67)],249.2:[('装进镜像',252.42)]}
pause(.18)
for t in plan:
    rec=asr[t['file']];tokens=rec['tokens'];ts=rec['timestamps'];f=p/'旁白片段'/t['file'];raw=pcm(f);dur=len(raw)/sr
    # Preserve the natural phrasing of each take, gently narrow unusually slow delivery.
    units=len(re.findall(r'[\u4e00-\u9fff]|[a-zA-Z0-9]+',t['text']))
    tempo=float(np.clip(.48+.52*(4.75*dur/max(1,units)),.94,1.22))
    data=subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',str(f),'-af',f'atempo={tempo:.5f}','-ac','1','-ar',str(sr),'-f','s16le','-'])
    a=np.frombuffer(data,'<i2').copy();ratio=len(a)/len(raw);start=length/sr;end=start+len(a)/sr
    # Keep takes close in loudness without altering their within-sentence dynamics.
    floats=a.astype(float)/32768;active=floats[np.abs(floats)>.018];level=np.sqrt(np.mean(active**2))
    mult=min(1.84,.158/max(.04,level),.925/max(.05,np.abs(floats).max()))
    a=np.rint(a.astype(float)*mult).clip(-32767,32767).astype('<i2')
    add(a);pa=.24 if t['text'][-1] in '？?' else .16
    if t['id'] in [8,14,17,22,28,32,36,41]:pa+=.14
    pause(pa)
    chars='';times=[]
    for j,x in enumerate(tokens):
        cleanx=norm(x);chars+=cleanx
        right=ts[j+1] if j+1<len(ts) else min(dur,ts[j]+.22)
        times.extend(np.linspace(ts[j],right,len(cleanx),endpoint=False))
    intended=norm(''.join(rows[k][1] for k in t['rows']))
    offsets=[];real=[]
    for i,j,n in SequenceMatcher(None,intended,chars,autojunk=False).get_matching_blocks():
        offsets+=list(range(i,i+n));real+=times[j:j+n]
    assert len(offsets)>max(2,len(intended)*.40),(t['id'],rec['text'])
    def timeat(ch):return start+ratio*np.interp(ch,offsets,real)
    offset=0;bounds=[]
    for k in t['rows']:
        bounds.append((k,offset,start if not bounds else timeat(offset)))
        offset+=len(norm(rows[k][1]))
    for j,(k,offset,a0) in enumerate(bounds):
        b0=bounds[j+1][2] if j+1<len(bounds) else end
        cue(k,a0,b0)
        v,spoken,_=rows[k]
        for word,newv in landmarks.get(v,[]):
            pos=norm(spoken).find(norm(word))
            if pos<0:raise ValueError((k,word))
            current=timeat(offset+pos)
            if a0+.09<current<b0-.09:pairs.append([current,newv])
    takes.append(dict(id=t['id'],a=round(start,4),b=round(end,4),speed=round(tempo,4),file=t['file']))
pause(.35);brandstart=length/sr
brand=pcm(p.parent/'素材/品牌片尾_本人.wav')
a=np.rint(brand.astype(float)*10**(-.9/20)).astype('<i2');add(a)
cue(len(rows)-1,brandstart,length/sr)
pad=math.ceil((length/sr+1.2)*50)*480-length;add(np.zeros(pad,dtype='<i2'))
duration=length/sr
pairs.insert(0,[0,-43.11]);pairs.append([duration,299.16])
pairs.sort()
a=np.array(pairs)
assert np.all(np.diff(a,axis=0)>0),[(x,y) for x,y in zip(pairs,pairs[1:]) if x[1]>=y[1]]
grid=np.arange(round(duration*100)+1)/100
raw=np.interp(grid,a[:,0],a[:,1]);window=np.hanning(29);window/=window.sum()
virtual=np.convolve(np.pad(raw,14,mode='edge'),window,'valid')
virtual[0]=raw[0];virtual[-1]=raw[-1]
save('时钟.json',dict(duration=duration,pairs=[[round(x,4),round(y,5)] for x,y in pairs]))
(p/'运镜时钟.json').write_text(json.dumps(dict(duration=duration,pairs=np.column_stack((grid,np.round(virtual,6))).tolist()),separators=(',',':')))
save('字幕重点.json',caps);save('录音剪辑点.json',takes)
with wave.open(str(p/'新旁白.wav'),'wb') as w:
    w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(np.concatenate(chunks).tobytes())
(p.parent/'字幕.srt').write_text('\n\n'.join(f'{i}\n{stamps(c["a"])} --> {stamps(c["b"])}\n{c["line"]}' for i,c in enumerate(caps,1))+'\n')
print('总长',duration,'实录句组',len(takes),'字幕',len(caps),'片尾',brandstart)

