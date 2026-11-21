"""Build the Astra-directed keyframes and locally replayable motion studies."""
from concurrent.futures import ProcessPoolExecutor
import mac_shots
import sand_shots
import logic_shots
import csv
import hashlib
import html
import io
import json
import math
import random
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "storyboard/逐镜审看"
W, H = 960, 540
PAPER = "#fff8e9"
WHITE = "#fffdf6"
INK = "#171e2c"
BLUE = "#244dd7"
LIME = "#e9fb6f"
RED = "#c63b32"
MUTED = "#66685f"
GRAY = "#acb6c4"
MONO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"
SERIF = "/System/Library/Fonts/Supplemental/Didot.ttc"
SANS = "/System/Library/Fonts/Helvetica.ttc"


@lru_cache(maxsize=128)
def font(size, face="cn"):
    return ImageFont.truetype({"cn":CJK,"bold":CJK,"mono":MONO,"display":SERIF,"latin":SANS}[face],
                              size, index=1 if face=="bold" else 0)


def txt(d,pos,value,size=22,fill=INK,face="cn",anchor="lm"):
    d.text(pos,str(value),font=font(size,face),fill=fill,anchor=anchor)


def rect(d,xy,fill,outline=None,r=0,width=1):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)


def ease(t,a,b):
    t=min(1,max(0,(t-a)/(b-a)))
    return t*t*(3-2*t)


def mix(a,b,t): return a+(b-a)*t


@lru_cache(None)
def backdrop(dark):
    r=random.Random(741)
    lut=[]
    for i in range(256):
        start,end=((15,21,32),(60,79,90)) if dark else ((190,177,154),(253,246,227))
        lut.append(tuple(round(mix(x,y,i/255)) for x,y in zip(start,end)))
    data=bytearray(W*H)
    for y in range(H):
        for x in range(W):
            light=1-math.hypot((x-178)/1200,(y+75)/1000)
            data[y*W+x]=max(0,min(255,round(220*light+25+r.gauss(0,3.4))))
    pic=Image.frombytes("P",(W,H),bytes(data))
    pic.putpalette([c for rgb in lut for c in rgb])
    return pic.convert("RGB")


def layer(canvas,obj,x,y,angle=0,scale=1,shadow=True):
    if scale!=1:
        obj=obj.resize((max(1,round(obj.width*scale)),max(1,round(obj.height*scale))),Image.Resampling.LANCZOS)
    if angle: obj=obj.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    px,py=round(x-obj.width/2),round(y-obj.height/2)
    if shadow:
        mask=Image.new("L",(obj.width+64,obj.height+64))
        mask.paste(obj.getchannel("A"),(32,32))
        mask=mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*0.28)
        canvas.paste((8,15,22),(px-25,py-20,px-25+mask.width,py-20+mask.height),mask)
    canvas.paste(obj,(px,py),obj)


