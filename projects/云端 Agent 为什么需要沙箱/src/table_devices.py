"""Continuous device scenes. All locations are projected from one tabletop."""
from functools import lru_cache
from math import sin, cos, pi, radians

from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = "#E9EDF1"
INK = "#192E42"
BLUE = "#3867D5"
TEAL = "#117C72"
ORANGE = "#DD7848"


def ease(t, begin, end):
    q = max(0, min(1, (t - begin) / (end - begin)))
    return q*q*(3-2*q)


@lru_cache(None)
def font(size):
    return ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", size)


def label(d, xy, value, size, color=INK, anchor="lm"):
    d.text(xy, value, font=font(size), fill=color, anchor=anchor)


def roundbox(d, box, r, color, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=color, outline=outline, width=width)


@lru_cache(None)
def background():
    image = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(image)
    for y in range(720):
        q = max(0, (y-270)/450)
        d.line((0,y,1280,y), fill=(233-int(9*q),237-int(9*q),241-int(8*q)))
    return image


def project_patch(image, patch, origin, ex, ey):
    # Screen, keyboard and lid graphics share their respective parent plane.
    ax, ay = ex
    bx, by = ey
    det = ax*by-ay*bx
    if abs(det) < .003:
        return
    w,h = patch.size
    corners = [(origin[0]+ax*i+bx*j,origin[1]+ay*i+by*j)
               for i,j in [(0,0),(w,0),(w,h),(0,h)]]
    x0 = max(0,int(min(x for x,y in corners))-2)
    y0 = max(0,int(min(y for x,y in corners))-2)
    x1 = min(1280,int(max(x for x,y in corners))+3)
    y1 = min(720,int(max(y for x,y in corners))+3)
    if x1<=x0 or y1<=y0:
        return
    dx,dy=x0-origin[0],y0-origin[1]
    coeff=(by/det,-bx/det,(by*dx-bx*dy)/det,-ay/det,ax/det,(ax*dy-ay*dx)/det)
    tile=patch.transform((x1-x0,y1-y0),Image.Transform.AFFINE,coeff,Image.Resampling.BILINEAR)
    image.paste(tile,(x0,y0),tile)


@lru_cache(None)
def keyboard():
    im=Image.new("RGBA",(540,300))
    d=ImageDraw.Draw(im)
    roundbox(d,(0,0,539,299),16,"#B5C4D1","#F9FDFF",3)
    roundbox(d,(33,25,506,174),11,"#8E9FAA")
    for row in range(5):
        count = 14 if row < 4 else 7
        for col in range(count):
            x=39+col*33 if row<4 else [39,79,119,159,342,392,448][col]
            w=27 if row<4 else [33,33,33,175,43,48,44][col]
            y=30+row*28
            roundbox(d,(x,y,x+w,y+22),4,"#304458")
            d.line((x+6,y+6,x+11,y+6),fill="#AEBCC9",width=2)
    roundbox(d,(164,191,371,280),9,"#C3D1DA","#97A9B8",2)
    return im


@lru_cache(None)
def lid_back():
    im=Image.new("RGBA",(540,300))
    d=ImageDraw.Draw(im)
    roundbox(d,(1,1,538,298),15,"#B9CAD9","#E8F2F6",4)
    for i in range(8,291):
        f=i/300
        d.line((12,i,528,i),fill=(201-int(27*f),215-int(22*f),226-int(17*f)))
    d.polygon([(256,148),(271,139),(286,147),(271,156)],fill="#8399AC")
    return im


def chart(d,x,y,w,h,p,selected=False):
    vals=[42/45,31/45,17/45]
    for j in range(3):
        yy=y+h*j/2
        d.line((x,yy,x+w,yy),fill="#DCE5EB",width=2)
    for i,v in enumerate(vals):
        step=w/len(vals)
        value=v*p if not selected or i==0 else 0
        height=max(2,h*value)
        roundbox(d,(x+i*step+3,y+h-height,x+(i+.73)*step,y+h),4,
                 TEAL if i==0 else "#8CA9DB")


