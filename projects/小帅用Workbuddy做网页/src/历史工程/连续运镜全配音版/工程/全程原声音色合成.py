"""固定一段原录音作音色提示。每个 take 只把新生成的语音写入片段。"""
import hashlib,json,os,re,sys,wave
from pathlib import Path
p=Path(__file__).resolve().parent
out=p/'全新声轨片段';out.mkdir(exist_ok=True)
ref=p.parent/'素材/连续音色样本.wav'
text='这个时候呢，小帅又问，明天的数字它能自动更新吗？这个时候我们就要从销售系统取数。'
ends=[2,4,6,9,11,12,14,16,18,20,22,25,28,30,32,35,38,40,42,44,47,48,50,53,56,57,59,61,64,66,68,70,72,74,77,79,81]
lines=(p/'口播逐句.txt').read_text().splitlines()
assert len(lines)==81 and ends[-1]==81
fixes=json.loads((p/'重读指令.json').read_text()) if (p/'重读指令.json').exists() else {}
os.environ['HF_HUB_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model
model=load_model('/Users/wxx/Movies/自媒体/20261101/工程/第二集/音色试音/模型/Qwen3-TTS-0.6B-Base-4bit')
ref_hash=hashlib.sha256(ref.read_bytes()).hexdigest()
takes=[];start=0
for group,last in enumerate(ends,1):
    target=''.join(lines[start:last]); first=start+1; start=last
    spoken=target.replace('WorkBuddy','Work Buddy').replace('Agent Loop','Agent Loop').replace('index.html','index 点 H T M L')
    spoken=fixes.get(str(group),{}).get('spoken',spoken)
    seed=fixes.get(str(group),{}).get('seed',314+group*11)
    key=hashlib.sha256(f'{ref_hash} {spoken} {seed}'.encode()).hexdigest()[:10]
    f=out/f'{group:02d}_{key}.wav'
    if not f.exists():
        print(f'合成 {group}/{len(ends)}: {spoken}',flush=True)
        mx.random.seed(seed)
        arr=[]
        for piece in model.generate(text=spoken,ref_audio=str(ref),ref_text=text,lang_code='chinese',temperature=.69,top_k=48,top_p=.92,repetition_penalty=1.4,max_tokens=440,stream=True,streaming_interval=4):
            mx.eval(piece.audio);arr.append(np.asarray(piece.audio,dtype=np.float32).reshape(-1))
        audio=np.concatenate(arr)
        if not np.isfinite(audio).all():raise ValueError(f)
        rms=np.sqrt(np.mean(audio[:len(audio)//240*240].reshape(-1,240)**2,axis=1))
        idx=np.flatnonzero(rms>max(.0006,np.percentile(rms,84)*.06))
        if not len(idx):raise ValueError(f)
        audio=audio[max(0,int(idx[0])*240-1440):min(len(audio),(int(idx[-1])+1)*240+1800)]
        if len(audio)<2400 or len(audio)/24000>max(25,len(target)*.68):raise ValueError((f,len(audio)))
        audio[:120]*=np.linspace(0,1,120);audio[-120:]*=np.linspace(1,0,120)
        temp=f.with_suffix('.tmp')
        with wave.open(str(temp),'wb') as w:
            w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes((np.clip(audio,-.999,.999)*32767).astype('<i2').tobytes())
        temp.replace(f)
    with wave.open(str(f)) as w:d=w.getnframes()/w.getframerate()
    takes.append(dict(id=group,first=first,last=last,text=target,spoken=spoken,seed=seed,seconds=d,file=f.name))
    (p/'全新合成清单.json').write_text(json.dumps(takes,ensure_ascii=False,indent=1))
    print('READY',group,round(d,2),'total',round(sum(x['seconds'] for x in takes),1),flush=True)

