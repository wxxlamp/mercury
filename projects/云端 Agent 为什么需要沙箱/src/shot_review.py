"""Build the local shot review, illustrations and three isolated motion studies."""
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


def bezel(im,xy):
    d=ImageDraw.Draw(im)
    x,y,r,b=xy
    rect(d,(x+5,y+9,r+5,b+9),"#5c5f60",r=26)
    rect(d,xy,"#151d24","#626969",26,3)
    rect(d,(x+10,y+10,r-10,b-10),"#27323b",r=18)
    d.ellipse((int((x+r)/2)-2,y+5,int((x+r)/2)+2,y+9),fill="#a7b2ba")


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


def phone(im,x,y,done=False):
    obj=Image.new("RGBA",(215,347));d=ImageDraw.Draw(obj)
    rect(d,(2,1,211,344),"#111923","#848982",30,3)
    rect(d,(10,9,203,337),PAPER,r=23)
    rect(d,(80,15,134,26),INK,r=8)
    txt(d,(25,62),"任务收件箱",20,INK,"bold")
    d.line((25,84,183,84),fill=INK)
    txt(d,(25,115),"销售月报",29)
    txt(d,(25,153),"06  /  XLS",15,BLUE,"mono")
    for i,v in enumerate((56,86,47,74)):
        d.rectangle((27+38*i,255-v,51+38*i,255),fill=BLUE if i==1 else "#b2bedc")
    rect(d,(22,277,190,317),LIME if done else INK,r=18)
    txt(d,(106,297),"看板已送达" if done else "任务已发送",17,INK if done else WHITE,"bold","mm")
    layer(im,obj,x,y,angle=-8)


def device_scene(im,t,k,proof):
    d=ImageDraw.Draw(im)
    done=k==11 and t>.55
    rect(d,(216,323,866,353),"#565c62",r=13)
    d.polygon([(223,313),(813,313),(886,343),(182,343)],fill="#aeb3b3",outline="#606365")
    shut=ease(t,.29,.77) if k==1 else 1
    high=round(mix(211,12,shut))
    rect(d,(231,309-high,809,314),"#323b44","#929891",9,3)
    if high>85:
        rect(d,(244,317-high,795,300),"#263d54",r=3)
        txt(d,(520,305-high*.55),"销售看板",32,WHITE,"bold","mm")
    if k==1:
        phone(im,171+28*t,273)
        if t>.80:
            txt(d,(624,427),"关机之后呢？",40,INK,"bold","mm")
    else:
        phone(im,184,273,done)
        layer(im,receipt("华东",proof["east"]),mix(755,554,ease(t,.12,.74)),227,5,.70)
        txt(d,(565,430),"服务端已接手",30,INK,"bold","mm")
    txt(d,(925,508),"销售月报   /   06",16,MUTED,"cn","rm")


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


def isolated(im,t,proof):
    d=ImageDraw.Draw(im)
    for j,(owner,x,bg) in enumerate((("A",37,"#c1cee5"),("B",494,"#e6c2b1"))):
        rect(d,(x,98,x+425,468),bg,INK,14,2)
        txt(d,(x+21,127),f"/{owner}/销售看板.html",20)
        active=t>.48 and j==0
        layer(im,receipt("华东" if active else "全国",
                         proof["east"] if active else (proof["all"] if j==0 else proof["b"]),owner),
              x+204,296,-3 if not j else 3,.66)
        if j: txt(d,(x+22,442),"内容指纹   "+proof["isolated_b"],16,INK)
    if t>.62:
        stamp(im,316,375,"已更新",BLUE)
        txt(d,(748,493),"B 的文件保持原值",18,INK,anchor="mm")

def trace(d,y,t,hue):
    d.line((300,y,900,y),fill="#566070",width=2)
    for x in range(308,901,22): d.line((x,y-5,x,y+5),fill="#536071")
    end=int(320+t*550)
    pts=[(305,y)]
    for x in range(306,end,4):
        pts.append((x,y-(23 if x%85<12 else 0)))
    d.line(pts,fill=hue,width=4)
    d.ellipse((end-6,y-6,end+6,y+6),fill=hue)


