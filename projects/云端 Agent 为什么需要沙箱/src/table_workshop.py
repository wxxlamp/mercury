"""Editable virtual tabletop for the sandbox chapters of the T-017 film."""
from functools import lru_cache
from math import sin, pi
import random
from PIL import Image, ImageDraw, ImageFont

BG = '#E9EDF1'
INK = '#192E42'
BLUE = '#3867D5'
TEAL = '#117C72'
ORANGE = '#DD7848'
WOOD = '#D6A873'
WHITE = '#FFFDF6'
MUTED = '#536A78'
LINE = '#ADB9C2'


@lru_cache(None)
def font(n):
    return ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)


def txt(d,x,y,s,n=30,c=INK):
    d.text((round(x),round(y)),s,fill=c,font=font(n),anchor='lt')


def ease(u,a,b):
    v=max(0,min(1,(u-a)/(b-a)))
    return v*v*(3-2*v)


def lerp(x,y,v):
    return round(x+(y-x)*v)


def rounded(d,rect,fill,r=12,outline=None,width=2):
    d.rounded_rectangle(tuple(round(a) for a in rect),radius=r,fill=fill,outline=outline,width=width)


@lru_cache(None)
def background():
    im=Image.new('RGB',(1280,720),BG)
    d=ImageDraw.Draw(im)
    for x in range(40,1280,36):
        for y in range(62,576,36):
            d.point((x,y),fill='#BCC9D0')
    return im


@lru_cache(maxsize=32)
def basin(w):
    h=round(w*.54)
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    def poly(p,c):
        d.polygon([(int(x*w),int(y*h)) for x,y in p],fill=c)
    poly([(.09,.22),(.985,.22),(.90,.96),(.03,.96)],'#bec8cd')
    poly([(.105,.08),(.97,.08),(.875,.76),(.01,.76)],WOOD)
    poly([(.01,.76),(.875,.76),(.875,.89),(.01,.89)],'#B38558')
    poly([(.875,.76),(.97,.08),(.97,.22),(.875,.89)],'#966E4C')
    poly([(.129,.145),(.932,.145),(.848,.70),(.049,.70)],'#B79064')
    poly([(.13,.21),(.923,.21),(.848,.70),(.061,.70)],'#EFDBB6')
    r=random.Random(54)
    for _ in range(int(2*w)):
        yy=r.uniform(.215,.69)
        xx=r.uniform(.13-(yy-.21)*.14,.92-(yy-.21)*.15)
        d.point((int(xx*w),int(yy*h)),fill=r.choice(('#DDC49E','#F7E7CE','#D3B88D')))
    for yy in (.79,.85):
        for _ in range(8):
            xx=r.uniform(.04,.74)
            d.line((int(xx*w),int(yy*h),int((xx+.055)*w),int(yy*h)+1),fill='#C69968')
    return im


def tray(im,x,y,w,name=None):
    im.paste(basin(w),(round(x),round(y)),basin(w))
    if name:
        d=ImageDraw.Draw(im)
        xx=x+w*.19
        yy=y+w*.408
        ww=max(162,font(28).getlength(name)+26)
        rounded(d,(xx,yy-3,xx+ww,yy+34),INK,5)
        txt(d,xx+12,yy+1,name,28,WHITE)


def ticket(d,x,y,ident='T-017',c=BLUE):
    rounded(d,(x,y,x+141,y+49),WHITE,6,LINE)
    d.rectangle((x,y+1,x+8,y+46),fill=c)
    txt(d,x+20,y+10,ident,29,c)


def sheet(d,x,y,owner,value,w=257,h=145):
    x,y=round(x),round(y)
    ac=BLUE if owner=='A' else TEAL
    d.polygon([(x+5,y+6),(x+w-14,y+6),(x+w+5,y+26),(x+w+5,y+h+7),(x+5,y+h+7)],fill='#ADBAC0')
    d.polygon([(x,y),(x+w-22,y),(x+w,y+21),(x+w,y+h),(x,y+h)],fill=WHITE,outline=LINE,width=2)
    d.polygon([(x+w-22,y),(x+w-22,y+22),(x+w,y+22)],fill='#D9E1E4')
    d.rectangle((x,y,x+7,y+h),fill=ac)
    txt(d,x+18,y+16,'销售看板.html',28)
    txt(d,x+17,y+67,owner,30,ac)
    txt(d,x+65,y+59,str(value),54,ac)
    for i,rr in enumerate((.39,.72,.55)):
        ht=round(rr*(42 if value==90 else 28 if value==42 else 36))
        d.rectangle((x+w-75+i*17,y+h-22-ht,x+w-64+i*17,y+h-22),fill=ac)


