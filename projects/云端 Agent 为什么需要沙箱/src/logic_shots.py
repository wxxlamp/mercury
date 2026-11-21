"""Miniature Agent Loop and gateway scenes for the storyboard."""
import math
import random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

INK, GREEN, PAPER = "#243c3e", "#267d69", "#f6f2e8"


@lru_cache(None)
def font(size):
    return ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", size)


def word(d,x,y,s,n=18,c=INK,anchor="mm"):
    d.text((x,y),s,font=font(n),fill=c,anchor=anchor)


def ease(t,a,b):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)


def between(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b))


def block(d,x,y,w,h,z,front,top,side):
    d.polygon([(x,y),(x+z,y-z*.6),(x+w+z,y-z*.6),(x+w,y)],fill=top)
    d.polygon([(x+w,y),(x+w+z,y-z*.6),(x+w+z,y+h-z*.6),(x+w,y+h)],fill=side)
    d.rectangle((x,y,x+w,y+h),fill=front)


def tray(d,x,y,w,depth):
    dx=depth*.32
    shape=[(x,y),(x+dx,y-depth),(x+w+dx,y-depth),(x+w,y)]
    d.polygon([(a+5,b+24) for a,b in shape],fill="#ded4bf")
    d.polygon([(x,y),(x+w,y),(x+w,y+18),(x,y+18)],fill="#bb8e61")
    d.polygon([(x+w,y),(x+w+dx,y-depth),(x+w+dx,y-depth+18),(x+w,y+18)],fill="#966b45")
    d.polygon(shape,fill="#deb88a")
    d.polygon([(x+13,y-7),(x+dx+7,y-depth+7),(x+w+dx-14,y-depth+7),(x+w-8,y-7)],fill="#ebd7b1")
    r=random.Random(75)
    for _ in range(w):
        v=r.uniform(.12,.88)
        px=x+dx*v+r.uniform(15,w-15)
        py=y-depth*v
        d.line((px,py,px+1,py),fill="#d5be99")
    d.rounded_rectangle((x+w/2-32,y-1,x+w/2+32,y+18),4,fill="#836442")
    word(d,x+w/2,y+8,"沙箱",15,"#fff4df")


def screen(d,x,y,on=False):
    block(d,x-53,y-80,106,72,8,"#354f50","#9eb8af","#57776e")
    d.rectangle((x-48,y-74,x+48,y-15),fill="#fffbea")
    word(d,x,y-62,"销售看板",14)
    d.rounded_rectangle((x-32,y-48,x+32,y-22),7,fill=GREEN if on else "#dce9df")
    word(d,x,y-35,"华东",17,"white" if on else INK)
    d.polygon([(x-8,y-8),(x+8,y-8),(x+9,y),(x+23,y+3),(x-21,y+3)],fill="#66847a")


def node(d,pos,title,active,model):
    x,y=pos
    d.ellipse((x-35,y-8,x+40,y+12),fill="#d6cdbb")
    block(d,x-28,y-36,55,39,10,GREEN if active else "#708a7e","#a8c6b3","#4c6c5f")
    if model:
        pts=[(x-17,y-13),(x-6,y-28),(x+13,y-21),(x+10,y-9),(x-7,y-9)]
        d.line(pts+[pts[0]],fill="#fff5da",width=2)
        for px,py in pts:
            d.ellipse((px-3,py-3,px+3,py+3),fill="#fff5da")
    else:
        word(d,x,y-17,"{  }",23,"#fff5da")
    word(d,x,y+26,title)


def loop(d,t):
    u=ease(t,.58,.73)
    word(d,64,78,"Agent Loop",33,anchor="lm")
    word(d,64,122,"服务端组织循环" if t<.66 else "沙箱内运行 Agent 程序",22,GREEN,"lm")
    tray(d,423,387,394,153)
    a=(150,218)
    b=between((281,319),(597,321),u)
    c=(758,311)
    f=min(1,t/.55) if t<.59 else max(0,(t-.73)/.27)
    node(d,a,"远端模型推理",f<.28 or f>.94,True)
    node(d,b,"程序响应",.22<f<.52,False)
    screen(d,*c,f>.62)
    if .45<f<.8:
        x,y=between((701,317),(765,280),ease(f,.45,.62))
        d.polygon([(x,y),(x+5,y+21),(x+9,y+13),(x+17,y+11)],fill=INK,outline="white")
    if not .57<t<.73:
        if f<.30:
            p=between((a[0]+40,a[1]+1),(b[0]-16,b[1]-44),ease(f,0,.30))
            msg="点击华东"
        elif f<.62:
            p=between((b[0]+18,b[1]-43),(c[0]-50,c[1]-55),ease(f,.30,.62))
            msg="调用工具"
        else:
            origin=(c[0]-47,c[1]-88)
            relay=(b[0],b[1]-51)
            end=(a[0]+46,a[1]-47)
            if f<.80:
                v=ease(f,.63,.79)
                x,y=between(origin,relay,v)
            else:
                v=ease(f,.81,.97)
                x,y=between(relay,end,v)
            p=(x,y-18*math.sin(math.pi*v))
            msg="华东 · 42 件"
        x,y=p
        half=70 if f>=.62 else 39
        d.rounded_rectangle((x-half,y-13,x+half,y+13),13,fill="#fae5b3",outline="#cba968")
        word(d,x,y,msg,15)
    if t>.74:
        word(d,174,327,"外部服务",22)
        word(d,174,359,"启动 · 授权 · 回收",17,GREEN)


