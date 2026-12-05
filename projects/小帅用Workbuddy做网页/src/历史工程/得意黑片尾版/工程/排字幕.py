"""把人工整理的单句和重点词落到合成旁白的实际词位。"""
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np

p=Path(__file__).resolve().parent
def load(name): return json.loads((p/name).read_text())
def clean(s): return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
def stamp(t):
    n=round(t*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
voice=load('对齐.json')
takes=load('全新合成清单.json')
recognized=load('全新声轨识别.json')
timing=load('声音来源与节奏.json')['generatedTakes']

def word_start(n,word):
    row=voice[n-1]
    take=takes[row['take']-1]; transcript=recognized[take['file']]
    prefix=''.join(clean(x['text']) for x in voice[take['first']-1:n-1])
    offset=len(prefix)+clean(row['text']).index(clean(word))
    tokens=''; times=[]
    stamps=[*transcript['timestamps'],take['seconds']]
    for i,token in enumerate(transcript['tokens']):
        token=clean(token);tokens+=token
        times.extend(np.linspace(stamps[i],stamps[i+1],len(token),endpoint=False))
    ref=clean(take['text']); ids=[]; ts=[]
    for x,y,size in SequenceMatcher(None,ref,tokens,autojunk=False).get_matching_blocks():
        ids.extend(range(x,x+size));ts.extend(times[y:y+size])
    source_time=float(np.interp(offset,ids,ts))
    take_clock=timing[row['take']-1]
    t=take_clock['start']+(take_clock['end']-take_clock['start'])*source_time/take['seconds']
    assert row['start']+.35<t<row['end']-.35,(n,t)
    return t

out=[]; coverage=[]
for spec in (p/'字幕定稿.txt').read_text().splitlines():
    rng,marked=spec.split('|',1);rng,_,word=rng.partition('@')
    a,*tail=map(int,rng.split('-'));b=(tail or [a])[0]
    if a>len(voice):continue  # allows checking the body while the final salutation is synthesized
    if a not in coverage: coverage.extend(range(a,b+1))
    start=word_start(a,word) if word else voice[a-1]['start']
    if word:out[-1]['b']=round(start,4)
    pieces=[dict(text=m.group(1) or m.group(2),key=bool(m.group(1)))
            for m in re.finditer(r'【([^】]+)】|([^【】]+)',marked)]
    text=''.join(s['text'] for s in pieces)
    assert any(s['key'] for s in pieces) and not re.search(r'[，。！？、：；,.!?;:]$',text)
    assert not re.search(r'呃|嗯|哎|啊|呢|啦|嘛|吧|OK|那么|你看',text)
    out.append(dict(a=round(start,4),b=voice[b-1]['end'],line=text,runs=pieces))
assert coverage==list(range(1,len(voice)+1)),coverage
assert all(.5<r['b']-r['a']<8 for r in out)
assert all(a['b']<=b['a']+.001 for a,b in zip(out,out[1:]))
(p/'字幕重点.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
(p.parent/'字幕.srt').write_text('\n\n'.join(f'{i}\n{stamp(r["a"])} --> {stamp(r["b"])}\n{r["line"]}' for i,r in enumerate(out,1))+'\n')
print('字幕行数',len(out),'末行',out[-1]['line'])
