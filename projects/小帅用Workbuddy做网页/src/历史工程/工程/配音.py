from pathlib import Path
import json
import re
import wave
import numpy as np
import sherpa_onnx as sherpa

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
MODEL = OUT.parents[1] / "Nginx 为什么快/production/models/kokoro-int8-multi-lang-v1_1"
cfg = sherpa.OfflineTtsKokoroModelConfig(model=str(MODEL/"model.int8.onnx"), voices=str(MODEL/"voices.bin"), tokens=str(MODEL/"tokens.txt"), dict_dir=str(MODEL/"dict"), data_dir=str(MODEL/"espeak-ng-data"), lang="zh", lexicon=",".join(str(MODEL/n) for n in ["lexicon-zh.txt","lexicon-us-en.txt"]))
voice = sherpa.OfflineTts(sherpa.OfflineTtsConfig(model=sherpa.OfflineTtsModelConfig(kokoro=cfg,num_threads=4)))
rate = voice.sample_rate
cues = []
chunks = []
pos = 0
def silence(seconds):
    global pos
    gap = np.zeros(round(seconds*rate), np.float32)
    chunks.append(gap)
    pos += len(gap)

def timecode(s):
    ms = round(s*1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

scenes=json.loads((HERE/"场次.json").read_text())
silence(.12)
for i,scene in enumerate(scenes):
    for j,line in enumerate(scene[3:]):
        parts = re.findall(r"[^，。？！，、；]+[，。？！，、；]*",line)
        groups = []
        for part in parts:
            if groups and len(groups[-1]+part)<=26 and groups[-1][-1] not in "。？！":
                groups[-1]+=part
            else:
                groups.append(part)
        assert "".join(groups)==line
        for g,phrase in enumerate(groups):
            spoken=phrase
            for a,b in [("Workbuddy","work buddy"),("index.html","index 点 H T M L"),("Agent Loop","agent loop"),("ReAct","react"),("Codex","codex")]:
                spoken=spoken.replace(a,b)
            audio=np.array(voice.generate(spoken,sid=3,speed=1.04).samples,dtype=np.float32)
            active=np.flatnonzero(np.abs(audio)>.008)
            if not len(active): raise ValueError(phrase)
            audio=audio[max(active[0]-round(.035*rate),0):active[-1]+round(.09*rate)]
            cues.append(dict(scene=i,beat=j,text=phrase,start=pos/rate,end=(pos+len(audio))/rate))
            chunks.append(audio)
            pos+=len(audio)
            silence(.10 if g!=len(groups)-1 else (.31 if j!=len(scene[3:])-1 else .58))
    print(i+1,round(pos/rate,1),flush=True)
silence(.6)
x=np.concatenate(chunks);x=x*(.89/np.max(np.abs(x)))
with wave.open(str(HERE/'人声.wav'),'wb') as f:
    f.setparams((1,2,rate,0,'NONE','not compressed'))
    f.writeframes((x*32767).astype('<i2').tobytes())
(HERE/'时间线.json').write_text(json.dumps({'cues':cues,'duration':len(x)/rate},ensure_ascii=False,indent=2))
(OUT/'字幕.srt').write_text('\n\n'.join(f"{n}\n{timecode(c['start'])} --> {timecode(c['end'])}\n{c['text']}" for n,c in enumerate(cues,1))+'\n')