def runner(im,t):
    d=ImageDraw.Draw(im)
    txt(d,(39,111),"关机",42,WHITE,"bold")
    x=555
    for y in range(145,449,16): d.line((x,y,x,y+8),fill="#aeb5b8",width=2)
    txt(d,(x,107),"电脑电源断开",18,LIME,anchor="mm")
    for y,label,s,hue in [(243,"本地执行",min(t,.427),WHITE),(385,"云端已接手",t,LIME)]:
        txt(d,(39,y-8),label,28,WHITE,"bold")
        trace(d,y,s,hue)
    if t>.48: txt(d,(579,224),"已停止",20,"#edaa9a")
    if t>.86: txt(d,(892,343),"网页检查完成",21,LIME,anchor="rm")


def fence(im,t):
    d=ImageDraw.Draw(im)
    txt(d,(47,103),"项目的写权限",32,WHITE,"bold")
    for i,path in enumerate(("/work/A/销售看板.html","/work/B/销售看板.html")):
        y=206+147*i
        txt(d,(61,y),path,25,WHITE)
        d.line((62,y+30,897,y+30),fill="#506174",width=2)
    x=round(mix(349,645,ease(t,.12,.67)))
    rect(d,(x-25,316,x+26,361),BLUE,r=6)
    txt(d,(x,339),"写",20,WHITE,"bold","mm")
    for j in range(9):
        yy=296+j*11
        d.line((680,yy,690,yy-8),fill=LIME,width=3)
    txt(d,(723,206),"允许写入",22,LIME)
    if t>.68: txt(d,(724,342),"写入被拦",22,"#ffae95","bold")
    txt(d,(61,460),"边界示意  ·  当前任务仅获准写入 A",18,GRAY)


def loop_scene(im,t):
    d=ImageDraw.Draw(im)
    bound=round(mix(565,328,ease(t,.38,.76)))
    rect(d,(bound,147,903,423),"#bdd0ef",BLUE,17,3)
    txt(d,(bound+20,180),"沙箱",22,BLUE,"bold")
    txt(d,(61,174),"服务端",22,INK,"bold")
    for y in (250,350):
        d.line((180,y,775,y),fill="#5f6571",width=3)
    d.arc((145,250,215,350),90,270,fill=INK,width=3)
    d.arc((745,250,805,350),270,90,fill=INK,width=3)
    q=(t*1.6)%1
    x=mix(195,762,q*2) if q<.5 else mix(762,195,(q-.5)*2)
    yy=250 if q<.5 else 350
    d.ellipse((x-8,yy-8,x+8,yy+8),fill=BLUE,outline=WHITE,width=2)
    lx=round(mix(238,494,ease(t,.38,.76)))
    rect(d,(lx-74,267,lx+74,331),INK,r=30)
    txt(d,(lx,299),"Agent Loop",19,LIME,"mono","mm")
    rect(d,(669,269,839,330),PAPER,INK,7,2)
    txt(d,(754,300),"点击「华东」",19,INK,"bold","mm")
    txt(d,(52,472),"外部服务启动、授权、回收" if t>.75 else "执行请求送入沙箱，点击结果返回",24)


def storage(im,t,proof):
    d=ImageDraw.Draw(im)
    alive=1-ease(t,.17,.4)+ease(t,.60,.81)
    # Draw the temporary shell on a separate layer. The durable shelf never moves.
    env=Image.new("RGBA",(411,303));ed=ImageDraw.Draw(env)
    rect(ed,(2,2,406,298),"#d8dddf",INK,15,3)
    txt(ed,(21,36),"旧沙箱" if t<.5 else "新沙箱",23,BLUE,"bold")
    txt(ed,(205,140),"浏览器",34,INK,"bold","mm")
    if alive>.02:
        layer(im,env,246,283,scale=max(.04,alive))
    rect(d,(498,450,912,461),INK,r=4)
    layer(im,receipt("华东",proof["east"]),700,279,3,.84)
    txt(d,(705,490),"持久目录   /reports",21,INK,"bold","mm")
    if t>.81:
        d.line((397,310,512,310,512,379,570,379),fill=BLUE,width=4)
        txt(d,(113,363),"重新挂载",19,BLUE,"bold")


