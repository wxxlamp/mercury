"""按照真人旁白的语义节目点，给摄影机和声音生成同一把时间尺。"""
import json
import math
import wave
from pathlib import Path
import numpy as np

p=Path(__file__).resolve().parent
def write_clock():
    with wave.open(str(p/'新旁白.wav')) as snd:
        length=snd.getnframes()/snd.getframerate()
    rows=json.loads((p/'对齐.json').read_text())
    if isinstance(rows,dict):
        rows=rows.get('segments',rows.get('cues'))
    pairs=[(0.,0.)]
    for row in rows:
        for tag,old in [('start','oldStart'),('end','oldEnd')]:
            a,b=float(row[tag]),float(row[old])
            if a<0 or b<0 or b>298.841:raise ValueError((tag,row))
            if abs(a-pairs[-1][0])<.001:
                # A distinct cut at an adjoining syllable belongs to the new shot.
                pairs[-1]=(a,max(pairs[-1][1],b))
            elif a>pairs[-1][0]:
                if b+.01<pairs[-1][1]:raise ValueError(('nonmonotone',row,pairs[-1]))
                pairs.append((a,max(b,pairs[-1][1])))
    end=math.ceil((length-.000001)*50)/50
    if pairs[-1][0]<end-.001:
        pairs.append((end,298.84))
    else:
        pairs[-1]=(end,298.84)
    assert end>=pairs[-2][0]
    result={'duration':end,'pairs':pairs}
    (p/'时钟.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
    return result
if __name__=='__main__': print(write_clock()['duration'])