@lru_cache(maxsize=240)
def screen(mode,progress,selected):
    im=Image.new("RGBA",(540,300))
    d=ImageDraw.Draw(im)
    roundbox(d,(0,0,539,299),14,INK,"#748CA0",4)
    roundbox(d,(10,10,529,287),7,"#F8FBFC")
    d.rectangle((10,20,529,52),fill="#DFE8EE")
    for i,c in enumerate((ORANGE,"#D1B777",TEAL)):
        d.ellipse((24+i*14,28,31+i*14,35),fill=c)
    label(d,(475,33),"017",19,INK,"rm")
    title={"table":"销售表","code":"生成网页","chart":"销售看板"}[mode]
    label(d,(32,83),title,35)
    if mode=="table":
        for row in range(4):
            y=110+row*39
            d.line((33,y+36,505,y+36),fill="#CBD8E2",width=2)
            for x,s in zip((38,212,383),[("地区","月份","销量"),("华东","06","42"),("华南","06","31"),("华北","06","17")][row]):
                label(d,(x,y+12),s,24,TEAL if row==0 else INK)
    elif mode=="code":
        for row,length in enumerate((310,200,365,270,180)):
            x=38+(row%3)*22
            y=126+row*26
            amount=max(0,min(1,progress/20*5-row))
            if amount:
                roundbox(d,(x,y,x+max(3,length*amount),y+9),4,BLUE if row%2 else TEAL)
    else:
        label(d,(498,84),"华东" if selected else "全国",27,TEAL,"rm")
        chart(d,37,124,461,131,progress/20,selected)
    return im


@lru_cache(maxsize=48)
def shadow(w,h):
    im=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(im)
    d.ellipse((16,15,w-17,h-16),fill=(39,64,83,43))
    return im.filter(ImageFilter.GaussianBlur(12))


def laptop(image,x,y,s,angle,mode="chart",p=1,selected=False):
    sh=shadow(600,105).resize((int(600*s),int(105*s)))
    image.paste(sh,(int(x-48*s),int(y+61*s)),sh)
    ex=(s,.054*s)
    deck=(-.26*s,.365*s)
    d=ImageDraw.Draw(image)
    d.polygon([(x,y),(x+540*s,y+29*s),(x+462*s,y+146*s),
               (x-78*s,y+117*s),(x-78*s,y+109*s)],fill="#8198AB")
    project_patch(image,keyboard(),(x,y),ex,deck)
    a=radians(angle)
    top=(x-78*s*cos(a)+8*s*sin(a), y+109*s*cos(a)-256*s*sin(a)-4*s)
    down=((x-top[0])/300,(y-top[1])/300)
    panel=screen(mode,round(max(0,min(1,p))*20),selected) if down[1]>.01 else lid_back()
    project_patch(image,panel,top,ex,down)


def ticket(d,x,y,s=1):
    w,h=164*s,67*s
    roundbox(d,(x,y+4,x+w,y+h+4),9*s,"#ABB8C2")
    roundbox(d,(x,y,x+w,y+h),9*s,"#FFF9E8","#CFB98C",2)
    d.rectangle((x+10*s,y+10*s,x+16*s,y+h-10*s),fill=ORANGE)
    label(d,(x+28*s,y+h*.50),"T-017",int(34*s),INK)


def phone(image,x,y,s,stage,touch=0):
    d=ImageDraw.Draw(image)
    def box(x1,y1,x2,y2):
        return (x+x1*s,y+y1*s,x+x2*s,y+y2*s)
    sh=shadow(240,80).resize((int(240*s),int(80*s)))
    image.paste(sh,(int(x-17*s),int(y+266*s)),sh)
    roundbox(d,box(4,4,204,319),25*s,"#8496A6")
    roundbox(d,box(0,0,199,314),24*s,INK,"#A6BACB",3)
    roundbox(d,box(8,8,191,304),19*s,"#F7FBFC")
    roundbox(d,box(75,15,124,22),4*s,INK)
    label(d,(x+19*s,y+59*s),"销售看板" if stage=="done" else "WorkBuddy",int(28*s),INK)
    if stage=="done":
        label(d,(x+19*s,y+110*s),"华东 42" if touch>.5 else "全国 90",int(32*s),TEAL)
        chart(d,x+18*s,y+144*s,164*s,96*s,1,touch>.5)
    else:
        roundbox(d,box(15,96,184,188),12*s,"#E1ECEC")
        label(d,(x+25*s,y+123*s),"销售表",int(30*s),TEAL)
        for row in range(2):
            d.line(box(26,155+row*13,153-row*18,155+row*13),fill="#8EADAA",width=2)
        roundbox(d,box(23,224,176,271),16*s,TEAL if touch<.5 else BLUE)
        label(d,(x+100*s,y+248*s),"发送" if touch<.5 else "已发送",int(30*s),"white","mm")
    roundbox(d,box(71,288,129,292),2*s,"#93A5B3")


