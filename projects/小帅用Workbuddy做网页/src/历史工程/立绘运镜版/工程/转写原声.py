from pathlib import Path
import json, subprocess
import numpy as np
import sherpa_onnx
p=Path(__file__).resolve().parent
sr=16000
source=p.parent/'素材/参考人声.m4a'
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-ac','1','-ar',str(sr),'-f','f32le','-']),dtype='<f4')
m=Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
model=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(m/'model.int8.onnx'),tokens=str(m/'tokens.txt'),language='zh',num_threads=3,use_itn=False)
block=320
r=np.sqrt(np.mean(audio[:len(audio)//block*block].reshape(-1,block)**2,axis=1));lev=np.convolve(r,np.ones(10)/10,'same')
start=0
with (p/'录音逐句识别.jsonl').open('w') as file:
 while start<len(audio):
    end=len(audio)
    if end-start>sr*11:
        lo=(start+sr*5)//block;hi=(start+sr*11)//block
        end=(lo+int(np.argmin(lev[lo:hi])))*block
    s=model.create_stream();s.accept_waveform(sr,audio[start:end]);model.decode_stream(s)
    result=dict(start=start/sr,end=end/sr,text=s.result.text,tokens=s.result.tokens,times=s.result.timestamps)
    file.write(json.dumps(result,ensure_ascii=False)+'\n');file.flush()
    print(round(start/sr,2),s.result.text,flush=True);start=end

