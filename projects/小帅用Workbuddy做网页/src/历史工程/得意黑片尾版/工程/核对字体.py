"""按成片真实绘字清单检查 TTF cmap，避免偶发汉字使用替代字形。"""
import json,struct
from pathlib import Path
from PIL import ImageFont
p=Path(__file__).resolve().parent
f=p.parent/'素材/得意黑/SmileySans-Oblique.ttf';ttf=f.read_bytes()
u16=lambda i:struct.unpack_from('>H',ttf,i)[0]
u32=lambda i:struct.unpack_from('>I',ttf,i)[0]
tables={ttf[i:i+4]:u32(i+8) for i in range(12,12+16*u16(4),16)}
c=tables[b'cmap']; maps=[]
for i in range(c+4,c+4+8*u16(c+2),8):
    platform,encoding=struct.unpack_from('>HH',ttf,i)
    if platform!=0 and (platform,encoding) not in [(3,1),(3,10)]:continue
    offset=c+u32(i+4)
    if offset not in maps:maps.append(offset)
def covers(code):
    for off in maps:
        fmt=u16(off)
        if fmt==12:
            for j in range(off+16,off+16+12*u32(off+12),12):
                a,b,glyph=struct.unpack_from('>III',ttf,j)
                if a<=code<=b and glyph+code-a:return True
        if fmt==4:
            count=u16(off+6)//2;end=off+14;start=end+2*count+2;delta=start+2*count;ranges=delta+2*count
            for j in range(count):
                if code>u16(end+2*j):continue
                first=u16(start+2*j)
                if code<first:break
                pos=ranges+2*j;r=u16(pos)
                glyph=u16(pos+r+2*(code-first)) if r else code
                if (not r or glyph) and (glyph+u16(delta+2*j))%65536:return True
    return False
audit=json.loads((p/'画面/实际绘字.json').read_text());chars=set(''.join(audit['labels']))-set(' \n\t')
missing=sorted(c for c in chars if not covers(ord(c)))
report={'family':ImageFont.truetype(str(f),32).getname(),'运行时字体':audit['families'],'检查字数':len(chars),'缺字':missing}
(p/'画面/字体覆盖核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report);assert not missing