def pointer(d,x,y,click=False):
    x,y=round(x),round(y)
    if click:
        d.ellipse((x-16,y-16,x+16,y+16),outline=ORANGE,width=4)
    d.polygon([(x,y),(x+8,y+33),(x+16,y+22),(x+29,y+18)],fill=INK,outline=WHITE,width=2)


def folder(d,x,y,w=330,opening=0,name='持久目录'):
    x,y=round(x),round(y)
    h=round(w*.55)
    d.polygon([(x+9,y+h+12),(x+w+17,y+h+12),(x+w+4,y+h-42),(x,y+h-36)],fill='#BAC5C9')
    d.polygon([(x,y+15),(x+24,y),(x+w*.31,y),(x+w*.39,y+16),(x+w,y+16),(x+w,y+h),(x,y+h)],fill='#AC8447')
    for i in range(3):
        yy=y+32+i*7
        d.polygon([(x+12,yy),(x+w-45,yy-6),(x+w-15,yy+16),(x+w-13,y+h-9),(x+12,y+h-9)],fill=WHITE,outline='#BCB9A8',width=2)
    top=y+round(h*.40+opening*16)
    d.polygon([(x-9,top),(x+w-16,top),(x+w,y+h),(x,y+h)],fill='#E6BC6D',outline='#A58145',width=2)
    txt(d,x+21,top+12,name,31)


def cable(d,q):
    x=lerp(753,560,q)
    d.line((791,400,738,400,x,400),fill=INK,width=11)
    rounded(d,(x-13,390,x+5,410),'#8F9EA6',3,INK)
    d.line((x-22,397,x-13,397),fill='#CC9B57',width=5)


def clash(im,u):
    d=ImageDraw.Draw(im)
    folder(d,481,315,338,name='共享目录')
    a=ease(u,.12,.40)
    b=ease(u,.43,.73)
    ax,ay=lerp(78,516,a),lerp(147,274,a)-round(52*sin(pi*a))
    bx,by=lerp(948,516,b),lerp(147,274,b)-round(58*sin(pi*b))
    ticket(d,91,79)
    ticket(d,1028,79,'T-018',TEAL)
    sheet(d,ax,ay,'A',90)
    sheet(d,bx,by,'B',73)
    if b>.90:
        p=ease(u,.77,.91)
        pointer(d,lerp(896,731,p),lerp(504,376,p),.88<u<.94)
    if u>.91:
        txt(d,797,466,'读回 73',34,TEAL)


def isolate(im,u):
    d=ImageDraw.Draw(im)
    for i in (0,1):
        x=(56,657)[i]
        tray(im,x,242,563,('工作目录 A','工作目录 B')[i])
        t=ease(u,.04+i*.10,.35+i*.10)
        xx=x+lerp(24,137,t)
        yy=lerp(98,254,t)-round(35*sin(t*pi))
        mod=ease(u,.64,.79)
        value=73 if i else (42 if mod>.51 else 90)
        ticket(d,x+18,100,('T-017','T-018')[i],(BLUE,TEAL)[i])
        sheet(d,xx,yy-(round(12*sin(pi*mod)) if not i else 0),('A','B')[i],value)
    if u>.48:
        t=ease(u,.48,.70)
        pointer(d,lerp(535,354,t),lerp(467,338,t),.68<u<.77)
    if u>.81:
        txt(d,189,525,'华东已更新',28,BLUE)
        txt(d,794,525,'保留 73',28,TEAL)


