"""核对新生成内容；识别只读成品片段与唯一参考片段。"""
from pathlib import Path
import json,subprocess,sys,re
import numpy as np
import sherpa_onnx
p=Path(__file__).resolve().parent
m=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
def model():
    return sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(m/'model.int8.onnx'),tokens=str(m/'tokens.txt'),num_threads=3,language='zh',use_itn=False)
def read(f):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
def decode(rec, path):
    audio=read(path);pad=1600
    s=rec.create_stream();s.accept_waveform(16000,np.pad(audio,(pad,pad)));rec.decode_stream(s)
    return dict(text=s.result.text,tokens=s.result.tokens,timestamps=[round(max(0,v-pad/16000),3) for v in s.result.timestamps],duration=len(audio)/16000)
def report(selector=None):
    rec=model()
    db=p/'全新声轨识别.json'; known=json.loads(db.read_text()) if db.exists() else {}
    if '连续参考' not in known:known['连续参考']=decode(rec,p.parent/'素材/连续音色样本.wav')
    plan=json.loads((p/'全新合成清单.json').read_text())
    for take in plan:
        k=take['file']
        if k not in known:
            known[k]=decode(rec,p/'全新声轨片段'/k)
        print(take['id'],take['text'],' => ',known[k]['text'],flush=True)
        db.write_text(json.dumps(known,ensure_ascii=False,indent=1))
    return known
if __name__=='__main__':report()

