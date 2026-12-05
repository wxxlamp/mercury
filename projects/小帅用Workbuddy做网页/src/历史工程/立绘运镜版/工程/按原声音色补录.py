from pathlib import Path
import hashlib, json, os, wave, sys
p=Path(__file__).resolve().parent
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model
root=Path('/Users/wxx/Movies/自媒体/20261101/工程/第二集/音色试音')
model=load_model(root/'模型/Qwen3-TTS-0.6B-Base-4bit')
ref=p/'克隆参考.wav'
text='再关掉电脑，服务端还能继续地去做网页。这个时候呢，小帅又问，明天的数字，它能自动更新吗？'
out=p/'补录'
out.mkdir(exist_ok=True)
for row in json.loads((p/'需补录.json').read_text()):
    ident,line=row[:2]
    seed=row[2] if len(row)>2 else 131+ident*3
    file=out/f'{ident:02d}.wav'
    if file.exists():continue
    mx.random.seed(seed)
    data=[]
    print('合成',ident,line,flush=True)
    for piece in model.generate(text=line,ref_audio=str(ref),ref_text=text,lang_code='chinese',temperature=.66,top_k=40,top_p=.9,repetition_penalty=1.46,max_tokens=410,stream=True,streaming_interval=4):
        mx.eval(piece.audio);data.append(np.asarray(piece.audio,dtype=np.float32).reshape(-1))
    audio=np.concatenate(data)
    idx=np.flatnonzero(abs(audio)>.012)
    if not len(idx):raise ValueError(ident)
    audio=audio[max(0,idx[0]-1100):min(len(audio),idx[-1]+2400)]
    if not .45<len(audio)/24000<20:raise ValueError((ident,len(audio)/24000))
    with wave.open(str(file.with_suffix('.tmp')),'wb') as wav:
        wav.setparams((1,2,24000,0,'NONE','not compressed'))
        wav.writeframes((np.clip(audio,-.998,.998)*32767).astype('<i2').tobytes())
    file.with_suffix('.tmp').replace(file)
    print('完成',ident,round(len(audio)/24000,2),flush=True)