def app(d,x,y,w,h,name,color,kind):
    rounded(d,(x+5,y+7,x+w+5,y+h+7),'#A4B1B7',10)
    rounded(d,(x,y,x+w,y+h),WHITE,10,INK)
    rounded(d,(x+2,y+2,x+w-2,y+18),color,7)
    d.rectangle((x+2,y+12,x+w-2,y+18),fill=color)
    txt(d,x+15,y+34,name,29)
    if kind=='web':
        for j,ht in enumerate((15,26,19)):
            d.rectangle((x+18+j*26,y+h-12-ht,x+34+j*26,y+h-12),fill=color)
    elif kind=='code':
        txt(d,x+15,y+h-43,'>_',28,color)


def boundary(im,u):
    d=ImageDraw.Draw(im)
    tray(im,75,133,850,'任务 A 的沙箱')
    ticket(d,101,85)
    v=ease(u,.06,.30)
    app(d,226,lerp(49,221,v),216,133,'浏览器',BLUE,'web')
    v=ease(u,.20,.43)
    app(d,468,lerp(38,221,v),216,133,'运行代码',TEAL,'code')
    # A bounded bank physically accepts three memory bars. The fourth hits the cap.
    start=ease(u,.37,.52)
    y=lerp(510,391,start)
    if start>0:
        rounded(d,(213,y,686,y+49),INK,8)
        txt(d,225,y+10,'内存',28,WHITE)
        for j in range(3):
            f=ease(u,.45+.075*j,.55+.075*j)
            if f:
                xx=lerp(661,331+j*101,f)
                rounded(d,(xx,y+8,xx+77,y+40),'#79B9A2',4)
        d.line((647,y+5,647,y+45),fill=ORANGE,width=6)
    if u>.52:
        p=ease(u,.52,.73)
        xx=lerp(1224,940,p)
        rounded(d,(xx,139,xx+233,232),WHITE,13,LINE)
        txt(d,xx+20,168,'授权服务',31,TEAL)
        d.line((817,253,880,253,932,195),fill=TEAL,width=6)
        pos=ease(u,.72,.88)
        d.ellipse((lerp(821,928,pos)-8,lerp(252,196,pos)-8,lerp(821,928,pos)+8,lerp(252,196,pos)+8),fill=TEAL)
    if u>.77:
        rounded(d,(937,323,1173,413),WHITE,13,LINE)
        txt(d,958,353,'其他服务',31,MUTED)
        t=ease(u,.78,.94)
        d.line((817,348,lerp(817,886,t),348),fill=ORANGE,width=6)
        d.line((888,324,888,373),fill=ORANGE,width=8)


def deny(im,u):
    d=ImageDraw.Draw(im)
    tray(im,61,180,752,'已授权项目 A')
    ticket(d,91,67)
    sheet(d,264,217,'A',42 if u>.29 else 90)
    sheet(d,927,262,'B',73)
    txt(d,937,438,'客户目录 B',30,MUTED)
    down=ease(u,.09,.23)
    write=ease(u,.23,.35)
    travel=ease(u,.44,.73)
    bounce=sin(pi*ease(u,.73,.85))
    x=lerp(lerp(355,419,write),758,travel)-round(18*bounce)
    y=lerp(lerp(154,308,down),310,travel)-round(54*sin(pi*travel))
    d.polygon([(x,y),(x+10,y-25),(x+25,y-15)],fill='#A59070')
    d.line((x+16,y-20,x+77,y-86),fill=INK,width=21)
    d.line((x+20,y-25,x+78,y-86),fill=BLUE,width=10)
    if .34<u<.52:
        txt(d,284,390,'已写入 42',29,TEAL)
    if u>.72:
        for off in (-20,0,20):
            d.line((755,310+off*.28,774+abs(off)*.3,310+off),fill=ORANGE,width=4)
        txt(d,770,375,'写入被拒',30,ORANGE)


