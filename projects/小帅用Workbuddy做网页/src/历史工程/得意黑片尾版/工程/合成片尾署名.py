"""使用已确定的同一个参考样本与本机模型生成独立署名候选。"""
from pathlib import Path
import hashlib
import json
import os
import wave
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import mlx.core as mx
from mlx_audio.tts.utils import load_model
import numpy as np

p=Path(__file__).resolve().parent
folder=p/'片尾录音';folder.mkdir(exist_ok=True)
reference=p.parent/'素材/连续音色样本.wav'
meta=json.loads((p/'声音来源与节奏.json').read_text())
assert hashlib.sha256(reference.read_bytes()).hexdigest()==meta['refHash']
ref_text='这个时候呢，小帅又问，明天的数字它能自动更新吗？这个时候我们就要从销售系统取数。'
model=load_model('/Users/wxx/Movies/自媒体/20261101/工程/第二集/音色试音/模型/Qwen3-TTS-0.6B-Base-4bit')
for seed,text in [(850,'我是王星星的魔灯，我们下期见。'),(381,'我是王星星的魔灯。我们下期见。'),(725,'我是王星星的魔灯，我们下期见。'),(905,'我是王星星的魔灯，我们下期见。')]:
    dest=folder/f'署名_{seed}.wav'
    if dest.exists():continue
    mx.random.seed(seed)
    chunks=[]
    for piece in model.generate(text=text,ref_audio=str(reference),ref_text=ref_text,lang_code='chinese',temperature=.69,top_k=48,top_p=.92,repetition_penalty=1.4,max_tokens=180,stream=True,streaming_interval=4):
        mx.eval(piece.audio)
        chunks.append(np.asarray(piece.audio,dtype=np.float32).reshape(-1))
    out=np.concatenate(chunks)
    with wave.open(str(dest.with_suffix('.part')),'wb') as w:
        w.setparams((1,2,24000,0,'NONE','not compressed'))
        w.writeframes((np.clip(out,-.999,.999)*32767).astype('<i2').tobytes())
    dest.with_suffix('.part').replace(dest)
    print(seed,len(out)/24000,flush=True)

