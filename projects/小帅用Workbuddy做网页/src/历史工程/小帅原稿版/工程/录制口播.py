"""用本片原声样本合成连续句群，保留可重新生成的分段和实际时长。"""
from pathlib import Path
import hashlib, json, os, re, sys, wave
import numpy as np
p=Path(__file__).resolve().parent
rows=[l.split('|') for l in (p/'口播与画面落点.txt').read_text().splitlines() if l.strip()]
sections=[-43,-17,0,21.5,49,62.4,75.9,96.5,112.8,133.7,140.85,154.4,166,183.3,197.95,211.65,223.6,243.9,262.1,273,292.1,299]
out=p/'旁白片段';out.mkdir(exist_ok=True)
ref=p.parent/'素材/连续音色样本.wav'
ref_text='这个时候呢，小帅又问，明天的数字它能自动更新吗？这个时候我们就要从销售系统取数。'
groups=[]
for i,(v,text,key) in enumerate(rows[:-1]):
    if key not in text:raise ValueError((i,key))
    if not groups or float(v) in sections or len(''.join(rows[k][1] for k in groups[-1]))+len(text)>59: groups.append([])
    groups[-1].append(i)
plan=[]
for i,ids in enumerate(groups):
    text=''.join(rows[k][1] for k in ids)
    spoken=text.replace('WorkBuddy','Work Buddy').replace('PPT','P P T').replace('API','A P I').replace('ReAct','Re Act')
    if i in (4,17,25) and not spoken.startswith('那么'): spoken='嗯，'+spoken
    fixpath=p/'重读.json';fix=json.loads(fixpath.read_text()) if fixpath.exists() else {}
    seed=725+i*17
    if str(i+1) in fix:
        setting=fix[str(i+1)];spoken=setting.get('text',spoken);seed=setting.get('seed',seed)
    parts=fix.get(str(i+1),{}).get('parts',[spoken])
    token=hashlib.sha256(f'{spoken}::{seed}'.encode()).hexdigest()[:9] if len(parts)==1 else hashlib.sha256(json.dumps([parts,seed],ensure_ascii=False).encode()).hexdigest()[:9]
    plan.append(dict(id=i+1,rows=ids,text=text,spoken=spoken,parts=parts,seed=seed,file=f'{i+1:02d}_{token}.wav'))
(p/'合成计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=1))
paras=[]
adlibs={t['rows'][0] for t in plan if t['spoken'].startswith('嗯，')}
for i,(v,t,k) in enumerate(rows):
    if float(v) in sections or not paras:paras.append('')
    paras[-1]+=('嗯，' if i in adlibs else '')+t
(p.parent/'口播稿.md').write_text('# 小帅想用 WorkBuddy 做一个网页\n\n'+'\n\n'.join(paras)+'\n')
if '--plan' in sys.argv: print('组数',len(plan),'字数',sum(len(a['text']) for a in plan));sys.exit()
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import mlx.core as mx
from mlx_audio.tts.utils import load_model
model=load_model('/Users/wxx/Movies/自媒体/20261101/工程/第二集/音色试音/模型/Qwen3-TTS-0.6B-Base-4bit')
for t in plan:
    dest=out/t['file']
    if dest.exists():continue
    chunks=[]
    for j,spoken in enumerate(t['parts']):
        if j:chunks.append(np.zeros(2400,dtype='float32'))
        mx.random.seed(t['seed']+j*29)
        for result in model.generate(text=spoken,ref_audio=str(ref),ref_text=ref_text,lang_code='chinese',temperature=.67,top_k=48,top_p=.92,repetition_penalty=1.4,max_tokens=470,stream=True,streaming_interval=4):
            mx.eval(result.audio);chunks.append(np.asarray(result.audio,dtype=np.float32).reshape(-1))
    a=np.concatenate(chunks);rms=np.sqrt(np.mean(a[:len(a)//240*240].reshape(-1,240)**2,axis=1))
    active=np.flatnonzero(rms>max(.0006,np.percentile(rms,82)*.06))
    if len(active)==0 or not np.isfinite(a).all():raise ValueError(t)
    a=a[max(0,int(active[0])*240-1200):min(len(a),(int(active[-1])+1)*240+1680)].copy()
    a[:120]*=np.linspace(0,1,120);a[-120:]*=np.linspace(1,0,120)
    with wave.open(str(dest.with_suffix('.part')),'wb') as f:
        f.setparams((1,2,24000,0,'NONE','not compressed'));f.writeframes((np.clip(a,-.999,.999)*32767).astype('<i2').tobytes())
    dest.with_suffix('.part').replace(dest);print(t['id'],round(len(a)/24000,2),t['text'],flush=True)

