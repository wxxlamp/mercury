"""Tabletop sandbox scenes. t is normalized shot time."""
from functools import lru_cache
from math import sin, pi
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

INK = '#283833'
GREEN = '#24765b'
BRASS = '#d9ae67'


@lru_cache(None)
def font(n):
    return ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', n)


def label(d, x, y, s, n=20, color=INK):
    d.text((x,y), str(s), font=font(n), fill=color, anchor='lt')


def ramp(t,a,b):
    v=min(1,max(0,(t-a)/(b-a)))
    return v*v*(3-2*v)


def at(a,b,v):
    return round(a+(b-a)*v)


@lru_cache(None)
def desk():
    im=Image.new('RGB',(960,540))
    d=ImageDraw.Draw(im)
    for y in range(540):
        h=y/540
        d.line((0,y,959,y),fill=(int(232-21*h),int(232-21*h),int(218-21*h)))
    r=random.Random(27)
    for _ in range(8000):
        x,y=r.randrange(960),r.randrange(540)
        c=im.getpixel((x,y))
        d.point((x,y),fill=tuple(q+r.choice((-4,3)) for q in c))
    return im


def shadow(im, poly, blur=10):
    layer=Image.new('RGBA',im.size)
    ImageDraw.Draw(layer).polygon(poly,fill=(40,33,20,75))
    im.paste(layer.filter(ImageFilter.GaussianBlur(blur)),(0,0),layer.filter(ImageFilter.GaussianBlur(blur)))


@lru_cache(maxsize=24)
def box(name,w):
    im=Image.new('RGBA',(450,235))
    d=ImageDraw.Draw(im)
    outer=[(60,15),(424,15),(381,176),(13,176)]
    inner=[(69,27),(407,27),(369,161),(30,161)]
    d.polygon([(13,176),(381,176),(381,200),(13,200)],fill='#ae7846')
    d.polygon([(381,176),(424,15),(424,40),(381,200)],fill='#815832')
    d.polygon(outer,fill='#e4b77a',outline='#a77745',width=2)
    d.polygon(inner,fill='#aa804e')
    d.polygon([(70,40),(402,40),(369,161),(37,161)],fill='#e7d3a2')
    r=random.Random(88)
    for _ in range(2200):
        y=r.randrange(42,160)
        x=r.randrange(round(70-(y-40)*.27),round(401-(y-40)*.27))
        d.point((x,y),fill=r.choice(('#d1b786','#f5e7c6','#d8c190','#c7b082')))
    for y in (18,21,166,171,182,189,195):
        x=65 if y<25 else 22
        for _ in range(9):
            start=r.randint(x,340)
            d.line([(start,y),(start+12,y+1),(min(start+44,372),y)],fill='#c4935f')
    for x,y in outer:
        d.ellipse((x-1,y-1,x+2,y+2),fill='#69523a')
    d.rounded_rectangle((105,174,285,199),radius=3,fill='#364940',outline='#e4bf78')
    label(d,122,178,name,17,'#fff1cf')
    return im.resize((w,round(235*w/450)),Image.Resampling.LANCZOS)


