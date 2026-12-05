from pathlib import Path
import json,subprocess
import numpy as np
import sherpa_onnx
p=Path(__file__).resolve().parent
f=p.parent/'小帅用Workbuddy做网页_立绘运镜版.mp4'
signal=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4')
model=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
rec=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(model/'model.int8.onnx'),tokens=str(model/'tokens.txt'),num_threads=2,language='zh',use_itn=False)
rows=json.loads((p/'对齐.json').read_text());out=[]
for row in rows:
    if row['start']>49 and not any(key in row['text'] for key in ('手机上只是','同时呢','明天的数字','收回来','和原表是同一个数','准这个任务')):
        continue
    s=rec.create_stream()
    a,b=row['start'],row['end']
    x=np.pad(signal[round(a*16000):round(b*16000)],(1800,1800))
    s.accept_waveform(16000,np.ascontiguousarray(x));rec.decode_stream(s)
    out.append({'start':a,'end':b,'caption':row['text'],'recognized':s.result.text})
(p/'导出混音口播抽核.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
print([(x['start'],x['recognized']) for x in out if 30<=x['start']<49])
