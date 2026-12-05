"""从最终单声道 WAV 按实际字幕分句再识别，同时复核每组连续的合成发音。"""
from pathlib import Path
from difflib import SequenceMatcher 
import hashlib
import importlib.util
import json
import re
import subprocess
import numpy as np
p=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('asr',p/'核对新语音.py')
asr=importlib.util.module_from_spec(spec)
spec.loader.exec_module(asr)
def norm(s):
    return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
def recognized(rec, data):
    s=rec.create_stream()
    s.accept_waveform(16000,np.pad(data,(1920,1920)))
    rec.decode_stream(s)
    return s.result.text
def ratio(a,b):
    return round(SequenceMatcher(None,norm(a),norm(b),autojunk=False).ratio(),3)
def read(name):
    return json.loads((p/name).read_text())
def meter(f):
    cp=subprocess.run(['ffmpeg','-nostats','-i',str(f),'-af','loudnorm=I=-20:TP=-2:LRA=9:print_format=json','-f','null','-'],check=True,capture_output=True)
    return json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',cp.stderr.decode()).group())
if __name__=='__main__':
    voice=p/'新旁白.wav'
    a=asr.read(voice)
    rec=asr.model()
    plan=read('对齐.json')
    generated=read('全新合成清单.json')
    takes=read('声音来源与节奏.json')['generatedTakes']
    words=read('动作词实测.json')
    src=read('全新声轨识别.json')
    rows=[]
    for i,c in enumerate(plan,1):
        # Include a small phoneme margin at internal joins; source-take ASR below preserves complete context.
        start,end=c['start'],c['end']
        pred=recognized(rec,a[max(0,round((start-.065)*16000)):round((end+.065)*16000)])
        rows.append(dict(no=i,start=start,end=end,text=c['text'],recognized=pred,similarity=ratio(c['text'],pred)))
        print(i,rows[-1]['similarity'],pred,flush=True)
    groups=[]
    for t,g in zip(generated,takes):
        pred=recognized(rec,a[round(g['start']*16000):round(g['end']*16000)])
        groups.append(dict(group=t['id'],first=t['first'],last=t['last'],text=t['text'],rawASR=src[t['file']]['text'],finalASR=pred,similarity=ratio(t['spoken'],pred),start=g['start'],end=g['end']))
    body=dict(整轨哈希=hashlib.sha256(voice.read_bytes()).hexdigest(),单声道响度=meter(voice),识别设置='SenseVoice int8；全轨最终 WAV，分别按81个分句和37组完整话语二次识别。品牌及同音字可能出现异写。',逐句=rows,整组复核=groups)
    (p/'最终旁白逐句识别.json').write_text(json.dumps(body,ensure_ascii=False,indent=1))
    print('DONE',len(plan),len(groups),body['单声道响度'])

