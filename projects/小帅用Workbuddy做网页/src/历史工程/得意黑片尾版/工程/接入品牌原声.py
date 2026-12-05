"""接入原速的本人品牌录音，按前一段口播的综合响度衔接。"""
from pathlib import Path
import json
import wave
import hashlib
import numpy as np

p=Path(__file__).resolve().parent
asset=p.parent/'素材/品牌片尾_本人.wav'
dry=p/'新旁白.wav'
sr=24000
at=264.44
end=268.84

def read_pcm(file):
    with wave.open(str(file)) as w:
        assert (w.getframerate(),w.getsampwidth(),w.getnchannels())==(sr,2,1)
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')

body=read_pcm(dry)[:round(at*sr)]
assert len(body)==round(at*sr)
brand=read_pcm(asset)
assert len(brand)==78223
voice=np.zeros(round(end*sr),dtype='<i2')
voice[:len(body)]=body
gain=10**(-.9/20)
voice[len(body):len(body)+len(brand)]=np.rint(brand.astype(float)*gain).astype('<i2')
temporary=dry.with_suffix('.work.wav')
with wave.open(str(temporary),'wb') as w:
    w.setparams((1,2,sr,0,'NONE','not compressed'))
    w.writeframes(voice.tobytes())
temporary.replace(dry)
name=p/'声音来源与节奏.json'
meta=json.loads(name.read_text())
meta.update(source='正文37组本机Qwen3-TTS合成，固定片尾使用创作者完整本人录音',seconds=end,noRecordedSamplesInMaster=False,
            brand={'file':'素材/品牌片尾_本人.wav','start':at,'end':round(at+len(brand)/sr,5),'speed':1,
                   'gainDb':-.9,'sha256':hashlib.sha256(asset.read_bytes()).hexdigest()})
name.write_text(json.dumps(meta,ensure_ascii=False,indent=1))
for f in [p.parent/'口播稿.md',p/'口播逐句.txt']:
    s=f.read_text().rstrip()
    if not s.endswith('我是王星星的魔灯，我们下期见。'):
        f.write_text(s+'\n\n我是王星星的魔灯，我们下期见。\n')
print(meta['brand'])

