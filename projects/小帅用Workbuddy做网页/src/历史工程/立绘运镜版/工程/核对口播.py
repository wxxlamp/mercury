from pathlib import Path
import json,re,subprocess
from difflib import SequenceMatcher
import numpy as np
import sherpa_onnx
p=Path(__file__).resolve().parent
src=p/'新旁白.wav'
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4')
model=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
r=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(model/'model.int8.onnx'),tokens=str(model/'tokens.txt'),num_threads=3,language='zh',use_itn=False)
alignment=json.loads((p/'对齐.json').read_text());rows=[]
for i,x in enumerate(alignment):
    s=r.create_stream();a=int(x['start']*16000);b=int(x['end']*16000)
    # pad single short cues so encoder can decode their initial and final syllables.
    chunk=np.pad(v[a:b],(2200,2200));s.accept_waveform(16000,chunk);r.decode_stream(s)
    norm=lambda a:re.sub(r'[\W_]','',a).lower()
    sim=SequenceMatcher(None,norm(s.result.text),norm(x['text'])).ratio()
    rows.append(dict(id=i+1,cue=x['text'],heard=s.result.text,score=round(sim,3),t=x['start'],source=x['source']))
    (p/'成轨逐句机器核对.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
    if i<15 or sim<.73: print(i+1,round(x['start'],1),x['text'],'->',s.result.text,round(sim,2),flush=True)