def server(d,x,y,u):
    for i in range(3):
        yy=y+i*30
        d.polygon([(x,yy),(x+168,yy+7),(x+194,yy-8),(x+25,yy-16)],fill="#C1D7E0")
        d.polygon([(x,yy),(x+168,yy+7),(x+168,yy+30),(x,yy+20)],fill="#547387")
        d.polygon([(x+168,yy+7),(x+194,yy-8),(x+194,yy+13),(x+168,yy+30)],fill="#365469")
        for j in range(4):
            d.ellipse((x+12+j*12,yy+7,x+17+j*12,yy+12),
                      fill="#BBEEE3" if (i+j+int(u*14))%3 else "#5EA79F")
    label(d,(x+85,y+120),"云端",31,INK,"mm")


def frame(key,u):
    u=max(0,min(1,u))
    im=background().copy()
    d=ImageDraw.Draw(im)
    if key=="intro":
        k=ease(u,.02,.7)
        mode="table" if u<.32 else "code" if u<.65 else "chart"
        p=ease(u,.33,.62) if mode=="code" else ease(u,.65,.83)
        laptop(im,360-30*k,370+8*k,1.04+.10*k,103,mode,p,u>.88)
        if u>.73:
            q=ease(u,.73,.89)
            ticket(d,800+32*q,412-28*q,.96)
    elif key=="send":
        k=ease(u,.02,.31)
        phone(im,141-17*k,128-12*k,1.14+.08*k,"send",ease(u,.23,.32))
        laptop(im,640,368,.99,103*(1-ease(u,.67,.97)),"table")
        if u>.26:
            q=ease(u,.26,.66)
            ticket(d,292+410*q,354-105*sin(pi*q)-39*q,.94)
    elif key=="local":
        k=ease(u,.12,.52)
        laptop(im,422-47*k,362+11*k,1.03+.08*k,104*(1-ease(u,.50,.84)),
               "code",min(.7,ease(u,.12,.51)))
        ticket(d,183,273,.99)
        if u>.83:
            label(d,(187,370),"本地已停",32,ORANGE)
    elif key=="cloud":
        k=ease(u,.02,.31)
        laptop(im,106,387,.70,104*(1-ease(u,.39,.52)),"table")
        server(d,911,350,u)
        if .03<u<.52:
            end=430+460*k
            d.line((430,321,end,321), fill=BLUE,width=5)
            d.polygon([(end,321),(end-15,313),(end-15,329)],fill=BLUE)
        x=401+513*k
        ticket(d,x,255-37*sin(pi*k),.98)
        if u>.52:
            q=ease(u,.52,.57)
            y=115-15*q
            roundbox(d,(656,y,1177,y+125),18,"#F9FCFC","#BBCBD4",2)
            second=u>=.76
            label(d,(679,y+33),"复测华东" if second else "检查华东",32,INK)
            progress=ease(u,.77,.95) if second else ease(u,.54,.70)
            chart(d,680,y+68,246,38,progress,second)
            if progress>.78:
                label(d,(951,y+78),"华东" if second else "仍是全国",30,TEAL if second else ORANGE)
    elif key=="finish":
        k=ease(u,.23,.76)
        laptop(im,153-51*k,376,.80-.08*k,0)
        phone(im,758-136*k,165-68*k,.98+.34*k,"done",ease(u,.62,.86))
        q=ease(u,.06,.39)
        ticket(d,426+190*q-146*k,273-31*sin(pi*q)-58*k,.89)
    else:
        raise ValueError(key)
    return im