def gateway(d,t):
    word(d,64,78,"读取今天的销量",33,anchor="lm")
    word(d,64,122,"临时通行证" if t<.24 else "网关代请求认证",22,GREEN,"lm")
    tray(d,76,366,207,95)
    screen(d,186,305)
    if t<.24:
        d.rounded_rectangle((380,183,650,329),15,fill="#fff8e4",outline="#bc9b65",width=3)
        word(d,405,213,"临时通行证",24,anchor="lm")
        word(d,405,260,"权限   仅读销售表",19,anchor="lm")
        word(d,405,298,"有效期至  10:30",18,"#9b622e","lm")
        return
    d.ellipse((432,304,571,336),fill="#dad1bd")
    for x in (459,524):
        block(d,x,199,18,118,15,"#5b9e82","#b6dbbc","#3b7160")
    block(d,459,191,83,17,15,"#348568","#c0e2be","#346d57")
    word(d,505,172,"网关",19,GREEN)
    block(d,557,263,53,47,10,"#ded3b5","#f4ead1","#b6a786")
    d.ellipse((563,278,577,292),outline="#a16827",width=4)
    d.line([(577,285),(595,285),(595,292)],fill="#a16827",width=4)
    word(d,592,342,"密钥留在门后",15,"#996029")
    for x,y in ((815,220),(847,246),(785,260)):
        block(d,x,y,43,55,16,"#b9cdc1","#e1eade","#90aa9b")
        for yy in (y+12,y+25,y+39):
            d.line((x+8,yy,x+34,yy),fill="#779386",width=2)
    word(d,838,332,"业务系统",19)
    x,y=between((275,277),(455,274),ease(t,.26,.48))
    if t>.74:
        x,y=between((455,274),(790,278),ease(t,.74,.84))
    if t>.86:
        x,y=between((790,278),(235,298),ease(t,.86,.98))
    d.rounded_rectangle((x-52,y-28,x+52,y+27),4,fill="#fff8e7",outline="#997e56",width=2)
    d.line([(x-51,y-26),(x,y-4),(x+51,y-26)],fill="#bda583",width=2)
    word(d,x,y+11,"销售查询" if t<.86 else "今日 12 件",15)
    if .68<t<.86:
        d.ellipse((x+29,y-36,x+54,y-11),fill=GREEN,outline="white",width=2)
        d.line([(x+35,y-24),(x+40,y-19),(x+49,y-29)],fill="white",width=2)
    stamp_home=(584,257)
    seal=(496,251)
    if t<.68:
        v=ease(t,.605,.68)
        sx,sy=between(stamp_home,seal,v)
    else:
        v=ease(t,.69,.755)
        sx,sy=between(seal,stamp_home,v)
    sy-=24*math.sin(math.pi*v)
    d.ellipse((sx-6,sy-21,sx+6,sy-9),fill="#946343")
    d.rectangle((sx-4,sy-13,sx+4,sy-5),fill="#ab7a50")
    d.rounded_rectangle((sx-13,sy-6,sx+13,sy+1),3,fill="#78543d")
    if .32<t<.84:
        word(d,340,172,"身份   看板任务",18,GREEN if t>.51 else INK)
        word(d,340,200,"目标   销售服务",18,GREEN if t>.60 else INK)
    if .50<t<.73:
        word(d,475,368,"身份已核对" if t<.60 else "目标已核对" if t<.66 else "已附认证",18,GREEN)
    if t>.86:
        word(d,802,370,"返回今日销量",18,GREEN)


def scene(k,t,proof=None):
    im=Image.new("RGB",(960,540),PAPER)
    {7:loop,10:gateway}[k](ImageDraw.Draw(im),t)
    return im
