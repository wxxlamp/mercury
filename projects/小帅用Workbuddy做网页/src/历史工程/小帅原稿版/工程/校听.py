from pathlib import Path
import json,runpy,re
from difflib import SequenceMatcher
p=Path(__file__).resolve().parent
api=runpy.run_path(str(p/'核对新语音.py'))
rec=api['model']()
def clean(s): return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
cache=p/'录音识别.json';data=json.loads(cache.read_text()) if cache.exists() else {}
for row in json.loads((p/'合成计划.json').read_text()):
    f=p/'旁白片段'/row['file']
    if f.exists() and f.name not in data:
        data[f.name]=api['decode'](rec,f)
        cache.write_text(json.dumps(data,ensure_ascii=False,indent=1))
    if f.name in data:
        result=data[f.name]; score=SequenceMatcher(None,clean(row['spoken']),clean(result['text']),autojunk=False).ratio()
        print(f"{row['id']:02d} {score:.2f} {result['text']}")