def receipt(tag,total,owner="A",w=337,h=418):
    obj=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(obj)
    edge=[(0,h-7)]+[(x,h-1 if (x//7)%2 else h-8) for x in range(0,w,7)]
    d.polygon([(0,0),(w,0),(w,h-7),*reversed(edge)],fill=PAPER)
    d.rectangle((0,0,w,8),fill=BLUE if owner=="A" else RED)
    txt(d,(24,36),"FIELD REPORT   /   017",15,BLUE if owner=="A" else RED,"mono")
    txt(d,(24,90),"销售看板",41,INK,"bold")
    d.line((24,135,w-24,135),fill=INK,width=2)
    txt(d,(26,166),tag,21)
    txt(d,(w-28,167),"件",18,MUTED,anchor="rm")
    txt(d,(24,222),total,89,INK,"display")
    d.line((24,284,w-24,284),fill=INK,width=1)
    txt(d,(26,310),"销售月报      客户 "+owner,17)
    for j in range(67):
        x=25+j*4
        if x<w-30: d.rectangle((x,347,x+(1 if j%3 else 3),375-(j%2)*3),fill=INK)
    txt(d,(26,391),"SALES   /   JUNE",11,MUTED,"mono")
    return obj


def stamp(im,x,y,word,color=RED,deg=-8):
    st=Image.new("RGBA",(214,70)); d=ImageDraw.Draw(st)
    rect(d,(2,2,211,67),None,color,4,4)
    txt(d,(107,34),word,28,color,"bold","mm")
    layer(im,st,x,y,deg,shadow=False)


def top(d,number,name,dark):
    col=WHITE if dark else INK
    txt(d,(36,31),f"FIELD NOTES   /   {number:02d}",15,col,"mono")
    txt(d,(925,31),name,18,col,"bold","rm")
    d.line((36,52,925,52),fill="#828b8b" if dark else "#88877d",width=1)


def demo():
    """Measure values, an overwrite and independent writes using ordinary files."""
    rows="地区,月份,销量\n华东,06,42\n华南,06,31\n华北,06,17\n"
    values=list(csv.DictReader(io.StringIO(rows)))
    a=sum(int(row["销量"]) for row in values)
    e=sum(int(row["销量"]) for row in values if row["地区"]=="华东")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        root=Path(tmp)
        def write(rel,owner,total):
            path=root/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(f"<h1>客户 {owner}</h1><output>{total}</output>")
            return hashlib.sha256(path.read_bytes()).hexdigest()[:8]
        shared="shared/销售看板.html"
        btotal=73
        before=write(shared,"A",a)
        after=write(shared,"B",btotal)
        assert "客户 B" in (root/shared).read_text()
        first=write("A/销售看板.html","A",a)
        other=write("B/销售看板.html","B",btotal)
        write("A/销售看板.html","A",e)
        assert hashlib.sha256((root/"B/销售看板.html").read_bytes()).hexdigest()[:8]==other
    return dict(rows=values,all=a,east=e,b=btotal,before=before,after=after,
                isolated_a=first,isolated_b=other)


def filter_scene(im,t,proof):
    d=ImageDraw.Draw(im)
    # The selected tab and the value are intentionally independent during the bug.
    txt(d,(62,112),"地区",20,GRAY)
    selected=t>.24
    for i,v in enumerate(("全国","华东")):
        x=56+126*i
        rect(d,(x,145,x+111,191),LIME if selected==(i==1) else "#354154",r=21)
        txt(d,(x+55,168),v,20,INK if selected==(i==1) else WHITE,"bold","mm")
    for i,row in enumerate(proof["rows"]):
        c=WHITE if not selected or i==0 else GRAY
        txt(d,(66,252+i*57),row["地区"],25,c)
        txt(d,(326,252+i*57),row["销量"],28,c,"mono","rm")
        d.line((64,280+i*57,332,280+i*57),fill="#536070")
    layer(im,receipt("华东" if selected else "全国",
                     proof["east"] if t>.72 else proof["all"]),686,288,angle=mix(-3,0,t),scale=1.02)
    if .28<t<.67:
        stamp(im,753,339,"仍是全国",RED,-7)
    if t>.76: stamp(im,752,339,"复测通过",BLUE,-7)
    if .07<t<.5:
        px=int(mix(324,246,ease(t,.08,.23)));py=int(mix(226,182,ease(t,.08,.23)))
        d.polygon([(px,py),(px+5,py+28),(px+12,py+20),(px+23,py+19)],fill=WHITE,outline=INK,width=2)
    txt(d,(60,475),"华东应为",17,GRAY)
    txt(d,(152,474),"42",27,LIME,"mono")
    txt(d,(60,503),"来源：演示销售表 · 6 月",14,GRAY)


def collision(im,t,proof):
    d=ImageDraw.Draw(im)
    # Aperture and path remain fixed throughout both writes.
    rect(d,(481,90,906,461),"#202938","#636d71",17,3)
    txt(d,(506,124),"/shared/销售看板.html",20,WHITE)
    d.line((505,148,882,148),fill="#778182")
    slot=ease(t,.32,.68)
    layer(im,receipt("客户 A · 全国",proof["all"]),680,280,0,.59)
    layer(im,receipt("客户 B · 全国",proof["b"],"B"),mix(181,680,slot),mix(316,280,slot),mix(-11,0,slot),.59)
    txt(d,(507,435),"SHA256   "+(proof["after"] if slot>.95 else proof["before"]),19,LIME,"mono")
    if slot>.96: stamp(im,295,310,"A 已被覆盖",RED, -9)
    txt(d,(45,485),"同一路径，第二次保存",25,INK,"bold")
# Each time is a normalized moment in this local action test, independent of narration.
# Fields: section, title, spoken anchor, choreography, check, illustration source, seconds, poses.
SHOTS=[
 ("开场 / S01","合盖之前，任务已经发出","假如指令刚发出，你就把电脑关了。",
  "手机先发出销售表。切同一桌面上 Mac 展开、半合、关机后三个状态，手机仍亮。合盖前先给出关机动作，后续的云端执行要等到镜 03 才揭示。",
  "半合位置仍能看清转轴、键盘、金属底座；电脑合上后，手机留在原处。","AI 写实摄影示意",4.4,
  [(.10,"手机已派发"),(.54,"Mac 关机合盖"),(.94,"手机仍亮")]),
 ("S02","点了华东，为什么还是 90？","假设点完以后，图上还是全国的销量，那就有问题了。",
  "看一眼三行输入，再点「华东」。选中状态已变，返回值仍是 90；停一拍，复测到 42。",
  "华东一行 42，全国三行合计 90。","演示表求和与操作重演",5.2,
  [(.03,"三行合计 90"),(.50,"筛选已变，数值未变"),(.94,"复测得到 42")]),
 ("S03","电脑断线后，看云端再跑两轮","服务端上的 Agent Loop 还能接着运行。",
  "先看本地任务随 Mac 关机停止。重演时，从左侧 Mac 沿箭头提交 T-017，云端收到后保留任务号。电脑关机、连接箭头撤掉，右侧继续检查：第一轮仍是全国 90，第二轮修正后复测为 42。",
  "箭头消失后，把视线留在右侧，两轮工作都有结果。","生成设备照片＋任务调度示意",7.8,
  [(.30,"箭头携带 T-017"),(.68,"连线消失，返回 90"),(.98,"同一任务复测为 42")]),
 ("S04 前半","第二次保存覆盖了谁？","后保存的网页就可能盖掉前一个。",
  "保持共享路径在原位。B 的 73 落到 A 的 90 原来所在的位置，内容指纹更换。",
  "观众能读出哪位客户的文件被覆盖。","本地文件写入与读回重演",4.2,
  [(.04,"共享目录里是 A"),(.5,"B 写入相同位置"),(.96,"同一路径读回 B")]),
 ("S04 后半","两份同名看板落进各自的沙盘","平台可以给两个任务各分一个沙箱",
  "拿出两个有厚木沿、细砂和铭牌的实体沙盘。同名网页分别立在各自的砂面上。A 再保存一次，B 的页面保留 73。",
  "遮住说明仍能根据文件位置辨认归属。","实体沙盘示意；数值来自演示数据",5.0,
  [(.08,"两盘就位"),(.50,"两份同名文件各归其位"),(.92,"A 更新，B 仍是 73")]),
 ("S001","同一支工具，盘内能写、盘外被拦","沙箱就会拦下这次写入。",
  "文件 A 立在砂面上，B 留在盘外。笔尖对 A 落笔把 90 改成 42；再向 B 移动，在木沿停下，B 的 73 仍可读。",
  "只画一次写入权限的后果，盘内外位置和文件内容可以同时核对。","权限机制示意",5.4,
  [(.10,"盘内 A 和盘外 B"),(.34,"A 已写入 42"),(.91,"笔尖止于木沿")]),
 ("S05","模型决定，程序响应，工具执行","一种是服务端负责 Loop。",
  "从模型提出「点华东」跟到程序发出指令，再跟光标实际点击沙盘里的浏览器。结果经程序交回模型，下一轮才开始。第二种部署把组织循环的程序移进沙盘，远端模型继续参与。",
  "逐拍指出谁提出下一步、谁调工具、谁返回读数。","三节点工具调用示意",8.2,
  [(.08,"模型推理"),(.23,"程序响应并调工具"),(.49,"点击结果回传"),(.94,"换部署，再执行一轮")]),
 ("S06 前半","沙盘换掉，目录留在桌上","新沙箱接上这个目录，就能打开昨天的看板",
  "固定右侧带页签的持久目录。左侧旧沙盘拔出，目录独自留一拍。新沙盘就位，接口重新接合，昨天的看板从目录打开。",
  "实体文件夹在回收动作前后保持原位。","沙盘、目录与挂载示意",5.3,
  [(.08,"旧沙盘已挂载"),(.44,"旧盘退出，目录留存"),(.97,"新盘重新打开看板")]),
 ("S06 后半","点击目录，读出下一步","程序读出这个检查点",
  "沿上一镜已接好的目录移动鼠标。先点文件夹展开文件列表，再点 checkpoint.json，停下阅读华东已测、华南待测；点击继续后，程序从华南开始。",
  "恢复动作有两次不同的点击和两次可见反馈。","目录与检查点操作示意",6.1,
  [(.18,"点击持久目录"),(.39,"展开文件列表"),(.55,"打开 checkpoint"),(.95,"开始测试华南")]),
 ("S07","一封销售查询，过哪道门？","网关核对身份和目标服务",
  "先交代一张限表、限时的临时凭证。换到网关方案时，沙盘、绿色门禁和服务群保持左中右布局。查询信到门前停住，依次核身份和目标，门后加认证，再放行取数。",
  "对照原片 03:11 的绿门与服务群，检查凭据在哪里、何时附到请求。","Nginx 原片构图迁移；网关机制示意",7.4,
  [(.12,"临时只读凭证"),(.48,"信件到门前"),(.70,"门后附认证"),(.98,"业务系统响应")]),
 ("S08","冷启动在等，预热池已经少了一只","等任务来了直接分配",
  "让同一个任务同时抵达。左侧现装浏览器，进度缓慢推进。右侧夹具抓住池里的一个就绪沙盘，先提起、露出空槽，再放到任务位开始运行。",
  "右侧三个槽位能数清；开始测华南时，左侧仍在准备。","相对时序示意",6.0,
  [(.06,"三槽就绪，同时接单"),(.52,"夹具取出一个沙盘"),(.96,"右侧已运行，左侧仍准备")]),
 ("S09","回到同一张桌子","关上电脑以后，谁来把销售报表的网页做完？",
  "回到开头合上的 Mac。手机收到 T-017 的完成通知，打开地区结果为华东 42。",
  "沿用开场的设备位置和服务端已接手的前提。","生成设备照片＋结果回执示意",3.8,
  [(.08,"Mac 保持关机"),(.55,"任务送达手机"),(.90,"看板打开")]),
]

def frame(k,t,proof):
    if k in (1,3,12): return mac_shots.scene(k,t,proof)
    if k in (5,6,8,9,11): return sand_shots.scene(k,t,proof)
    if k in (7,10): return logic_shots.scene(k,t,proof)
    im=backdrop(k==2).copy()
    top(ImageDraw.Draw(im),k,SHOTS[k-1][0],k==2)
    if k==2: filter_scene(im,t,proof)
    else: collision(im,t,proof)
    return im


def render_shot(k,proof):
    section,title,quote,action,check,source,seconds,poses=SHOTS[k-1]
    name=f"镜{k:02d}"
    width=480
    strip=Image.new("RGB",(width*len(poses),313),PAPER)
    cd=ImageDraw.Draw(strip)
    for i,(at,label) in enumerate(poses):
        shot=frame(k,at,proof).resize((width,270),Image.Resampling.LANCZOS)
        strip.paste(shot,(i*width,0))
        txt(cd,(12+i*width,291),label,18)
    strip.save(OUT/f"{name}.jpg",quality=92)
    fps=12
    n=round(seconds*fps)
    seq=[frame(k,i/(n-1),proof).resize((768,432),Image.Resampling.LANCZOS) for i in range(n)]
    seq[0].save(OUT/f"{name}.webp",save_all=True,append_images=seq[1:],
                duration=[round((i+1)*1000/fps)-round(i*1000/fps) for i in range(n)],
                loop=0,quality=80,method=2)


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    proof=demo()
    (OUT/"演示读回.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2)+"\n")
    script=(ROOT/"manuscript/script.md").read_text()
    assert all(shot[2] in script for shot in SHOTS)
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs=[pool.submit(render_shot,k,proof) for k in range(1,len(SHOTS)+1)]
        for job in jobs:
            job.result()
    overview=Image.new("RGB",(1200,1032),PAPER)
    od=ImageDraw.Draw(overview)
    board=["# 云端 Agent 为什么需要沙箱 · 逐镜审看","",
           "定稿 47ee940。采用 [Astra 导演设计](导演设计.md)；[审看页](逐镜审看/index.html) 提供本轮关键帧和独立动画。时长仅表示本镜动作研究。"]
    cards=[]
    nav=[]
    for k,(section,title,quote,action,check,source,seconds,poses) in enumerate(SHOTS,1):
        name=f"镜{k:02d}"
        img=frame(k,poses[len(poses)//2][0],proof)
        x,y=((k-1)%3)*400,((k-1)//3)*258
        overview.paste(img.resize((396,223),Image.Resampling.LANCZOS),(x+2,y))
        txt(od,(x+6,y+240),f"{k:02}  {title}",17)
        board.extend(["",f"## {name}　{section}　{title}","",f"“{quote}”","",action,"",check,
                      "",f"![{' → '.join(label for _,label in poses)}](逐镜审看/{name}.jpg)",
                      "",f"[单镜动作 · {seconds:.1f} 秒](逐镜审看/{name}.webp)　{source}"])
        nav.append(f'<a href="#m{k:02}">{k:02}　{section}</a>')
        cards.append(f"""<article id="m{k:02d}"><small>{name}　/　{section}</small><h2>{title}</h2>
<blockquote>“{html.escape(quote)}”</blockquote><div class="strip"><a href="{name}.jpg"><img loading="lazy" src="{name}.jpg" alt="{title}的关键帧"></a></div>
<button class="play" data-src="{name}.webp" aria-expanded="false">播放本镜 · {seconds:.1f} 秒</button><div class="motion" hidden></div>
<p>{action}</p><footer>{source}　·　{check}</footer></article>""")
    overview.save(OUT/"镜头总览.jpg",quality=90)
    (OUT.parent/"board.md").write_text("\n".join(board)+"\n")
    template=(ROOT/"src/shot_review.html").read_text()
    (OUT/"index.html").write_text(template.replace("NAVIGATION","".join(nav)).replace("ARTICLES","".join(cards)))


if __name__=="__main__":
    build()
