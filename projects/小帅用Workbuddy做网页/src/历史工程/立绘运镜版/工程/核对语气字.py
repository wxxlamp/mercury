from pathlib import Path
import wave,json
from difflib import SequenceMatcher
import subprocess
import numpy as np
import sherpa_onnx
p=Path(__file__).resolve().parent
m=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
r=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(m/'model.int8.onnx'),tokens=str(m/'tokens.txt'),language='zh',num_threads=3,use_itn=False)
def read(f):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ar','16000','-ac','1','-f','f32le','-']),np.float32)
def listen(y):
    s=r.create_stream();s.accept_waveform(16000,np.pad(y,(2500,2400)));r.decode_stream(s);return s.result.text
def bins(y,a,b):
    samples=y[round(a*16000):round(b*16000)]
    frames=samples[:len(samples)//640*640].reshape(-1,640)
    return np.round(10*np.log10(1e-12+np.mean(frames**2,axis=1)),1).tolist()
xs=json.loads((p/'对齐.json').read_text())
v,ref=read(p/'新旁白.wav'),read(p.parent/'素材/参考人声.m4a')
notes=[]
for i,a,b in [(9,51.985,52.42),(24,114.352,114.777)]:
    start=xs[i]['start'];end=xs[i]['end'];y=v[round(start*16000):round(end*16000)]
    # 取四十毫秒窗，核对第一口发声与邻接正文的声级和有声基频。
    rr=bins(ref,a,b);res=bins(v,start,start+.43)
    pitch=[]
    for j in range(1,9):
        z=y[j*640:j*640+640].astype(float);z-=z.mean()
        cor=np.correlate(z,z,mode='full')[639:]; lag=np.argmax(cor[55:190])+55
        if cor[lag]>.33*max(1e-8,cor[0]):pitch.append(round(16000/lag,1))
    notes.append(dict(位置=start,来源=[a,b],原声四十毫秒窗dBFS=rr,干声对应窗dBFS=res,周期性基频Hz=pitch,干声正文均方峰值窗=max(bins(v,start+.48,min(end,start+1.2))),完整句识别=listen(y)))
print(json.dumps(notes,ensure_ascii=False,indent=1))
(p/'原声呃字复核.json').write_text(json.dumps(notes,ensure_ascii=False,indent=1))