def checkpoint(im,t):
    d=ImageDraw.Draw(im)
    txt(d,(50,116),"任务记录",48,WHITE,"bold")
    for i,(a,b) in enumerate((("01","保存销售看板"),("02","测试华东"),("03","测试华南"))):
        y=213+93*i
        d.line((52,y+39,903,y+39),fill="#536473")
        txt(d,(57,y),a,27,GRAY,"mono")
        txt(d,(145,y),b,34,WHITE,"bold")
        if i<2: txt(d,(884,y),"已完成",21,LIME,anchor="rm")
        else: txt(d,(884,y),"开始测试" if t>.63 else "待执行",21,LIME if t>.63 else GRAY,anchor="rm")
    x=mix(699,585,ease(t,.12,.6))
    if t>.18:
        rect(d,(x-82,377,x+80,415),BLUE,r=18)
        txt(d,(x,395),"checkpoint",17,WHITE,"mono","mm")
    txt(d,(56,492),"恢复到上一次保存的进度",20,GRAY)


def credential(im,t):
    d=ImageDraw.Draw(im)
    for x,lab in ((68,"沙箱"),(441,"网关"),(752,"业务系统")):
        txt(d,(x,145),lab,32,WHITE,"bold")
    d.line((89,324,867,324),fill="#81919c",width=3)
    d.line((482,171,482,369),fill=LIME,width=3)
    x=mix(115,819,ease(t,.12,.83))
    signed=x>486
    rect(d,(x-58,294,x+58,354),LIME if signed else PAPER,r=8)
    txt(d,(x,324),"已认证" if signed else "读销量",20,INK,"bold","mm")
    rect(d,(503,196,667,237),"#384658",r=5)
    txt(d,(585,218),"KEY  ••••",19,LIME,"mono","mm")
    if .42<t<.76:
        d.line((550,238,550,271,512,291),fill=LIME,width=3)
    txt(d,(62,464),"真实密钥保存在网关侧",23,WHITE)


def startup(im,t):
    d=ImageDraw.Draw(im)
    txt(d,(41,107),"同一个任务抵达",31,INK,"bold")
    for j,(label,y) in enumerate((("冷启动",220),("预热池",363))):
        txt(d,(47,y),label,31,INK,"bold")
        rect(d,(241,y-33,897,y+35),"#d1cdbf",r=4)
        ready=ease(t,0,.22 if j else .78)
        end=244+int(646*ready)
        if end>247: rect(d,(243,y-31,end,y+32),BLUE if j else "#6b7583",r=3)
        if ready>.65: txt(d,(258,y),"分配已就绪的实例" if j else "准备浏览器和解释器",23,WHITE,"bold")
    txt(d,(245,461),"相对次序示意，未测量耗时",18,MUTED)


