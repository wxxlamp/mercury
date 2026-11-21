"""Render the illustrated silent board. Run with the repo Python, Pillow 13 and ffmpeg."""
import json
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "storyboard/frames"
SHOTS = ROOT / "src/shots"
SIZE = (960, 540)
FPS = 12
INK = "#172D35"
GRAY = "#536969"
TEAL = "#06776E"
MINT = "#B9E9D4"
CREAM = "#FAF6E9"
CORAL = "#D86449"
PEACH = "#F8C8AD"
GOLD = "#EEB749"
WHITE = "#FFFEF8"
LINE = "#AAC2B9"
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"


@lru_cache(None)
def font(n, bold=False):
    return ImageFont.truetype(FONT, n, index=int(bold))


def text(draw, x, y, value, size=18, color=INK, bold=False, anchor="lm"):
    draw.text((x, y), value, font=font(size, bold), fill=color, anchor=anchor,
              stroke_width=0)


def box(d, rect, fill, edge=INK, radius=10, width=2):
    d.rounded_rectangle(rect, radius=radius, fill=fill, outline=edge, width=width)


def arrow(d, a, b, color=TEAL):
    d.line([a, b], fill=color, width=4)
    ux, uy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(ux, uy)
    if length:
        ux, uy = ux/length, uy/length
        d.polygon([b, (b[0]-11*ux-5*uy,b[1]-11*uy+5*ux),
                   (b[0]-11*ux+5*uy,b[1]-11*uy-5*ux)], fill=color)


