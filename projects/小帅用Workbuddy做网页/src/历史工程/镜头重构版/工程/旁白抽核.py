"""同一语音识别模型分别读取人声和成片，核对六处关键动作词或数值。"""
from pathlib import Path
import json
import re
import subprocess
from difflib import SequenceMatcher
import numpy as np
import sherpa_onnx
here=Path(__file__).resolve().parent
model=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
asr=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(model/'model.int8.onnx'),
      tokens=str(model/'tokens.txt'),language='zh',num_threads=2,use_itn=True)
source=here.parents[1]/'工程/人声.wav'
film=here.parent/'小帅用Workbuddy做网页_镜头重构版.mp4'
def audio(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','1','-ar','16000','-f','f32le','-']),dtype='<f4')
def transcribe(data,a,b):
    s=asr.create_stream()
    s.accept_waveform(16000,np.ascontiguousarray(data[int(a*16000):int(b*16000)]))
    asr.decode_stream(s)
    return s.result.text.strip()
dry,final=audio(source),audio(film)
out=[]
for a,b in [(0,4.18),(12.47,19.48),(39.97,48.72),(108.14,112.55),(183.32,186.25),(227.00,233.32),(274.61,278.88)]:
    v,m=transcribe(dry,a,b),transcribe(final,a,b)
    out.append(dict(start=a,end=b,voice=v,film=m))
(here/'旁白混音前后机器抽核.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for row in out:print(row['start'],row['voice'],'|',row['film'])