SPEC=[
("开场 / S01","手机发出，电脑合上","假如指令刚发出，你就把电脑关了。","先在屏内让一份月报从数据表切到看板，镜头退到手机和笔记本同框。合盖时把电脑压成一条窄缝，手机仍亮；在「还能做完吗」留住这一明一暗。","观众知道任务已经发出，但尚不知道谁接手。手机留作结尾同机位。","摄影式桌面示意"),
("S02","点了华东，为什么还是 90？","假设点完以后，图上还是全国的销量，那就有问题了。","从表头推近三行数据，再匹配切到筛选控件。光标按下「华东」后停一拍，选中态已经改变，总数却仍是 90。工具把差异交回，修正后复测为 42。镜尾拉回一次读表、观察、重试的循环。","华东单行 42，三行合计 90。故障是编排的示例，两个值从片内演示数据计算。","本地演示数据＋操作重演"),
("S03","同一条关机线，两种结果","只要销售表已经上传，服务端也接下了任务，你再关电脑，服务端上的 Agent Loop 还能接着运行。","用两次假设执行作匹配切。同一竖线表示关机，本机的活动轨迹在此截止，已接手的服务端一行继续检查网页。","保留关机时刻和云端继续的轨迹；下一段追问还有谁在同一台服务上。","执行轨迹示意"),
("S04 前半","第二次保存覆盖了谁？","如果两个任务能写同一个目录，后保存的网页就可能盖掉前一个。","共享路径先停稳，A 的看板 90 在槽内。B 的 73 压到同一位置，路径始终可见，文件指纹在落下时更换。停住给观众读数。","同名、同路径，两次写入后读回 B。下一镜保留这两份报告。","本地文件写入与读回"),
("S04 后半","同名文件各归各位","你和同事各自在自己的目录里保存“销售看板”。","同一条路径分出 A、B 两个可读前缀；同名报告各就各位。再次更新 A 后，B 的值和内容指纹留在原位。","观众能从路径和内容指出为何第二次保存只影响 A。","分目录写入演示"),
("S001","写错路径，边界生效","要是路径写错，指向另一个没授权的客户目录，沙箱就会拦下这次写入。","沿 A 的获准路径写入，镜头下移到 B。写入标记触碰权限边界就停，目标目录仍在原位。文件边界出现后依次揭示网络和内存限制。","分目录存放的实验证明落点不同；权限拦截作为机制示意单独呈现。","权限机制示意"),
("S05","Loop 在边界哪一侧？","其实都可以。","先跟服务端的一次请求进沙箱，点击华东的结果返回。固定点击工具和回路，把 Loop 移入扩大后的沙箱边框，再走一轮。","两种部署共用同一工具落点。第二种布局中，外部服务仍负责环境生命周期。","双布局匹配转场"),
("S06 前半","沙箱消失，文件留下","如果网页和代码已经写进独立保存的工作目录，新沙箱接上这个目录，就能打开昨天的看板，再加一个区域。","锁住右边存储架和纸带 42。左侧旧环境缩回，空位留出一拍，随后新环境接上。镜头最后才沿连接线返回右侧看板。","消失的是运行环境；右侧的文件从未随它移走。","环境回收示意"),
("S06 后半","昨天测到了哪一步？","恢复时，程序读出这个检查点，重新打开网页，就知道从哪一步接着做。","从已找回的看板切进进度记录。停在两项已完成上，再将读头落到第三行，恢复后只点亮华南。","文件内容和下一项工作有各自的保存位置。","检查点示意"),
("S07","认证信息在哪儿加入？","网关核对身份和目标服务，再给请求带上密钥，发给业务系统。","先在销售看板上用短时只读凭证取表，到期时收走通行证。换到网关方案时盯住同一请求：越过网关前读销量，越过之后才带认证。","一次请求传递到底，密钥留在网关一侧。","凭证两种方案；关键帧取网关"),
("S08","浏览器什么时候准备好？","平台可以提前把浏览器和常用依赖装进镜像，还可以让几台干净的实例先启动，等任务来了直接分配。","把同一任务的到达点对齐。上行从准备浏览器开始，下行立即分配已经预热的实例。随后从下行拉远看未被分配的实例仍占资源，落到休眠决定。","比较准备发生在任务前还是任务后。进度条只表示顺序。","启动顺序示意"),
("S09","关机后，谁送回看板？","回到开头。关上电脑以后，谁来把销售报表的网页做完？","回开场同一桌面，合上的电脑停在原位。沿已接手的服务端送回销售看板，让手机出现完成回执，最终只留这份报告和当初发出任务的人。","开场的关机问题得到一个可见结果。","首尾匹配构图"),
]