def smooth(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def window(u, a, b):
    return smooth((u-a)/(b-a))


@lru_cache(maxsize=400)
def decal(kind, label, state):
    """Each movable prop has a distinct silhouette and local readable state."""
    im = Image.new("RGBA", (252,190))
    d = ImageDraw.Draw(im)
    x, y = 126, 78
    accent = CORAL if state in ("stop", "b", "fail") else TEAL
    paper = PEACH if state == "b" else MINT
    if kind in ("fields","request"):
        box(d,(15,44,237,111),WHITE,radius=7)
        text(d,126,77,"地区 · 月份 · 销量" if kind=="fields" else "读取今日销量",
             20,TEAL,True,"mm")
        if state=="signed":
            box(d,(156,99,227,127),GOLD,None,5)
            text(d,191,113,"已认证",15,INK,True,"mm")
    elif kind in ("sheet","record"):
        d.polygon([(72,16),(153,16),(180,43),(180,145),(72,145)], fill=WHITE, outline=INK,width=3)
        d.polygon([(153,16),(153,43),(180,43)], fill=paper,outline=INK,width=2)
        text(d,83,44,"XLS" if kind=="sheet" else "LOG",19,accent,True)
        for row in range(4):
            py=66+row*19
            d.line((83,py,168,py),fill=LINE,width=2)
            if kind=="record":
                text(d,86,py+7,("✓" if row<2 else "·"),12,TEAL)
                d.line((107,py+7,158-row*3,py+7),fill=accent,width=2)
        if kind=="sheet":
            for px in (101,130,151):
                d.line((px,65,px,123),fill=LINE,width=2)
            d.rectangle((103,86,128,101),fill=GOLD)
    elif kind in ("dashboard","browser","laptop"):
        box(d,(19,24,231,136),INK if state=="off" else WHITE, radius=8)
        if state=="off":
            d.line((41,118,208,118),fill=GRAY,width=2)
            d.ellipse((121,70,133,82),outline=GRAY,width=2)
        else:
            d.rectangle((23,28,227,47),fill=paper)
            for i in range(3): d.ellipse((30+10*i,34,35+10*i,39),fill=(accent if i==0 else LINE))
            if state=="loading":
                text(d,38,78,"正在生成网页",18,INK,True)
                box(d,(38,101,209,115),CREAM,LINE,5)
                box(d,(41,104,99,112),TEAL,None,4)
            elif kind=="browser":
                text(d,44,79,"地区     月份     销量",15,INK,True)
                text(d,44,108,"华东      06       42",17,TEAL)
            else:
                text(d,35,64,{"fail":"全国","east":"华东","south":"华南","b":"客户 B"}.get(state,"销售看板"),16,accent,True)
                for i,h in enumerate(([22,42,30,54,45,39] if state not in ("east","south") else [13,31,21,36,23,33])):
                    px=43+i*27
                    box(d,(px,123-h,px+15,123),GOLD if i==3 else (accent if i%2==0 else paper),None,2)
        if kind=="laptop":
            d.polygon([(19,137),(231,137),(249,149),(3,149)], fill=LINE,outline=INK,width=2)
    elif kind=="phone":
        box(d,(83,8,168,151),INK,radius=16)
        box(d,(89,14,162,144),CREAM,None,12)
        box(d,(107,17,144,22),INK,None,3)
        text(d,100,48,"任务",18,INK,True)
        box(d,(98,65,154,94),paper,None,6)
        text(d,105,79,"销售表",14,accent)
        text(d,101,119,"已完成" if state=="done" else "已发送",14,TEAL,True)
    elif kind in ("server","pool"):
        for i in range(3):
            yy=36+i*31
            box(d,(54,yy,196,yy+26),paper if i==0 else WHITE,radius=6)
            d.ellipse((65,yy+9,73,yy+17),fill=accent)
            for j in range(5): d.line((146+j*7,yy+8,146+j*7,yy+18),fill=GRAY,width=2)
    elif kind=="folder":
        d.polygon([(40,52),(93,52),(105,64),(205,64),(205,132),(40,132)],fill=GOLD,outline=INK,width=3)
        box(d,(35,73,214,139),PEACH if state=="b" else "#FBE2A3",radius=6)
        text(d,124,105,"销售看板" if state!="blank" else "工作目录",20,INK,True,"mm")
    elif kind=="loop":
        d.ellipse((65,15,185,135),fill=paper,outline=INK,width=3)
        d.arc((78,28,172,123),20,270,fill=accent,width=6)
        d.polygon([(126,23),(141,31),(125,38)],fill=accent)
        text(d,x,y,"Loop",25,INK,True,"mm")
    elif kind=="model":
        for i in range(8):
            a=math.pi*i/4
            d.line((x+54*math.cos(a),y+54*math.sin(a),x+71*math.cos(a),y+71*math.sin(a)),fill=INK,width=3)
        d.regular_polygon((x,y,53),8,rotation=22.5,fill=GOLD,outline=INK,width=3)
        text(d,x,y,"模型",24,INK,True,"mm")
    elif kind in ("key","pass"):
        if kind=="key":
            d.ellipse((41,48,110,117),fill=GOLD,outline=INK,width=3)
            d.ellipse((57,67,80,90),fill=CREAM,outline=INK,width=2)
            d.polygon([(107,72),(202,72),(202,99),(185,99),(185,91),(169,91),(169,102),(151,102),(151,90),(106,90)],fill=GOLD,outline=INK,width=3)
        else:
            box(d,(29,38,223,126),paper,radius=14)
            text(d,49,68,"临时凭证",22,TEAL,True)
            text(d,49,101,"READ  /  只读",18)
            for i in range(8): d.line((181+4*i,64,181+4*i,104),fill=INK,width=1+i%2)
    elif kind=="gate":
        for px in (82,147):
            d.polygon([(px,39),(px+20,29),(px+20,118),(px,129)],fill=MINT,outline=INK,width=3)
        d.line((72,137,176,137),fill=INK,width=4)
    elif kind=="clock":
        d.ellipse((69,20,181,132), fill=WHITE,outline=INK,width=3)
        d.line((125,39,125,76,154,90),fill=CORAL,width=5)
    elif kind=="image":
        for i in (2,1,0):
            yy=46+i*15
            d.polygon([(42,yy),(126,yy-26),(210,yy),(126,yy+30)],fill=(WHITE,MINT,GOLD)[i],outline=INK,width=3)
    elif kind=="cursor":
        d.polygon([(107,42),(150,80),(131,83),(141,102),(130,109),(119,88),(107,103)],fill=INK,outline=WHITE,width=2)
    elif kind=="block":
        d.regular_polygon((x,y,46),8,rotation=22.5,fill=CORAL,outline=INK,width=3)
        d.line((102,78,150,78), fill=WHITE,width=8)
    if label:
        text(d,126,169,label,19,INK,True,"mm")
    return im


@lru_cache(maxsize=500)
def sprite(kind,label,state,scale):
    panel=decal(kind,label,state)
    return panel.resize((round(panel.width*scale),round(panel.height*scale)),Image.Resampling.LANCZOS)


def prop(im,k,x,y,label="",s=1,state=""):
    obj=sprite(k,label,state,round(s,2))
    im.paste(obj,(round(x-obj.width/2),round(y-78*s)),obj)


def zone(d,left,right,title,color=MINT,top=155,bottom=406):
    box(d,(left+4,top+6,right+4,bottom+6),"#C7D2C7",None,16)
    box(d,(left,top,right,bottom),color,INK,16)
    text(d,left+16,top+24,title,17,INK,True)


def badge(d,x,y,msg,color=TEAL):
    w=int(font(16,True).getlength(msg))+26
    box(d,(x-w/2,y-17,x+w/2,y+17),color,None,12)
    text(d,x,y,msg,16,WHITE,True,"mm")


def moving(im,u,a,b,k,label="",s=.52,state=""):
    f=smooth(u)
    x=a[0]+(b[0]-a[0])*f
    y=a[1]+(b[1]-a[1])*f-32*math.sin(f*math.pi)
    prop(im,k,x,y,label,s,state)


# Source anchors are matched verbatim in the accepted manuscript.
# Slug, section, opening words, visual question, direction, focal action.
SHOTSPEC = [
 ("intro","开场","现在，千问办公","从一句话到一张看板","文件进入浏览器窗口，表格展开为可筛选的销量看板。","生成 PPT"),
 ("send","S01","举个例子","指令发出，电脑关了","左侧手机送出销售表，右侧电脑屏幕熄灭，保留尚未完成的网页。","电脑关了"),
 ("headers","S02","首先，看一下","模型先要知道哪些列？","固定模型位置，工作表进入程序。放大表头，三列字段由工具返回模型。","于是它提出"),
 ("test","S02","模型拿到列名","点击华东，图上显示什么？","生成的看板停稳后让指针落在地区筛选上。全国值仍在，读回错误后再试。","还是全国的销量"),
 ("repeat","S02","像这样，模型决定","结果怎样变成下一轮的起点？","按顺序点亮模型、工具、结果。回程信号抵达模型，第二轮接续。","这一来一回"),
 ("local","S03","回到最开始","任务在电脑上运行","手机已发送，电脑正处理。关机时电脑熄屏，执行状态同时停住。","电脑关了"),
 ("cloud","S03","要想在电脑关机","服务端接手之后","销售表跨到服务端。服务器收到后继续处理，电脑保持关机。","只要销售表已经上传"),
 ("clash","S04","但是，有一个问题","两份网页都叫销售看板","两份同名看板先后进入同一工作目录，后落下的文件盖住前者。","后保存的网页"),
 ("divide","S04","这时候，沙箱","两个任务分别保存","保留两张看板的颜色，把共享区分到两个工作目录。第二次写入仅在左侧闪亮。","你重新生成一次网页"),
 ("limit","S001","那什么是沙箱","沙箱的边界在哪里？","在同一任务外围画出边界，依次展示工作目录、网络访问和内存额度。","平台决定"),
 ("deny","S001","云端 Agent 可以","写错目录时会怎样？","网页从项目目录移向另一个客户目录，抵达边界后停住，目标目录保持原状。","路径写错"),
 ("outside","S05","那么还有一个问题","Loop 放在沙箱外面","先摆出服务端和沙箱两个位置。控制请求从循环进入沙箱，点击华东后结果沿原路返回。","一种是服务端负责"),
 ("inside","S05","另一种是把整套","Loop 也可以放进去","循环从服务端移入沙箱，与工具一起执行。外侧服务留下启动、授权与回收。","放进沙箱"),
 ("persist","S06","OK，销售看板做好了","回收后，昨天的文件在哪里？","先把网页存到外部目录，再撤下旧环境。新的沙箱出现，重新打开同一份看板。","新沙箱接上这个目录"),
 ("resume","S06","如果昨天任务只做到一半","下一步该从哪里继续？","左侧显示完成的华东测试，进度记录进入新环境，右侧从华南测试接手。","程序读出这个检查点"),
 ("pass","S07","再往前走一步","怎样读到今天的销量？","业务表在边界外，临时只读通行证随请求出发，读表后到期。","到点就失效"),
 ("gateway","S07","也可以把真正能访问","密钥在哪一侧？","请求先到网关，密钥在网关侧接入。带凭证的请求抵达业务系统。","再给请求带上密钥"),
 ("cold","S08","最后还有个体验问题","改一个地区，要等什么？","看板等在右侧。环境先完成浏览器和解释器准备，随后才打开页面检查。","也得先等浏览器装好"),
 ("warm","S08","平台可以提前","哪些工作能提前做？","预装镜像进入准备区，干净实例先启动。任务抵达时取一个，空闲实例进入休眠。","等任务来了直接分配"),
 ("finish","S09","回到开头。关上电脑","关机以后，谁做完网页？","开场手机与已关机电脑回到原位。已接手的云端送回完成的看板，两个客户目录分开。","答案一定是云端"),
]

@lru_cache(maxsize=32)
def base(number):
    slug,section,_,title,_,_=SHOTSPEC[number]
    im=Image.new("RGB",SIZE,CREAM)
    d=ImageDraw.Draw(im)
    for y in range(130,458,18):
        for x in range(30,937,18): d.point((x,y),fill="#C1D0C4")
    d.rectangle((0,0,959,9),fill=TEAL)
    text(d,39,39,"AGENT   /   执行现场",16,TEAL,True)
    text(d,920,39,"机制示意    /    "+section,15,GRAY,False,"rm")
    text(d,39,93,title,36,INK,True)
    d.line((37,120,923,120),fill=INK,width=2)
    d.line((37,450,923,450),fill=LINE,width=1)
    for i in range(len(SHOTSPEC)):
        d.rectangle((38+44*i,456,76+44*i,459),fill=(TEAL if i==number else LINE))
    return im


def draw_scene(number,u,trigger):
    slug=SHOTSPEC[number][0]
    im=base(number).copy()
    d=ImageDraw.Draw(im)
    # The held state before a spoken trigger leaves room to read the object.
    beat=window(u, max(0,trigger-.055), min(.99,trigger+.085))
    def route(a,b): arrow(d,a,b,GRAY)
    def place(k,x,y,label="",s=1,state=""): prop(im,k,x,y,label,s,state)
    def travel(k,a,b,p,label="",s=.55,state=""): moving(im,p,a,b,k,label,s,state)
    if slug=="intro":
        zone(d,49,465,"办公任务",top=169,bottom=389)
        for i,word in enumerate(("整理文件","分析数据","生成 PPT")):
            text(d,75,234+i*47,word,22,TEAL if i<=u*4 else GRAY,True)
        place("sheet",335,274,"销售表",.91)
        place("dashboard",713,263,"交互网页",1.35,"east")
        travel("sheet",(370,285),(639,275),window(u,.25,.78),s=.45)
    elif slug in ("send","local","cloud","finish"):
        cloud = slug in ("cloud","finish")
        place("phone",143,277,"手机入口",1.12,"done" if slug=="finish" and beat>.9 else "")
        place("laptop",484 if cloud else 685,278,"你的电脑",.88 if cloud else 1.28,
              "off" if ((cloud and (slug=="finish" or beat>.86)) or (not cloud and beat>.8)) else "loading")
        if cloud:
            zone(d,665,913,"服务端已接手" if beat>.65 or slug=="finish" else "服务端",top=158,bottom=393)
            place("server",784,251,"云端执行",.8)
            if slug=="cloud":
                route((219,206),(655,206))
                travel("sheet",(208,206),(690,206),beat,s=.55)
                if beat>.9: badge(d,784,363,"检查网页中")
            else:
                route((675,349),(230,349))
                travel("dashboard",(747,336),(237,336),window(u,trigger,.87),s=.62,state="east")
                for j,customer in enumerate(("客户 A","客户 B")):
                    box(d,(682+j*110,342,778+j*110,373),WHITE if not j else PEACH,INK,5)
                    text(d,730+j*110,357,customer,15,INK,True,"mm")
        else:
            route((235,269),(532,269))
            travel("sheet",(223,274),(570,274),window(u,.04,max(.20,trigger-.05)),s=.61)
            if beat>.85: badge(d,685,402,"任务停在本机" if slug=="local" else "还能做完吗？",CORAL)
    elif slug=="headers":
        place("model",171,257,"模型",1.05)
        place("browser",726,267,"销售表 · 表头",1.37)
        route((598,219),(305,219))
        if beat>.1:
            travel("fields",(589,221),(285,221),window(u,trigger,.90),s=.74)
    elif slug=="test":
        place("dashboard",513,267,"销售看板",1.65,"east" if u>.81 else "fail")
        travel("cursor",(749,370),(501,255),window(u,.08,trigger),s=.85)
        if beat>.7 and u<.80: badge(d,270,225,"仍是全国",CORAL)
        if u>.81: badge(d,263,225,"重试 · 华东")
    elif slug=="repeat":
        pts=[(174,266),(479,266),(782,266)]
        route((257,258),(370,258))
        route((575,258),(675,258))
        d.line([(781,371),(781,405),(173,405),(173,365)],fill=TEAL,width=3)
        for i,(k,l) in enumerate((("model","决定下一步"),("laptop","执行工具"),("record","收集结果"))):
            place(k,*pts[i],l,1.01)
        path=[(230,249),(430,249),(726,249),(784,405),(172,405),(172,343)]
        q=u*2%1
        v=q*(len(path)-1)
        j=min(int(v),len(path)-2)
        x=path[j][0]+(path[j+1][0]-path[j][0])*(v-j)
        y=path[j][1]+(path[j+1][1]-path[j][1])*(v-j)
        d.ellipse((x-8,y-8,x+8,y+8),fill=GOLD,outline=INK,width=2)
    elif slug in ("clash","divide"):
        if slug=="clash":
            zone(d,347,617,"共享工作目录",top=184,bottom=390)
            place("dashboard",147,253,"你的网页",.82,"east")
            place("dashboard",809,253,"同事的网页",.82,"b")
            travel("dashboard",(228,314),(462,302),window(u,.04,.48),s=.78,state="east")
            travel("dashboard",(775,311),(487,289),beat,s=.78,state="b")
            if beat>.9: badge(d,480,408,"同名文件被覆盖",CORAL)
        else:
            gap=window(u,.015,.32)*104
            lx,rx=344-gap,616+gap
            zone(d,lx-160,lx+160,"你的沙箱",top=164,bottom=393)
            zone(d,rx-160,rx+160,"同事的沙箱",PEACH,top=164,bottom=393)
            place("dashboard",lx,276,"销售看板",1.03,"east")
            place("dashboard",rx,276,"销售看板",1.03,"b")
            if beat>.67: badge(d,lx,401,"已重新保存")
    elif slug in ("limit","deny"):
        zone(d,67,521,"获准写入 · 当前项目",top=158,bottom=398)
        place("folder",251,265,"工作目录",1.13)
        if slug=="limit":
            for i,(t,v) in enumerate((("文件","本项目目录"),("网络","指定服务"),("内存","资源上限"))):
                yy=190+i*70
                box(d,(558,yy,874,yy+49),WHITE,LINE,7)
                text(d,575,yy+24,t,18,GRAY)
                if u>(trigger*.5+i*.12): text(d,847,yy+24,v,21,TEAL,True,"rm")
        else:
            zone(d,594,899,"另一客户的目录",PEACH,top=158,bottom=398)
            place("folder",755,278,"未授权",1.01,"b")
            travel("sheet",(321,261),(506,261),beat,s=.62)
            if beat>.88: place("block",557,261,"写入被拦",.64)
    elif slug in ("outside","inside"):
        zone(d,47,403,"服务端",top=158,bottom=397)
        zone(d,489,908,"沙箱",top=158,bottom=397,color="#DDEAE0")
        place("dashboard",776,268,"点击华东",.95,"east")
        if slug=="outside":
            place("loop",228,267,"组织下一轮",1.08)
            route((322,229),(684,229))
            route((681,340),(316,340))
            travel("sheet",(338,220),(672,220),window(u,trigger,.56),s=.42)
            if u>.52: travel("record",(675,330),(318,330),window(u,.52,.90),s=.43)
        else:
            travel("loop",(224,268),(590,268),window(u,.055,.43),"Agent Loop",.88)
            if u>.44:
                text(d,224,272,"启动  /  授权  /  回收",19,TEAL,True,"mm")
                route((662,255),(699,255))
    elif slug=="persist":
        zone(d,54,428,"旧沙箱" if u<.46 else "新沙箱",top=158,bottom=398)
        place("folder",726,262,"持久工作目录",1.22)
        if u<.35: place("dashboard",232,271,"昨天",.90,"east")
        if u<.54:
            travel("sheet",(288,275),(680,275),window(u,.06,.40),s=.60)
        else:
            travel("dashboard",(680,272),(242,272),window(u,.54,max(.74,trigger+.04)),s=.89,state="south" if u>.94 else "east")
        if u>.84: badge(d,237,373,"已添加华南" if u>.94 else "已打开昨天的看板")
    elif slug=="resume":
        place("record",240,265,"任务检查点",1.27)
        place("dashboard",730,258,"恢复销售看板",1.27,"south" if beat>.67 else "east")
        travel("record",(321,266),(594,266),beat,s=.53)
        badge(d,245,402,"华东 · 已测")
        badge(d,727,402,"华南 · 开始测试" if beat>.68 else "华南 · 待测",TEAL if beat>.68 else GRAY)
    elif slug in ("pass","gateway"):
        zone(d,48,330,"沙箱",top=158,bottom=393)
        place("dashboard",186,261,"销售看板",.91,"east")
        place("server",792,261,"业务系统",1.1)
        route((313,273),(690,273))
        if slug=="pass":
            travel("pass",(316,272),(649,272),window(u,.35,max(.64,trigger)),s=.74)
            if beat>.8: badge(d,486,373,"凭证到期",CORAL)
        else:
            place("gate",489,269,"网关",.90)
            place("key",490,161,"",.45)
            if u<.57:
                travel("request",(279,293),(485,293),window(u,.06,.45),s=.72)
            else:
                travel("request",(485,293),(700,293),window(u,.57,.91),s=.72,state="signed")
    elif slug in ("warm","cold"):
        if slug=="cold":
            place("clock",192,264,"等待环境准备",1.10)
            place("laptop",717,263,"销售看板",1.23,"off" if u<.9 else "south")
            for i,name in enumerate(("浏览器","Python")):
                x,y=367,234+i*65
                text(d,x,y,name,18,INK,True)
                box(d,(x,y+17,x+157,y+28),WHITE,LINE,4)
                filled=round(153*window(u,.1+.23*i,.63+.23*i))
                if filled: box(d,(x+2,y+19,x+2+filled,y+26),TEAL,None,3)
        else:
            place("image",150,261,"预装镜像",.98)
            zone(d,303,637,"预热池",top=158,bottom=397)
            place("server",394,269,"就绪",.59)
            if u<.65: place("server",544,269,"就绪",.59)
            travel("server",(544,269),(775,269),window(u,trigger,.74),"分配给任务" if u>.65 else "",.70)
            if u>.83: badge(d,397,365,"空闲 · 休眠",GRAY)
    return im

def units(s):
    return len(re.sub(r"[A-Za-z]+","字字",s)) + .85*len(re.findall(r"[。？！]",s))


def chunks(s):
    """Prefer breath groups, retaining every character of the approved text."""
    groups=re.findall(r"[^，。？！；：、]+[，。？！；：、]*|[，。？！；：、]+",s)
    pending=""
    for group in groups:
        if pending and units(pending+group)>24:
            yield pending
            pending=""
        pending+=group
        if pending.endswith(("。","？","！")) or units(pending)>22:
            yield pending
            pending=""
    if pending:
        yield pending


def stamp(frame):
    ms=round(frame*1000/FPS)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def preview_card(idx, images, lines):
    out=Image.new("RGB",(960,242),CREAM)
    d=ImageDraw.Draw(out)
    for j,img in enumerate(images):
        out.paste(img.resize((314,177),Image.Resampling.LANCZOS),(3+j*320,9))
        text(d,10+j*320,206,lines[j],15,GRAY)
    out.save(FRAMES/f"M{idx+1:02}.jpg",quality=85)


def build():
    manuscript=(ROOT/"manuscript/script.md").read_text()
    spoken="".join(line.strip() for line in manuscript.splitlines()
                   if line.strip() and not re.match(r"^S\d+（",line))
    offsets=[]
    for spec in SHOTSPEC:
        offsets.append(spoken.index(spec[2],offsets[-1]+1 if offsets else 0))
    offsets.append(len(spoken))
    captions=[]
    timeline=[]
    board=[
        "# 云端 Agent 为什么需要沙箱 · 静音分镜",
        "",
        "采用作者定稿 47ee940。横屏 16∶9，深青色代表当前任务，橘色代表同事的任务或拦截。所有界面与数值均为机制示意。时间按阅读与口播估算，审看时可打开内封中文字幕。",
        "",
        "观看难点是区分任务在哪里运行、写入归谁、环境回收后什么还能找回来。先跟手机发出的销售表走，出现两份同名看板时才画沙箱边界。关机和沙箱回收分别改变执行者、执行环境，保留同一份看板供观众辨认。",
        "",
        "按 Mercury《技术科普怎么剪》追踪一个对象。M07 借 Table-video 样片约 00:10–00:12 的跨区交接，任务先越界，接收端再改变状态。比较下方参考图，看看销售表落到服务端后，能否认出电脑已经退出、任务仍在进行。",
        "",
        "![任务跨区参考与本片落点](../reference/交接对照.jpg)",
        "",
        "下列三帧依次为入镜、动作发生、落定。图中物件由本片 src/animatic.py 绘制。字幕留给播放器底部，每镜均为静音；配音后再定位点击、保存和完成的声音。",
    ]
    elapsed=0
    frame_samples=[]
    for idx,(slug,section,anchor,title,direction,trigger) in enumerate(SHOTSPEC):
        s=spoken[offsets[idx]:offsets[idx+1]]
        begin=elapsed
        lines=list(chunks(s))
        assert "".join(lines)==s
        for line in lines:
            end=elapsed+max(10,round(FPS*(units(line)/5.4+.12)))
            captions.append(f"{len(captions)+1}\n{stamp(elapsed)} --> {stamp(end)}\n{line}")
            elapsed=end
        frames=elapsed-begin
        trigger_at=s.index(trigger)
        t=units(s[:trigger_at])/units(s)
        t=max(.09,min(.86,t))
        path=SHOTS/f"M{idx+1:02}.mp4"
        cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
             "-s","960x540","-r",str(FPS),"-i","-","-an","-c:v","libx264",
             "-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for n in range(frames):
                image=draw_scene(idx,n/(frames-1),t)
                proc.stdin.write(image.tobytes())
            proc.stdin.close()
            if proc.wait(): raise RuntimeError(f"镜头编码失败 {path}")
        mid=min(.84,max(.38,t+.04))
        samples=[draw_scene(idx,v,t) for v in (0,mid,1)]
        preview_card(idx,samples,["入镜",f"动作 · {trigger}","落定"])
        frame_samples.append(samples[1].resize((240,135)))
        timeline.append({"video":str(path.relative_to(ROOT)),"frames":frames})
        board.extend(["",f"## M{idx+1:02}　{title}","",
                      f"{section}　·　估时 {stamp(begin)[3:8]}–{stamp(elapsed)[3:8]}",
                      "",f"“{lines[0]}”　动作锚点“{trigger}”。","",direction,
                      "",f"![镜头起止与动作缩略图](frames/M{idx+1:02}.jpg)"])
        if slug=="cloud":
            comp=Image.new("RGB",(880,550),CREAM)
            cd=ImageDraw.Draw(comp)
            for j,sec in enumerate((10,12)):
                ref=Image.open(ROOT/f"reference/交接-{sec}.jpg").convert("RGB")
                comp.paste(ref.resize((440,248)),(j*440,0))
                comp.paste(draw_scene(idx, .3 if j==0 else .96,t).resize((440,248)),(j*440,275))
            text(cd,12,261,"Table-video     00:10   →   00:12",16)
            text(cd,12,535,"本片 M07     销售表发出   →   服务端接手",16)
            comp.save(ROOT/"reference/交接对照.jpg",quality=88)
        print(f"M{idx+1:02}  {frames} frames",flush=True)
    sheet=Image.new("RGB",(960,5*158),CREAM)
    sd=ImageDraw.Draw(sheet)
    for i,img in enumerate(frame_samples):
        x,y=i%4*240,i//4*158
        sheet.paste(img,(x,y))
        text(sd,x+8,y+146,f"M{i+1:02}   {SHOTSPEC[i][1]}",13)
    sheet.save(ROOT/"storyboard/总览.jpg",quality=90)
    (ROOT/"storyboard/board.md").write_text("\n".join(board)+"\n")
    (ROOT/"storyboard/估时字幕.srt").write_text("\n\n".join(captions)+"\n")
    (ROOT/"src/timeline.json").write_text(json.dumps({"size":list(SIZE),"fps":FPS,"shots":timeline,
         "subtitles":"storyboard/估时字幕.srt"},ensure_ascii=False,indent=2)+"\n")


if __name__=="__main__":
    build()