def tray(im,x,y,w,name):
    b=box(name,w)
    h=b.height
    shadow(im,[(x+w*.12,y+h*.38),(x+w*.94,y+h*.35),(x+w*.85,y+h*.91),(x+w*.04,y+h*.92)],max(3,w//55))
    im.paste(b,(round(x),round(y)),b)


def card(im,x,y,filename,value,accent=GREEN,w=159):
    x,y=round(x),round(y)
    h=87
    d=ImageDraw.Draw(im)
    pts=[(x,y),(x+w-18,y),(x+w,y+18),(x+w,y+h),(x,y+h)]
    shadow(im,[(a+4,b+6) for a,b in pts],4)
    d.polygon(pts,fill='#fffaf0',outline='#a49c85',width=1)
    d.polygon([(x+w-18,y),(x+w-18,y+18),(x+w,y+18)],fill='#d7c8ae')
    d.rectangle((x,y,x+5,y+h),fill=accent)
    label(d,x+14,y+13,filename,16)
    d.line((x+14,y+40,x+w-14,y+40),fill='#dbd4c0')
    label(d,x+14,y+51,value,21,accent)


def heading(d,small,title):
    label(d,46,31,small,16,'#507266')
    label(d,43,64,title,36)


def isolation(im,t,p):
    d=ImageDraw.Draw(im)
    heading(d,'工作目录  /  隔离','两个任务，各自保存 销售看板.html')
    for i,x in enumerate((34,493)):
        tray(im,x,236,425,'任务 '+('A','B')[i])
        v=ramp(t,.08+i*.10,.44+i*.10)
        change=ramp(t,.57,.75)
        xx=x+132
        yy=at(154,246,v)-round(11*sin(pi*change))*(1-i)
        s=(('华东  '+str(p.get('east',42))) if change>.45 else '全国  '+str(p.get('all',90))) if i==0 else '全国  '+str(p.get('b',73))
        card(im,xx,yy,'销售看板.html',s,(GREEN,'#78597b')[i])
    if t>.75:
        label(d,156,443,'A 已保存',19,GREEN)
        label(d,618,443,'B 保留原值',19,'#765875')


def tool(im,x,y,blocked=False):
    d=ImageDraw.Draw(im)
    x,y=round(x),round(y)
    d.line((x,y,x+22,y-32),fill='#34453d',width=12)
    d.line((x+4,y-8,x+22,y-32),fill='#b5c0b6',width=5)
    d.rounded_rectangle((x+12,y-62,x+110,y-26),12,fill='#34473e')
    label(d,x+24,y-52,'写入工具',17,'#fff5df')
    d.ellipse((x-6,y-6,x+6,y+6),fill='#a24332' if blocked else '#52a37d')


def permission(im,t):
    d=ImageDraw.Draw(im)
    heading(d,'文件权限  /  任务 A','同一个工具，写入两个位置')
    tray(im,49,204,524,'任务 A 的沙箱')
    card(im,205,234,'文件 A','华东  42' if t>.25 else '全国  90')
    card(im,696,255,'文件 B','全国  73','#805f79')
    label(d,710,370,'沙箱外',21)
    v=ramp(t,.40,.69)
    x=at(at(273,326,ramp(t,.14,.26)),518,v)
    y=at(at(239,294,ramp(t,.04,.15)),296,v)-round(44*sin(pi*v))
    tool(im,x,y,v>.95)
    if t>.69:
        d.ellipse((x-10,y-10,x+10,y+10),outline='#a24332',width=2)
        label(d,536,333,'拒绝写入',22,'#943d30')
    elif t>.25:
        label(d,279,162,'允许写入',20,GREEN)


def folder(im,x,y,opened=0):
    d=ImageDraw.Draw(im)
    x,y=round(x),round(y)
    def pts(p):
        return [(x+a,y+b) for a,b in p]
    shadow(im,pts([(4,89),(118,67),(245,120),(222,145),(20,147)]))
    d.polygon(pts([(0,12),(46,0),(83,0),(99,16),(224,16),(224,125),(0,125)]),fill='#a17734',outline='#84632d')
    for i in range(3):
        dy=i*5
        d.polygon(pts([(10,26+dy),(197,21+dy),(216,42+dy),(216,114),(10,117)]),fill=('#d9d8c4','#f8f4df','#fff9e7')[i],outline='#afa78a')
    dy=round(29*opened)
    d.polygon(pts([(0,123),(-9,46+dy),(209,46+dy),(224,123)]),fill='#dfb45d',outline='#9b7734',width=2)
    label(d,x+19,y+62+dy,'持久目录',27,'#463a25')


def storage(im,t,opened=0,check=False):
    d=ImageDraw.Draw(im)
    heading(d,'任务恢复  /  检查点' if check else '任务恢复  /  持久目录','打开目录，从上次的进度继续' if check else '换一个沙箱，接回同一份文件')
    out=ramp(t,.16,.42)
    incoming=ramp(t,.43,.72)
    if out<1:
        tray(im,59-565*out,237-40*out,415,'旧沙箱  01')
    if incoming>0:
        tray(im,59-565*(1-incoming),237+40*(1-incoming),415,'新沙箱  02')
    folder(im,619,245,opened)
    q=1-ramp(t,.10,.27) if t<.43 else ramp(t,.70,.90)
    # Retractable cable emerges from the directory's physical left socket.
    d.line((618,347,579,347),fill='#596259',width=9)
    xx=at(575,429,q)
    d.line((579,347,xx,347),fill='#48584d',width=7)
    d.rounded_rectangle((xx-12,340,xx+4,354),3,fill='#9e875c')
    if t>.89:
        label(d,438,374,'已挂载',18,GREEN)
        v=ramp(t,.89,.96)
        card(im,171,at(317,249,v),'销售看板.html','昨天 · 华东 42',w=180)


def cursor(d,x,y,click=False):
    x,y=round(x),round(y)
    if click:
        d.ellipse((x-16,y-16,x+16,y+16),outline=GREEN,width=3)
    d.polygon([(x,y),(x+5,y+25),(x+11,y+17),(x+19,y+14)],fill='#25392e',outline='white',width=2)


def checkpoint(im,t):
    d=ImageDraw.Draw(im)
    storage(im,1,ramp(t,.17,.29),True)
    if t<.25:
        v=ramp(t,0,.18)
        cursor(d,at(879,737,v),at(411,327,v),.16<t<.23)
        return
    x,y=269,146
    shadow(im,[(x+5,y+10),(844,y+10),(844,435),(x+5,435)])
    d.rounded_rectangle((x,y,842,424),14,fill='#fffbef',outline='#a79c82',width=2)
    label(d,x+23,y+20,'持久目录   /   销售看板',23)
    d.line((x+20,y+61,819,y+61),fill='#c6beaa')
    for i,s in enumerate(('sales.csv','销售看板.html','checkpoint.json')):
        yy=222+i*45
        if i==2 and t>.47:
            d.rounded_rectangle((284,yy-6,506,yy+29),6,fill='#e0e9d7')
        label(d,298,yy,s,19)
    if t>.47:
        d.line((517,216,517,402),fill='#cbc5b3')
        label(d,541,222,'checkpoint.json',21)
        label(d,541,265,'✓  华东筛选已测',21,GREEN)
        label(d,541,302,'○  华南筛选待测',21,'#82623a')
        d.rounded_rectangle((540,351,746,390),7,fill=GREEN)
        label(d,559,360,'正在测试华南…' if t>.84 else '继续运行',19,'#fff9e6')
    v=ramp(t,.26,.46)
    u=ramp(t,.64,.84)
    cursor(d,at(at(735,465,v),677,u),at(at(326,326,v),379,u),.44<t<.5 or .82<t<.88)


def pool(im,t):
    d=ImageDraw.Draw(im)
    heading(d,'启动耗时  /  同时接单','现建一个，还是取一个就绪的？')
    d.line((457,140,457,460),fill='#abb4a7',width=2)
    label(d,57,150,'冷启动',26)
    label(d,490,150,'预热池',26)
    tray(im,72,222,311,'新建沙箱')
    d.rounded_rectangle((65,401,389,420),9,fill='#bcc1af')
    p=.07+.54*ramp(t,0,1)
    d.rounded_rectangle((65,401,65+int(324*p),420),9,fill='#a27e53')
    label(d,67,442,'正在准备运行环境',19)
    d.polygon([(505,279),(559,197),(919,197),(889,282),(889,312),(505,312)],fill='#676f63',outline='#485448')
    d.polygon([(505,279),(547,196),(928,196),(890,279)],fill='#8e9685',outline='#526054',width=2)
    for x in (527,651,775):
        d.polygon([(x,266),(x+25,209),(x+132,209),(x+108,266)],fill='#435044',outline='#c3c3a7')
    for i,x in enumerate((536,660,784)):
        if i!=1:
            tray(im,x,205,123,'就绪')
    d.ellipse((617,397,855,449),fill='#b5baa6',outline='#798774',width=2)
    label(d,651,454,'任务位  ·  正在测试华南' if t>.79 else '任务位',19)
    v=ramp(t,.27,.71)
    x=at(660,668,v)
    y=at(205,356,v)-round(53*sin(pi*v))
    tray(im,x,y,at(123,174,v),'就绪' if v<.95 else '运行中')
    grip=ramp(t,.09,.24)*(1-ramp(t,.74,.9))
    cy=y-22-at(38,0,grip)
    cx=x+at(60,85,v)
    d.line((cx,180,cx,cy),fill='#818a78',width=7)
    d.rounded_rectangle((cx-21,cy-6,cx+21,cy+7),3,fill='#425049')
    spread=at(42,34,grip)
    for sign in (-1,1):
        d.line([(cx+sign*16,cy+4),(cx+sign*spread,cy+17),(cx+sign*(spread-3),cy+34)],fill='#4b5950',width=5)
    if v>.8:
        label(d,653,285,'空槽',15,'#ffebc2')
    if t>.79:
        d.rounded_rectangle((694,373,813,407),5,fill='#fff8df',outline='#847753')
        label(d,701,381,'华南筛选',18,GREEN)


def scene(k,t,proof):
    im=desk().copy()
    if k==5:
        isolation(im,t,proof or {})
    elif k==6:
        permission(im,t)
    elif k==8:
        storage(im,t)
    elif k==9:
        checkpoint(im,t)
    elif k==11:
        pool(im,t)
    else:
        raise ValueError(k)
    return im
