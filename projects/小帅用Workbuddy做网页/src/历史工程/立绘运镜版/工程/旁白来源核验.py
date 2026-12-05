from pathlib import Path
import json
import re
import wave
p=Path(__file__).resolve().parent
voice_rows=json.loads((p/'对齐.json').read_text())
ref_rows=[json.loads(x) for x in (p/'录音逐句识别.jsonl').read_text().splitlines()]
final_rows=json.loads((p/'成轨逐句机器核对.json').read_text())
assert len(voice_rows)==len(final_rows)
def clean(s):
    return re.sub(r'[^a-z0-9\u4e00-\u9fff]','',s.lower())
def duration(f):
    with wave.open(str(f)) as w:return w.getnframes()/w.getframerate()
def rng(sec):
    return f'{int(sec//60):02d}:{sec%60:05.2f}'
catalog=[];actual=0;synthetic=0
for row in voice_rows:
    chunks=[]
    for s in row['source'].split('+'):
        if s.startswith('V'):
            dur=duration(p/'补录'/f'{int(s[1:]):02d}.wav')
            kind='同音色补句';where=f'补录/{int(s[1:]):02d}.wav'
        else:
            a,b=map(float,s.split('-'));dur=b-a
            kind='录音原声';where='参考人声.m4a '+rng(a)+'–'+rng(b)
        chunks.append((kind,where,dur))
    original=sum(x[-1] for x in chunks)
    span=row['end']-row['start'];weight=span/original
    local=row['start']
    for kind,src,dur in chunks:
        part=dur*weight
        if kind=='录音原声':actual+=part
        else: synthetic+=part
        catalog.append(dict(new_start=round(local,3),new_end=round(local+part,3),source=kind,location=src,text=row['text']))
        local+=part
(p/'人声剪辑来源.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=1))
a=' '.join(x['text'] for x in ref_rows);b=' '.join(x['heard'] for x in final_rows)
script=' '.join(x['text'] for x in voice_rows)
pairs=[(k,clean(a).count(clean(k)),clean(script).count(clean(k)),clean(b).count(clean(k))) for k in ['呃','啊','呢','嗯','然后','那么','其实','如果说','比如说','但是呢','同时呢','这个时候呢','或者说','这样一来呢','OK']]
out=['# 旁白怎样合成','',
     f'真人录音《越秀·星汇悦城》长 311.85 秒，和这一期是同一个故事。先按原声表述编排，再用本地 Qwen3-TTS 0.6B Base 对着同一份录音的两段样本补句。成品声轨长 {duration(p/"新旁白.wav"):.2f} 秒。按剪辑段在新时间线上的占用折算，真人片段约 {actual:.1f} 秒，同音色补句约 {synthetic:.1f} 秒，其余为段间停顿和片头片尾留白。','',
     '起句「这个男生叫小帅」直接取自录音。保留小帅想合电脑的原话，剪去了早先拿手机的几个字。「我们再点一次三月，一万五，和原表是同一个数」取自录音结尾，在前段演示和结尾各出现一次。补句主要用于三月原表与空图的因果、读写授权的对照、预热池和少数技术过渡。','',
     '## 语气词和口头连接语','',
     '下表为同一模型对上传录音、成品干声分别识别的次数，仅作交叉核对。组合词包含在单字计数里，口吃、英语和轻声可能误识。「嗯」在新补句中承担空图前的停顿。','',
     '| 表达 | 上传录音识别 | 最终口播稿 | 成品录音识别 |','| --- | ---: | ---: | ---: |',
     *[f'| {w} | {a} | {s} | {b} |' for w,a,s,b in pairs],'',
     '## 四个实声核对点','',
     '- 00:00.14–00:01.72 单独说「这个男生叫小帅」。',
     '- 00:12.58–00:15.60 原录音中拿手机的动作已剪去，这句话直接落在「准备合上电脑」。',
     '- 00:30.20–00:48.85 顺次听到三月原值、表头取数、字段写错、图表为空、改回销售额和再次核对一万五。',
     '- 授权和预热原录音略过的内容用同音色补齐。技术专名（WorkBuddy、Agent、ReAct 等）的写法按原稿校对，识别结果原样保留在工程中。','',
     '[逐段原声与补录的位置](人声剪辑来源.json) · [原录音识别](录音逐句识别.jsonl) · [干声逐句识别](成轨逐句机器核对.json)']
(p/'原声与语气词核对.md').write_text('\n'.join(out)+'\n')
print(round(actual,2),round(synthetic,2),pairs)
