"""Editable tabletop sequences for the T-017 sales dashboard."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

BG, INK, BLUE, TEAL, ORANGE = "#E9EDF1", "#192E42", "#3867D5", "#117C72", "#DD7848"
WHITE, SKY, MINT, LINE = "#FCFBF7", "#D4E1FA", "#C1E1D9", "#A7B7C6"
WOOD, SAND = "#D6A873", "#EBDBC1"


@lru_cache(None)
def font(n):
    return ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", n)


def txt(d,x,y,s,n=30,c=INK,anchor="mm"):
    d.text((x,y),s,font=font(n),fill=c,anchor=anchor)


def smooth(t,a,b):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)


def mix(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b))


def arc(a,b,u,h=40):
    x,y=mix(a,b,u)
    return x,y-math.sin(math.pi*u)*h


def slab(d,x,y,w,h,z,front,top,side):
    d.polygon([(x,y),(x+z,y-z*.55),(x+w+z,y-z*.55),(x+w,y)],fill=top)
    d.polygon([(x+w,y),(x+w+z,y-z*.55),(x+w+z,y+h-z*.55),(x+w,y+h)],fill=side)
    d.rectangle((x,y,x+w,y+h),fill=front)


def capsule(d,x,y,s,color=BLUE):
    w=d.textlength(s,font=font(28))/2+18
    d.rounded_rectangle((x-w,y-23,x+w,y+23),22,fill=color)
    txt(d,x,y,s,28,WHITE)


def brain(d,x,y):
    d.ellipse((x-84,y+45,x+101,y+81),fill="#CED7DF")
    for i in (16,8,0):
        d.polygon([(x-82,y+i),(x-35,y-49+i),(x+40,y-49+i),(x+85,y+i),(x+37,y+49+i),(x-36,y+49+i)],fill=BLUE if i==0 else "#8CA8D9",outline=INK,width=2)
    pts=[(x-50,y),(x-16,y-23),(x+20,y+14),(x+46,y-13)]
    d.line(pts,fill=WHITE,width=4)
    for a,b in pts:
        d.ellipse((a-7,b-7,a+7,b+7),fill=WHITE)
    txt(d,x,y+103,"远端模型")


def program(d,x,y):
    slab(d,x-64,y-54,128,94,16,INK,"#678399","#314A5E")
    txt(d,x,y-6,"{   }",42,WHITE)
    txt(d,x,y+69,"Agent 程序",28)


def sand(d,x,y,w,depth):
    skew=depth*.28
    q=[(x,y),(x+skew,y-depth),(x+w+skew,y-depth),(x+w,y)]
    d.polygon([(a+8,b+24) for a,b in q],fill="#CFD4D5")
    d.polygon([(x,y),(x+w,y),(x+w,y+18),(x,y+18)],fill="#B78A5D")
    d.polygon([(x+w,y),(x+w+skew,y-depth),(x+w+skew,y-depth+18),(x+w,y+18)],fill="#94683F")
    d.polygon(q,fill=WOOD)
    d.polygon([(x+16,y-8),(x+skew+8,y-depth+8),(x+w+skew-16,y-depth+8),(x+w-10,y-8)],fill=SAND)
    for i in range(w//2):
        v=.1+((i*79)%211)/265
        px=x+skew*v+14+(i*157)%(w-29)
        py=y-depth*v
        d.line((px,py,px+2,py),fill="#CFBA97")
    d.rounded_rectangle((x+w*.5-65,y-6,x+w*.5+65,y+23),5,fill="#8D6647")
    txt(d,x+w*.5,y+6,"沙箱",28,WHITE)


def pointer(d,x,y):
    d.polygon([(x,y),(x+7,y+41),(x+17,y+27),(x+34,y+22)],fill=INK,outline=WHITE,width=2)


def sheet(d,x,y,mark=False):
    d.rounded_rectangle((x+6,y+8,x+392,y+234),12,fill=LINE)
    d.rounded_rectangle((x,y,x+386,y+226),12,fill=WHITE)
    d.rounded_rectangle((x,y,x+386,y+54),10,fill=TEAL if mark else INK)
    for j,v in enumerate(("地区","月份","销量")):
        txt(d,x+68+j*126,y+26,v,30,WHITE)
    for i,(place,num) in enumerate((("华东",42),("华南",31),("华北",17))):
        yy=y+81+i*55
        for j,v in enumerate((place,"06",str(num))):
            txt(d,x+68+j*126,yy,v,29)
        if i<2:
            d.line((x+12,yy+27,x+374,yy+27),fill="#DAE1E6",width=2)


def headers(d,t):
    brain(d,175,265)
    program(d,497,370)
    sheet(d,777,169,t>.46)
    txt(d,956,116,"销售表",34)
    if t<.48:
        if t<.25:
            p=arc((210,207),(486,292),smooth(t,.04,.24))
        else:
            p=arc((486,292),(865,144),smooth(t,.27,.46))
        capsule(d,*p,"读取表头")
    else:
        if t<.73:
            x,y=arc((960,195),(506,280),smooth(t,.54,.71),45)
        else:
            x,y=arc((506,280),(260,147),smooth(t,.73,.91),35)
        capsule(d,x,y,"地区   月份   销量",TEAL)
        if t>.90:
            txt(d,270,83,"编写网页代码",31,BLUE)


def dashboard(d,x,y,w,h,count,selected,wrong=False):
    d.rounded_rectangle((x+7,y+8,x+w+7,y+h+8),14,fill=LINE)
    d.rounded_rectangle((x,y,x+w,y+h),14,fill=WHITE)
    d.rounded_rectangle((x,y,x+w,y+46),12,fill=INK)
    txt(d,x+17,y+23,"销售看板",28,WHITE,"lm")
    d.rounded_rectangle((x+20,y+65,x+129,y+111),20,fill=BLUE if selected else SKY)
    txt(d,x+74,y+88,"华东",29,WHITE if selected else INK)
    txt(d,x+w*.65,y+h*.59,str(count),62,ORANGE if wrong else TEAL)
    txt(d,x+w*.65,y+h*.84,"全国销量" if count==90 else "华东销量",28)


def test(d,t):
    x,y=89,149
    slab(d,x,y,432,235,14,INK,"#7290A4","#40566C")
    txt(d,x+24,y+35,"dashboard.js",32,WHITE,"lm")
    txt(d,x+24,y+100,"筛选地区",30,"#A5BECE","lm")
    v=smooth(t,.50,.66)
    d.rectangle((x+24,y+132,x+400,y+190),fill="#294055")
    txt(d,x+41,y+162,"全部地区" if v<.52 else "地区 = 华东",34,WHITE,"lm")
    if 0<v<.58:
        d.line((x+39,y+162,x+39+155*min(1,v*2),y+162),fill=ORANGE,width=5)
    a,b=smooth(t,.04,.21),smooth(t,.09,.22)
    dx=738+(1-a)*60
    dy=153+(1-b)*42
    if t>.055:
        dashboard(d,dx,dy,390,236,42 if t>.80 else 90,t>.29,t>.32 and t<.80)
    if t<.19:
        p=arc((508,225),(735,179),smooth(t,0,.17),26)
        capsule(d,*p,"网页代码")
    if .20<t:
        if t<.47:
            pos=arc((1045,403),(dx+83,dy+93),smooth(t,.22,.31),18)
        elif t<.69:
            pos=arc((dx+83,dy+93),(437,313),smooth(t,.47,.56),30)
        else:
            pos=arc((437,313),(dx+83,dy+93),smooth(t,.69,.81),42)
        pointer(d,*pos)
    if .32<t<.51:
        capsule(d,881,446,"已选华东，仍是全国 90",ORANGE)
    if t>.83:
        capsule(d,881,446,"华东 42  ·  筛选生效",TEAL)


def loop(d,t,mode):
    inside=mode=="inside"
    sand(d,643,489,494,198)
    a=(190,225)
    b=mix((493,341),(743,347),smooth(t,.06,.39) if inside else 0)
    brain(d,*a)
    program(d,*b)
    f=max(0,(t-.32)/.68) if inside else t
    dashboard(d,893,195,269,183,42 if f>.58 else 90,f>.55)
    if mode=="outside":
        txt(d,355,104,"服务端组织 Loop",34)
    if inside:
        txt(d,354,105,"服务端启动环境",34)
    if mode=="cycle":
        txt(d,382,94,"Agent Loop",36)
    # The deployment change is seen before the first tool call.
    if f<.28:
        pos=arc((a[0]+45,a[1]-62),(b[0],b[1]-83),smooth(f,.03,.25))
        msg="推理：点华东"
    elif f<.58:
        pos=arc((b[0],b[1]-83),(939,177),smooth(f,.28,.54))
        msg="调用点击工具"
    elif f<.77:
        pos=arc((937,166),(b[0],b[1]-82),smooth(f,.60,.76),55)
        msg="华东 42"
    else:
        pos=arc((b[0],b[1]-82),(a[0]+15,a[1]-72),smooth(f,.78,.94),25)
        msg="华东 42"
    capsule(d,*pos,msg,TEAL if f>.58 else BLUE)
    if .40<f<.66:
        pointer(d,*arc((1040,350),(971,291),smooth(f,.41,.56),30))
    if f>.94:
        txt(d,332,443,"ReAct  ·  推理与行动交替" if mode=="cycle" else "模型开始下一轮",30,BLUE)


def credential(d,t):
    sheet(d,792,195,t>.48 and t<.73)
    txt(d,972,128,"业务系统",34)
    cx,cy=arc((270,308),(503,285),smooth(t,.06,.37),40)
    d.rounded_rectangle((cx-158,cy-112,cx+158,cy+115),18,fill=INK)
    txt(d,cx,cy-73,"临时通行证",34,WHITE)
    txt(d,cx,cy-12,"只读 · 销售表",32,"#B3E4D2")
    txt(d,cx,cy+48,"到期 10:30",30,WHITE)
    if t>.34:
        p=arc((650,294),(799,290),smooth(t,.34,.49),30)
        capsule(d,*p,"读表",TEAL)
    if t>.60:
        hr="10:29" if t<.73 else "10:30"
        capsule(d,503,cy+157,hr,BLUE if t<.73 else ORANGE)
    if t>.73:
        p=arc((799,290),(666,328),smooth(t,.73,.86),26)
        capsule(d,*p,"已到期",ORANGE)


def gateway(d,t):
    sand(d,58,473,270,130)
    slab(d,108,309,159,73,13,BLUE,"#8EAEE8","#355CB2")
    txt(d,187,345,"T-017",34,WHITE)
    for xx in (553,677):
        slab(d,xx,192,27,202,20,TEAL,"#83BBAB","#286458")
    slab(d,553,180,151,24,20,TEAL,"#A9CEBE","#286458")
    txt(d,632,120,"认证网关",34)
    slab(d,720,333,93,57,15,"#B9C7D3","#DFE5EA","#8598A9")
    txt(d,768,435,"凭据",28)
    for xx,yy in ((1050,216),(1092,251),(994,280)):
        slab(d,xx,yy,79,94,22,"#9DB4C6","#CFDCE3","#7D96AC")
        for off in (21,42,65):
            d.line((xx+10,yy+off,xx+66,yy+off),fill="#5F7990",width=3)
    txt(d,1067,433,"业务系统",32)
    p=arc((267,330),(545,296),smooth(t,.045,.29),38)
    if t>.66:
        p=arc((545,296),(1005,303),smooth(t,.67,.81),18)
    if t>.83:
        p=arc((1005,303),(222,299),smooth(t,.84,.97),67)
    x,y=p
    d.rounded_rectangle((x-84,y-41,x+84,y+47),7,fill=WHITE,outline="#8297A8",width=3)
    d.line([(x-79,y-36),(x,y-3),(x+79,y-36)],fill="#9BB0C0",width=3)
    txt(d,x,y+22,"今日 90" if t>.83 else "销售查询",30)
    if .25<t<.72:
        txt(d,330,142,"身份  T-017",30,TEAL if t>.33 else INK)
        txt(d,330,188,"目标  销售服务",30,TEAL if t>.45 else INK)
    if .58<t<.83:
        d.ellipse((x+38,y-55,x+78,y-15),fill=TEAL)
        d.line([(x+46,y-36),(x+55,y-27),(x+71,y-44)],fill=WHITE,width=4)
    if t<.58:
        p=arc((763,333),(603,259),smooth(t,.48,.58),46)
    else:
        p=arc((603,259),(763,333),smooth(t,.59,.68),46)
    sx,sy=p
    d.ellipse((sx-10,sy-37,sx+10,sy-17),fill=ORANGE)
    d.rectangle((sx-7,sy-23,sx+7,sy-8),fill="#B8663D")
    d.rounded_rectangle((sx-22,sy-10,sx+22,sy),4,fill=INK)


def frame(key,u):
    im=Image.new("RGB",(1280,720),BG)
    d=ImageDraw.Draw(im)
    if key in ("cycle","outside","inside"):
        loop(d,u,key)
    else:
        {"headers":headers,"test":test,"pass":credential,"gateway":gateway}[key](d,u)
    return im
