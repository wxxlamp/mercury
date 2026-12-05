"""只补读校音词，重排与音频样本对应的字幕和镜头时间。"""
from pathlib import Path
import json
import wave
import numpy as np

HERE=Path(__file__).resolve().parent
setup=(HERE/'配音.py').read_text().split('scenes=json.loads')[0]
exec(compile(setup,str(HERE/'配音.py'),'exec'))
meta=json.loads((HERE/'时间线.json').read_text())
with wave.open(str(HERE/'人声.wav')) as f:
    source=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').copy()
pos=0; source_pos=0; pieces=[]
for c in meta['cues']:
    a,b=round(c['start']*rate),round(c['end']*rate)
    gap=source[source_pos:a];pieces.append(gap);pos+=len(gap)
    txt=c['text'];pcm=source[a:b]
    if any(k in txt for k in ('ReAct','Codex','index.html')):
        said=txt.replace('ReAct','react').replace('Codex','codex').replace('index.html','index 点 H T M L')
        s=np.array(voice.generate(said,sid=3,speed=1.04).samples,np.float32)
        inds=np.flatnonzero(np.abs(s)>.008);s=s[max(0,inds[0]-int(.035*rate)):inds[-1]+int(.09*rate)]
        level=np.sqrt(np.mean(pcm.astype(float)**2))/max(.001,np.sqrt(np.mean(s**2)))
        pcm=np.clip(s*level,-32000,32000).astype('<i2')
    c['start']=pos/rate;pos+=len(pcm);c['end']=pos/rate;pieces.append(pcm);source_pos=b
pieces.append(source[source_pos:]);samples=np.concatenate(pieces);meta['duration']=len(samples)/rate
with wave.open(str(HERE/'人声.wav'),'wb') as f:
    f.setparams((1,2,rate,0,'NONE','not compressed'));f.writeframes(samples.tobytes())
(HERE/'时间线.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
(OUT/'字幕.srt').write_text('\n\n'.join(f"{n}\n{timecode(c['start'])} --> {timecode(c['end'])}\n{c['text']}" for n,c in enumerate(meta['cues'],1))+'\n')