def recovery(im,u,continued=False):
    d=ImageDraw.Draw(im)
    ticket(d,81,76)
    old=ease(u,.14,.40)
    new=ease(u,.46,.68)
    if old<1:
        x=lerp(61,-620,old)
        y=lerp(235,194,old)
        tray(im,x,y,565,'旧沙箱')
        sheet(d,x+137,y+4,'A',42)
    if new:
        x=lerp(-620,61,new)
        y=lerp(286,235,new)
        tray(im,x,y,565,'新沙箱')
    folder(d,788,263,340,1 if continued else 0)
    q=(1-ease(u,.04,.17)) if u<.4 else ease(u,.67,.81)
    cable(d,q)
    if u>.80:
        unfold=ease(u,.80,.94)
        x=lerp(847,199,unfold)
        y=lerp(294,239,unfold)-round(55*sin(pi*unfold))
        sheet(d,x,y,'A',42)
        if u>.94:
            txt(d,214,407,'昨天 · 华东',28,BLUE)


def persist(im,u):
    recovery(im,u)


def checkpoint(im,u):
    recovery(im,1,u>.17)
    d=ImageDraw.Draw(im)
    first=ease(u,.02,.19)
    if u<.22:
        pointer(d,lerp(1154,955,first),lerp(498,376,first),.17<u)
        return
    # Drawer expands from the physical directory, then reveals its saved file list.
    deploy=ease(u,.22,.37)
    x=lerp(809,269,deploy)
    y=lerp(279,119,deploy)
    w=lerp(285,762,deploy)
    h=lerp(164,381,deploy)
    rounded(d,(x+8,y+10,x+w+8,y+h+10),'#A6B3BC',15)
    rounded(d,(x,y,x+w,y+h),WHITE,15,INK)
    txt(d,x+24,y+17,'持久目录',32)
    d.line((x+20,y+66,x+w-20,y+66),fill=LINE,width=2)
    if deploy>.94:
        for j,name in enumerate(('销售表.csv','销售看板.html','checkpoint.json')):
            yy=y+97+j*76
            if j==2 and u>.54:
                rounded(d,(x+15,yy-11,x+310,yy+42),'#DCECE8',7)
            txt(d,x+29,yy,name,30)
        if u>.54:
            d.line((x+330,y+76,x+330,y+h-20),fill=LINE,width=2)
            txt(d,x+357,y+99,'网页已保存',31)
            d.line([(x+357,y+178),(x+365,y+185),(x+380,y+164)],fill=TEAL,width=4)
            txt(d,x+392,y+158,'华东已测',33,TEAL)
            txt(d,x+357,y+217,'华南待测' if u<.85 else '正在测试华南',33,BLUE)
            rounded(d,(x+353,y+276,x+625,y+337),TEAL,8)
            txt(d,x+378,y+291,'继续运行' if u<.85 else '华南筛选',30,WHITE)
        v=ease(u,.37,.55)
        q=ease(u,.65,.84)
        pointer(d,lerp(lerp(956,519,v),790,q),lerp(lerp(376,378,v),434,q),.53<u<.58 or .82<u<.87)
        if u>.86:
            pct=ease(u,.86,.97)
            d.rectangle((x+356,y+327,x+356+round(261*pct),y+333),fill='#9CCDAC')


def cold(im,u):
    d=ImageDraw.Draw(im)
    ticket(d,91,78)
    tray(im,62,222,651,'冷启动环境')
    sheet(d,884,242,'A',42)
    txt(d,888,419,'等待检查华南',30,MUTED)
    move=ease(u,.07,.28)
    x=lerp(109,245,move)
    y=lerp(112,263,move)
    app(d,x,y,253,145,'浏览器',BLUE,'')
    pct=.86*ease(u,.23,.91)
    rounded(d,(x+15,y+94,x+234,y+114),'#DCE3E6',6)
    if pct>.01:
        rounded(d,(x+15,y+94,x+15+max(12,round(219*pct)),y+114),BLUE,6)
    txt(d,298,452,'安装中',28,INK)
    # Individual dependency parcels descend into the running installer.
    if .30<u<.92:
        n=(u-.30)/.155
        j=min(int(n),3)
        t=ease(n-j,0,1)
        xx=lerp(741,490,t)
        yy=lerp(144,316,t)-round(43*sin(pi*t))
        d.polygon([(xx,yy),(xx+21,yy-10),(xx+45,yy),(xx+23,yy+12)],fill='#89A8E6')
        d.polygon([(xx,yy),(xx+23,yy+12),(xx+23,yy+38),(xx,yy+25)],fill=BLUE)
        d.polygon([(xx+23,yy+12),(xx+45,yy),(xx+45,yy+24),(xx+23,yy+38)],fill='#2C4998')


