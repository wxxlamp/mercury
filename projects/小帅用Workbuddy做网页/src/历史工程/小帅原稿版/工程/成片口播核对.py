"""识别最终 AAC 的完整口播，包括片尾；比对独立干声识别，记录差异。"""
from pathlib import Path
import numpy as np,subprocess,runpy,json,re
from difflib import SequenceMatcher
p=Path(__file__).resolve().parent
film=p.parent/'小帅用WorkBuddy做网页_小帅原稿版.mp4'
api=runpy.run_path(str(p/'核对新语音.py'));rec=api['model']()
load=lambda n:json.loads((p/n).read_text())
mixed=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(film),'-vn','-ac','1','-ar','16000','-f','f32le','-']),'<f4')
dry=load('录音识别.json');takes=load('录音剪辑点.json');c=load('字幕重点.json')[-1];textplan=load('合成计划.json')
takes.append(dict(id=46,a=c['a'],b=c['b'],file='本人片尾'))
def norm(s):return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
out=[]
for t in takes:
    a=mixed[round(t['a']*16000):round(t['b']*16000)];st=rec.create_stream()
    st.accept_waveform(16000,np.pad(a,(2400,2400)));rec.decode_stream(st)
    text=st.result.text;ref=dry[t['file']]['text'] if t['id']!=46 else '我是王星星的摩登我们下期见'
    ratio=SequenceMatcher(None,norm(ref),norm(text),autojunk=False).ratio()
    out.append(dict(id=t['id'],start=t['a'],expected=textplan[t['id']-1]['text'] if t['id']<46 else c['line'],heard=text,ratio=round(ratio,3)))
(p/'成片口播核对.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
print('全片',len(out),'段；最低干声对比',min(r['ratio'] for r in out),'片尾',out[-1]['heard'])
for row in out:
    if row['ratio']<.88:print(row)