def frame(k,t,proof):
    dark=k in (2,3,6,9,10)
    im=backdrop(dark).copy()
    top(ImageDraw.Draw(im),k,SPEC[k-1][0],dark)
    if k in (1,12): device_scene(im,t,1 if k==1 else 11,proof)
    elif k==2: filter_scene(im,t,proof)
    elif k==3: runner(im,t)
    elif k==4: collision(im,t,proof)
    elif k==5: isolated(im,t,proof)
    elif k==6: fence(im,t)
    elif k==7: loop_scene(im,t)
    elif k==8: storage(im,t,proof)
    elif k==9: checkpoint(im,t)
    elif k==10: credential(im,t)
    elif k==11: startup(im,t)
    return im

MOTION={2:5.2,4:4.2,8:5.0}
CAPTIONS=[
("任务从手机发出","屏幕随合盖变窄","电脑合上，手机仍亮"),
("全国三行合计 90","选中华东，仍显示 90","复测后为 42"),
("两个任务开始","本地轨迹停止","云端继续完成"),
("A 的报告已在共享路径","B 移向相同保存位置","同一路径读回 B"),
("A、B 各有工作目录","A 重新计算华东","B 指纹未变"),
("可写项目 A","写标记向 B 移动","在授权边界停止"),
("Loop 留在服务端","边界与 Loop 改变位置","Loop 与工具同处沙箱"),
("旧环境仍存在","旧环境退出，报告留在原处","新环境重新挂载"),
("华东已经测过","读取检查点","从华南继续测试"),
("请求由沙箱发出","在网关核对","带认证抵达业务系统"),
("两路收到同一任务","预热实例已可分配","冷启动完成准备"),
("电脑依然关机","云端结果返回","手机收到看板"),
]


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    proof=demo()
    (OUT/"演示读回.json").write_text(json.dumps(proof,ensure_ascii=False,indent=2)+"\n")
    script=(ROOT/"manuscript/script.md").read_text()
    cards=[]
    board=["# 云端 Agent 为什么需要沙箱 · 逐镜分镜","",
           "采用定稿 47ee940。横屏 16∶9，先在 [逐镜审看页](逐镜审看/index.html) 看构图、原句落点和三个局部动作，待作者审阅。",
           "","以销售看板贯穿全片。业务数据用可读的月报纸带表现，屏幕内的点击、目录里的文件和持久存储架上的报告沿用相同版式。深色镜头看操作，浅色镜头看归属。动作时长仅供审看。"]
    overview=Image.new("RGB",(1080,4*229),"#f0e9d9")
    od=ImageDraw.Draw(overview)
    for k,(section,title,quote,action,link,material) in enumerate(SPEC,1):
        assert quote in script,quote
        contact=Image.new("RGB",(1440,306),PAPER)
        cd=ImageDraw.Draw(contact)
        for j,t in enumerate((.03,.50,.98)):
            img=frame(k,t,proof)
            contact.paste(img.resize((480,270),Image.Resampling.LANCZOS),(480*j,0))
            txt(cd,(480*j+14,288),CAPTIONS[k-1][j],17,INK)
            if j==1:
                col,row=(k-1)%3,(k-1)//3
                overview.paste(img.resize((352,198),Image.Resampling.LANCZOS),(col*360+4,row*229))
                txt(od,(col*360+7,row*229+212),f"{k:02}   {title}",17)
        name=f"镜{k:02d}"
        contact.save(OUT/f"{name}.jpg",quality=93)
        play=""
        if k in MOTION:
            fps=15
            n=round(MOTION[k]*fps)
            images=[frame(k,i/(n-1),proof).resize((720,405),Image.Resampling.LANCZOS) for i in range(n)]
            images[0].save(OUT/f"{name}.webp",save_all=True,append_images=images[1:],
                           duration=[round((i+1)*1000/fps)-round(i*1000/fps) for i in range(n)],
                           loop=0,quality=81,method=3)
            play=f'<button class="play" data-src="{name}.webp" aria-expanded="false">播放本镜动作 · {MOTION[k]:.1f} 秒</button><div class="motion" hidden></div>'
        board.extend(["",f"## {name}　{title}","",f"{section}　“{quote}”","",action,
                      "",f"![{' → '.join(CAPTIONS[k-1])}](逐镜审看/{name}.jpg)","",
                      f"{material}。{link}"])
        if k in MOTION:
            board.append(f"[本镜动作 · {MOTION[k]:.1f} 秒](逐镜审看/{name}.webp)")
        cards.append(f"""<article id="m{k:02d}"><header><small>镜 {k:02d}　/　{section}</small><h2>{title}</h2></header>
<blockquote>“{html.escape(quote)}”</blockquote><a href="{name}.jpg"><img loading="lazy" src="{name}.jpg" alt="{title}的起始、触发和落点"></a>
{play}<p>{action}</p><footer>{material}　·　{link}</footer></article>""")
    overview.save(OUT/"镜头总览.jpg",quality=89)
    page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>云端 Agent 为什么需要沙箱 · 分镜审看</title><style>