def pool(im,u):
    d=ImageDraw.Draw(im)
    ticket(d,80,62)
    txt(d,85,154,'冷启动',32)
    app(d,79,221,246,144,'浏览器',BLUE,'')
    rounded(d,(94,319,308,338),'#D6DEE3',6)
    rounded(d,(94,319,lerp(116,272,ease(u,0,.91)),338),BLUE,6)
    txt(d,88,398,'准备环境',29,MUTED)
    d.line((374,160,374,522),fill=LINE,width=2)
    txt(d,416,109,'预热池',33)
    d.polygon([(424,290),(494,183),(1210,183),(1151,291),(1151,331),(424,331)],fill='#758998')
    d.polygon([(424,290),(487,180),(1210,180),(1151,290)],fill='#A7B8C1',outline=MUTED,width=2)
    for j in range(3):
        x=453+j*233
        d.polygon([(x,277),(x+49,198),(x+245,198),(x+197,277)],fill=INK,outline='#CAD5DA',width=3)
    d.ellipse((681,451,1029,522),fill='#C6D2D6',outline='#95A9B1',width=3)
    txt(d,765,528,'任务位',28)
    take=ease(u,.12,.39)
    back=ease(u,.80,.97)
    yy=lerp(177,373,take)-round(63*sin(pi*take))
    xx=lerp(690,730,take)
    x=lerp(xx,690,back)
    y=lerp(yy,177,back)-round(61*sin(pi*back))
    for j in (0,2):
        tray(im,457+j*233,177,220)
    tray(im,x,y,lerp(220,269,take*(1-back)))
    if .39<u<.80:
        txt(d,685,296,'空槽',28,WHITE)
        if u<.68:
            rounded(d,(x+40,y+22,x+208,y+78),WHITE,6)
            txt(d,x+53,y+34,'检查华南',28,TEAL)
        else:
            rounded(d,(x+40,y+22,x+208,y+78),'#CBD5D9',6)
            txt(d,x+60,y+34,'已休眠',28,MUTED)
    grip=ease(u,.03,.13)*(1-ease(u,.41,.55))+ease(u,.71,.80)*(1-ease(u,.95,1))
    cx=x+122
    cy=y-16-lerp(45,0,grip)
    d.line((cx,68,cx,cy),fill=MUTED,width=8)
    rounded(d,(cx-29,cy-10,cx+29,cy+7),INK,4)
    for sign in (-1,1):
        dx=lerp(60,45,grip)
        d.line([(cx+sign*20,cy),(cx+sign*dx,cy+22),(cx+sign*(dx-9),cy+44)],fill=INK,width=7)


SCENES={'clash':clash,'isolate':isolate,'boundary':boundary,'deny':deny,
        'persist':persist,'checkpoint':checkpoint,'cold':cold,'pool':pool}


def frame(key,u):
    im=background().copy()
    u=max(0,min(1,u))
    SCENES[key](im,u)
    # Follow the overwrite, the resource limit, and the physical refusal.
    # The recovery cut uses matching camera positions at both ends.
    moves={'clash':(635,333,.14,.52,.90,1),
           'boundary':(632,327,.16,.39,.53,.75),
           'deny':(700,317,.39,.71,.91,1),
           'persist':(680,348,.10,.38,.53,.80),
           'checkpoint':(670,312,.35,.55,.89,1)}
    if key in moves:
        cx,cy,a,b,c,e=moves[key]
        amount=.14*ease(u,a,b)*(1-ease(u,c,e))
        if amount>.0005:
            ratio=1/(1+amount)
            left,top=cx*(1-ratio),cy*(1-ratio)
            detail=im.transform((1280,575),Image.Transform.AFFINE,
                                (ratio,0,left,0,ratio,top),Image.Resampling.BILINEAR)
            im.paste(detail,(0,0))
    return im
