"""Photo plates and the task handoff, in the locked shot chosen for S01/S03/S09."""
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CREAM = "#f1eddf"
INK = "#1a2e34"
TEAL = "#08746b"
GOLD = "#e9bd70"


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", size, index=int(bold))


def text(d, x, y, s, n, color=INK, bold=False, anchor="lm"):
    d.text((x, y), s, font=font(n, bold), fill=color, anchor=anchor)


@lru_cache(None)
def plates():
    im = Image.open(ROOT/"assets/Mac开合.png").convert("RGB")
    w,h=im.size
    cuts=[0,round(.349*h),round(.662*h),h]
    return [im.crop((0,cuts[i]+2,w,cuts[i+1]-2)) for i in range(3)]


def smooth(t,a,b):
    v=min(1,max(0,(t-a)/(b-a)))
    return v*v*(3-2*v)


def full_photo(im):
    return ImageOps.fit(im,(960,540),method=Image.Resampling.LANCZOS,centering=(.5,.56))


def lower(im,headline,detail):
    dark=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(dark)
    for y in range(361,540):
        alpha=round(220*((y-361)/179)**.82)
        d.line((0,y,960,y),fill=(11,21,24,alpha))
    im.paste(dark,(0,0),dark)
    d=ImageDraw.Draw(im)
    text(d,43,452,headline,33,"#fffdf7",True)
    text(d,45,502,detail,20,"#e2e8d6")


def desk(t,ending):
    stage=2 if ending else (0 if t<.41 else 1 if t<.68 else 2)
    im=full_photo(plates()[stage])
    if ending and t>.39:
        d=ImageDraw.Draw(im)
        by=185-round(15*smooth(t,.39,.54))
        d.rounded_rectangle((52,by,382,by+119),radius=15,fill="#f6f9ef",outline="#8ca697",width=2)
        text(d,75,by+27,"T-017   ·   已完成",18,TEAL,True)
        text(d,75,by+72,"华东销量   42 件" if t>.71 else "销售看板已送达",26,INK,True)
        d.line((165,by+119,120,394),fill="#faf4df",width=3)
    if ending:
        lower(im,"关机后，手机收到了看板","T-017  已由服务端完成" if t>.45 else "等待服务端回执")
    else:
        lower(im,("手机已发出销售表","电脑正在关机","电脑已关机，任务呢？")[stage],
              "T-017   /   生成按地区筛选的销售看板")
    return im


@lru_cache(None)
def cloud():
    w,h=350,200
    mask=Image.new("L",(w,h)); md=ImageDraw.Draw(mask)
    for b in ((9,68,132,168),(67,42,209,165),(130,13,264,159),(217,65,335,169)):
        md.ellipse(b,fill=255)
    md.rounded_rectangle((56,93,283,166),radius=35,fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(1))
    obj=Image.new("RGBA",(w,h))
    od=ImageDraw.Draw(obj)
    for y in range(h):
        f=y/h
        od.line((0,y,w,y),fill=(round(247-85*f),round(253-69*f),round(251-46*f),255))
    obj.putalpha(mask)
    return obj


def runner(t):
    im=Image.new("RGB",(960,540),CREAM)
    d=ImageDraw.Draw(im)
    local=t<.19
    stage=(0 if t<.09 else 2) if local else (0 if t<.53 else (1 if t<.59 else 2))
    photo=ImageOps.fit(plates()[stage],(384,241),method=Image.Resampling.LANCZOS,centering=(.66,.5))
    text(d,37,44,"同一个关机动作，任务在哪里？",33,INK,True)
    text(d,37,92,"本机执行" if local else "服务端执行",22,TEAL,True)
    im.paste(photo,(30,160))
    text(d,37,435,"本机已停" if local and stage==2 else ("电脑已关机" if stage==2 else "你的 Mac"),22,INK,True)
    obj=cloud()
    im.paste(obj,(579,161),obj)
    text(d,753,269,"云端服务",29,INK,True,"mm")
    if local:
        text(d,755,371,"尚未接手",24,"#6b716a",anchor="mm")
        return im
    if .19<=t<.595:
        fraction=smooth(t,.19,.31)
        ex=425+round(183*fraction)
        d.line((417,255,ex,255),fill=TEAL,width=6)
        d.polygon([(ex+10,255),(ex-6,246),(ex-6,264)],fill=TEAL)
        text(d,511,229,"T-017",20,INK,True,"mm")
    if t>=.32:
        text(d,754,322,"已接收  T-017",18,TEAL,True,"mm")
        phase=max(0,(t-.595)/.405)*2.12
        # Actual pointer circles the cloud through two work/test rounds after power-off.
        angle=phase*math.tau-math.pi/2
        cx,cy=649,398
        d.ellipse((cx-23,cy-23,cx+23,cy+23),outline="#a6b7ac",width=3)
        x,y=cx+23*math.cos(angle),cy+23*math.sin(angle)
        d.ellipse((x-6,y-6,x+6,y+6),fill=TEAL)
        if t<.61: status="就绪，等待检查"
        elif phase<1: status="第一轮  ·  返回 90"
        elif phase<1.66: status="第二轮  ·  修正筛选"
        else: status="第二轮  ·  返回 42"
        text(d,687,398,status,20,INK,True)
    return im


def scene(k,t,proof):
    if k==3: return runner(t)
    return desk(t,k==12)