*{box-sizing:border-box}body{margin:0;background:#f8f5ee;color:#172030;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}main{max-width:1140px;margin:auto;padding:48px 24px 64px}h1{font-size:clamp(28px,5vw,52px);margin:0 0 12px;letter-spacing:-.05em}h2{font-size:clamp(21px,3vw,32px);margin:6px 0}p,blockquote,footer{line-height:1.65}article{border-top:2px solid #202838;padding:25px 0 32px}small{font:600 14px monospace;color:#314fa4}blockquote{margin:8px 0 16px;color:#4b565b}img{display:block;width:100%;height:auto}a{color:#243fa9}button,nav a{background:#1b2533;color:white;border:0;border-radius:5px;padding:9px 13px;text-decoration:none;cursor:pointer;font:inherit}.play{margin:12px 0 0}.motion img{max-width:720px;margin:10px 0}.motion[hidden]{display:none}footer{font-size:14px;color:#58605c}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 28px}summary{cursor:pointer}details{margin:16px 0}details img{max-width:900px;margin:10px 0}</style>
<main><h1>云端 Agent 为什么需要沙箱</h1><p>逐镜审看。每条图带从左到右为起始、触发、落点，可点开放大。三段动作样例可单独播放。</p><nav><a href="#m02">筛选失效</a><a href="#m04">同名覆盖</a><a href="#m08">回收与挂载</a></nav>"""+''.join(cards)+"""
<details><summary>本片参考与演示依据</summary><p>Nginx 网关原片约 00:39–00:51 先在同一场景积累负担，07:42–07:54 从配置视图切进实验等待。镜 02 先让错误值停住，再用同源数据确认。镜 04 固定路径，让第二份文件抵达后才显示覆盖结果。</p>
<img src="../../reference/分镜返修/Nginx-0039.jpg" alt="Nginx 原片工作负担先后出现"><img src="../../reference/分镜返修/Nginx-0742.jpg" alt="Nginx 原片从配置到终端等待"><p>Table-video 00:10–00:12 用任务块越界交代归属。镜 08 反过来固定持久目录，用环境退出和重新接入表现什么留在原处。Vibe Motion 的预期与揭示用于镜 02 点按后的停顿。OpenFilm 的镜号与局部重看用于本页审看方式。</p>
<p>销售表为本片示例。筛选值取自本地求和。覆盖和独立目录分别实际写入、读回文件。<a href="演示读回.json">查看输入行和内容指纹</a>。人物设备、权限、调度和网关为机制示意。</p></details></main>
<script>document.querySelectorAll('.play').forEach(b=>{const label=b.textContent;b.onclick=()=>{const slot=b.nextElementSibling;const open=slot.hidden;slot.hidden=!open;slot.replaceChildren();if(open){const img=new Image();img.src=b.dataset.src;img.alt=label;slot.append(img)}b.setAttribute('aria-expanded',String(open));b.textContent=open?'收起动作':label}})</script></html>"""
    (OUT/"index.html").write_text(page)
    (OUT.parent/"board.md").write_text("\n".join(board)+"\n")


if __name__=="__main__":
    build()
