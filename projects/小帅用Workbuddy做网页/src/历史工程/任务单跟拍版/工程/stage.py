"""Continuous illustrated scenery. The table, its return rail and all machines share coordinates."""
import sys
from functools import lru_cache
from pathlib import Path
from math import pi,sin,cos
import cv2
import numpy as np
from route import HERE,ORIGINAL
sys.path.insert(0,str(ORIGINAL))
from 画布 import Canvas
from 画件 import guy

I=(45,55,53);GR=(57,102,89);DARK=(34,65,63);MINT=(136,186,156);PALE=(201,219,191)
PAPER=(255,246,218);MILK=(245,236,210);OCH=(220,170,99);WOOD=(175,117,74);CORAL=(204,89,60)
GOLD=(251,180,59);BLUE=(103,140,152);STEEL=(153,164,155);COL=(242,239,220)
SCALE=1.5;X0=-450;Y0=-210;WIDTH=10350;HEIGHT=1190
def text(c,x,y,s,size=22,col=I,bold=False,left=False):c.txt(x,y,s,size,col,bold,left)
def box(c,x,y,w,h,fill,edge=I,r=6,pen=2):c.rect(x,y,w,h,r,fill,edge,pen)
def lerp(a,b,u):return tuple(int(x+(y-x)*u) for x,y in zip(a,b))
def slab(c,x,y,w,h,d,col,side=None):
    side=side or lerp(col,I,.32)
    c.poly([(x,y+h),(x+w,y+h),(x+w+d,y+h-d*.55),(x+w+d,y-d*.55),(x+d,y-d*.55),(x,y)],side,I,2)
    c.poly([(x,y),(x+d,y-d*.55),(x+w+d,y-d*.55),(x+w,y)],lerp(col,PAPER,.36),I,1.5)
    box(c,x,y,w,h,col,I,3)
def screw(c,x,y):
    c.oval(x,y,4,4,STEEL,I,1);c.line([(x-2,y+2),(x+2,y-2)],I,1)
def paper(c,x,y,w,h,fill=PAPER):
    c.poly([(x+4,y+5),(x+w+5,y+3),(x+w+2,y+h+7),(x+6,y+h+9)],(177,159,130),None)
    c.poly([(x,y),(x+w-12,y-2),(x+w,y+10),(x+w-2,y+h),(x+1,y+h+3)],fill,I,1.8)
    c.line([(x+w-12,y),(x+w-13,y+11),(x+w-1,y+10)],OCH,1)
def plate(c,x,y,label,size=21,color=PAPER):
    w=max(68,len(label)*size+28);box(c,x-w/2,y-17,w,35,color,I,4,1.6);text(c,x,y,label,size,I,True)
def spool(c,x,y,r,angle=0,col=STEEL):
    c.oval(x+4,y+3,r,r,lerp(col,I,.36),I,2);c.oval(x,y,r,r,col,I,2)
    c.oval(x,y,r*.68,r*.68,DARK,I,1)
    for i in range(5):
        a=angle+2*pi*i/5;c.line([(x+cos(a)*r*.2,y+sin(a)*r*.2),(x+cos(a)*r*.60,y+sin(a)*r*.60)],col,max(2,r*.18))
    c.oval(x,y,r*.18,r*.18,GOLD,I,1)
def leg(c,x,y,w=18,h=76):
    slab(c,x,y,w,h,7,WOOD)
def monitor(c,x,y,w,h):
    slab(c,x,y,w,h,11,DARK)
    box(c,x+11,y+12,w-22,h-26,(243,239,216),I,5,1.4)
    c.oval(x+w/2,y+6,2.5,2.5,STEEL)
    slab(c,x+w*.42,y+h,25,21,5,STEEL)
    slab(c,x+w*.28,y+h+20,w*.40,7,7,STEEL)
def sales(c,x,y,w,h,final=False):
    box(c,x,y,w,h,PAPER,None,3);text(c,x+17,y+23,'三月销售额' if final else 'Workbuddy',24,DARK,True,True)
    c.line([(x+15,y+44),(x+w-16,y+44)],(163,174,154),1.3)
    if final:
        text(c,x+17,y+70,'15,000',32,GR,True,True)
        for j,hh in enumerate((32,52,42)):
            box(c,x+w*.53+j*27,y+h-22-hh,17,hh,[MINT,BLUE,GOLD][j],None,2)
        text(c,x+17,y+h-25,'一月   二月   三月',13,GR,True,True)
    else:
        text(c,x+16,y+67,'销售表 → 交互网页',19,I,True,True)
        for j in range(3):
            c.line([(x+18,y+90+j*13),(x+95+j*19,y+90+j*13)],(153,167,151),2)
        box(c,x+w-69,y+h-43,53,26,GOLD,I,5,1);text(c,x+w-43,y+h-29,'发送',13,I,True)
def notebook(c,x,y):
    paper(c,x,y,158,137)
    text(c,x+14,y+21,'销售表',20,GR,True,True)
    for i,(m,v) in enumerate([('一月','12,000'),('二月','18,000'),('三月','15,000')]):
        yy=y+49+i*29
        if i==2:box(c,x+5,yy-12,145,23,(252,218,134),None,2)
        text(c,x+12,yy,m,15,I,False,True);text(c,x+75,yy,v,16,I,i==2,True)
def desk(c,mid,final):
    # Deep window recess, sunbeam, table feet, mug, lamp and a real hinge line.
    x=mid-450
    box(c,x,-30,330,270,(152,118,85),I,12)
    box(c,x+12,-19,305,243,(177,209,204),I,5)
    c.oval(x+218,55,33,33,(253,225,153))
    for j in range(5):
        xx=x+17+j*50;hh=40+j%3*27
        box(c,xx,211-hh,39,hh,(137,174,163),None,1)
    c.line([(x+166,-18),(x+166,224)],(221,194,154),8)
    c.line([(x+12,124),(x+319,124)],(221,194,154),6)
    slab(c,x-12,230,355,12,8,WOOD)
    for xx in (mid-246,mid+355):leg(c,xx,518,24,139)
    slab(c,mid-267,487,680,27,34,(212,166,111))
    # angled desk light casts attention onto the computer
    c.line([(mid+346,475),(mid+371,348),(mid+316,255)],I,13)
    for a,b in [(346,475),(371,348),(316,255)]:c.oval(mid+a,b,9,9,OCH,I,2)
    c.poly([(mid+282,250),(mid+314,242),(mid+338,266),(mid+273,288)],GR,I,3)
    monitor(c,mid+15,216,291,193)
    sales(c,mid+28,231,264,161,final)
    notebook(c,mid-143,332)
    c.poly([(mid+27,452),(mid+252,452),(mid+286,472),(mid-5,472)],STEEL,I,2)
    for j in range(12):c.line([(mid+35+j*17,457),(mid+30+j*17,465)],I,1)
    c.oval(mid+317,440,15,6,GR,I,2);box(c,mid+301,435,31,34,GR,I,3);c.arc(mid+334,445,10,8,-90,90,GR,5)
def reel_lab(c):
    # A single serpentine cable closes the tool/result loop behind the three stations.
    pts=[(1430,452),(1410,367),(1465,280),(1570,252),(1715,248),(1840,277),(1900,355),(1870,452),(1790,505),(1570,514),(1430,452)]
    c.line(pts,(95,130,116),12);c.line(pts,PALE,5)
    slab(c,1283,362,220,136,17,(114,157,137));paper(c,1302,253,165,138)
    text(c,1316,282,'sales.csv',22,GR,True,True)
    text(c,1316,321,'表头  销售额',20,I,True,True)
    text(c,1316,351,'三月   15,000',16,I,False,True)
    box(c,1304,389,174,17,DARK,None,8)
    for x in (1318,1456):spool(c,x,436,23)
    plate(c,1397,492,'执行工具',16)
    slab(c,1515,212,161,143,19,(204,173,127));spool(c,1596,277,42,0,MINT)
    plate(c,1594,341,'模型',17)
    monitor(c,1756,233,252,174)
    text(c,1884,277,'浏览器预览',20,DARK,True)
    text(c,1884,310,'三月',14,GR)
    plate(c,1602,555,'Agent Loop',21,(212,226,198))
def laptop_body(c,x,y):
    slab(c,x-124,y,243,10,17,STEEL)
    c.line([(x-85,y-3),(x+88,y-3)],DARK,6)
def radio(c):
    box(c,2295,286,92,140,DARK,I,13);box(c,2303,299,76,112,PALE,None,8)
    text(c,2342,335,'任务',18,I,True);c.oval(2342,371,12,12,GOLD,I,2)
    laptop_body(c,2613,452)
    slab(c,2817,271,202,183,24,(82,121,117))
    for j in range(4):
        box(c,2830,289+j*36,176,29,DARK,I,5)
        for m in range(6):c.line([(2889+m*12,297+j*36),(2889+m*12,310+j*36)],STEEL,2)
    plate(c,2916,244,'服务端',20)
    c.line([(2379,334),(2470,303),(2660,291),(2840,267)],BLUE,3)
def tray(c,x,y,w,name,col):
    c.poly([(x-16,y+23),(x+w,y+23),(x+w+28,y-19),(x+13,y-19)],lerp(col,I,.22),I,2)
    slab(c,x,y,w,52,18,col);text(c,x+w/2,y+27,name,18,I,True)
def sandbox(c):
    tray(c,3375,459,320,'小帅的工作目录',MINT);tray(c,3724,460,277,'另一位用户',BLUE)
    paper(c,3430,325,155,106);text(c,3507,354,'index.html',19,I,True)
    for i in range(3):c.line([(3443,379+i*12),(3530+13*(i%2),379+i*12)],GR,2)
    paper(c,3780,329,144,105);text(c,3850,361,'index.html',18,I,True)
    c.poly([(3777,388),(3806,371),(3835,381),(3852,368),(3882,390)],BLUE,None)
    # Floor contact strips stay legible when the divider rises.
    c.line([(3681,477),(3721,419),(3721,312)],WOOD,5)
def controller(c):
    slab(c,4327,353,159,116,23,WOOD);plate(c,4408,455,'服务端',17)
    slab(c,4590,436,333,49,24,MINT)
    for x in (4602,4911):
        c.line([(x,437),(x,293)],GR,5);c.line([(x,292),(x+21,278)],GR,4)
    c.line([(4600,293),(4912,293),(4931,278),(4620,278),(4600,293)],GR,3)
    for j in range(3):
        box(c,4799,328+j*26,85,21,DARK,I,3);c.oval(4810,339+j*26,3,3,GOLD)
    plate(c,4755,505,'轻量虚拟机',18)
    # Remote model above and beyond the VM housing.
    c.line([(4881,322),(4929,252),(4971,252)],BLUE,3)
    for j in range(3):c.oval(4970+j*22,243-(j%2)*15,23,18,(204,219,212),None)
    text(c,4992,240,'模型',16,DARK,True)
def archive(c):
    slab(c,5364,374,224,101,22,(181,187,164));plate(c,5481,454,'计算实例',18)
    slab(c,5781,231,280,241,23,(176,128,84))
    for j in range(3):
        yy=254+j*68
        box(c,5800,yy,238,57,(217,177,125),I,4)
        box(c,5890,yy+13,63,20,(232,215,178),I,2)
        c.line([(5900,yy+25),(5944,yy+25)],WOOD,3)
    plate(c,5916,209,'持久化工作目录',20)
    paper(c,5646,281,92,101,(224,231,207));text(c,5691,310,'快照',17,GR,True)
    for h in (0,8,16):c.line([(5662,340+h),(5717,340+h)],STEEL,2)
def gate(c):
    slab(c,6528,377,128,103,18,(181,175,141));spool(c,6587,400,21,0,OCH)
    plate(c,6593,463,'临时凭证',15)
    slab(c,6863,337,68,145,19,GR)
    slab(c,6846,293,99,75,13,(236,201,135))
    box(c,6862,312,66,28,DARK,None,5)
    for k in range(3):c.oval(6875+k*19,326,4,4,MINT)
    text(c,6897,273,'网关',25,DARK,True)
    slab(c,7014,211,104,89,15,STEEL);c.oval(7065,251,19,19,DARK,I,1)
    c.oval(7062,248,5,5,OCH);c.line([(7066,252),(7074,261)],OCH,4)
    text(c,7070,181,'长期密钥',17,I,True)
    c.line([(7065,300),(7065,325),(6944,325)],I,3)
    for j in range(3):
        yy=358-j*27;box(c,7174,yy,112,48,BLUE,I,4);c.oval(7230,yy,56,13,(186,206,201),I,2)
    text(c,7231,410,'销售系统',17,I,True)
def pool(c):
    slab(c,7577,420,242,55,19,(139,154,138));plate(c,7692,461,'镜像',17)
    for j in range(3):
        x=7889+j*95;slab(c,x,294,72,140,12,(104,140,128))
        for n in range(4):box(c,x+10,309+n*23,52,14,DARK,None,3)
    text(c,8026,254,'预热池',24,DARK,True)
    slab(c,8235,362,146,95,16,BLUE);spool(c,8305,397,28,0,STEEL)
    text(c,8305,321,'休眠实例',19,I,True)
def belt(c):
    # Woven return belt, its visible thickness and wheels join the whole set.
    c.poly([(-520,546),(10400,546),(10400,560),(-520,560)],(164,146,115),None)
    c.poly([(-520,503),(10400,503),(10400,537),(-520,537)],(126,146,125),I,2)
    c.poly([(-520,537),(10400,537),(10400,550),(-520,550)],(67,86,75),I,2)
    for x in range(-520,10400,22):c.line([(x,504),(x-10,535)],(157,172,148),1.2)
    for x in range(-450,10360,140):
        c.oval(x,547,6,6,(101,113,90),I,1);c.oval(x,546,2,2,OCH)
def build():
    palette=[(-450,(246,228,192)),(770,(244,227,195)),(1600,(211,227,203)),(2650,(219,229,212)),(3660,(235,218,184)),(4620,(202,220,204)),(5750,(242,214,174)),(6800,(211,226,216)),(7990,(215,221,197)),(8750,(245,227,190))]
    cols=np.array([[np.interp(x,[r[0] for r in palette],[r[1][c] for r in palette]) for c in range(3)] for x in np.linspace(X0,X0+WIDTH,round(WIDTH*SCALE))],dtype=np.uint8)
    im=np.empty((round(HEIGHT*SCALE),len(cols),3),np.uint8);im[:]=cols
    c=Canvas(im,SCALE,-X0*SCALE,-Y0*SCALE)
    # Fine drafting marks, a distant conduit, then the foreground work-surface.
    for x in range(-450,10400,52):
        for y in range(-190,580,52):c.oval(x,y,.8,.8,(183,189,165))
    c.line([(-450,123),(10400,123)],(178,188,162),2)
    for x in range(-200,10400,428):
        c.line([(x,119),(x+11,119),(x+11,128),(x,128)],(151,165,143),1.1)
    c.poly([(-500,510),(10450,510),(10450,1020),(-500,1020)],(222,198,154),None)
    for y in (568,650,774,912):
        c.line([(-500,y),(10450,y)],(192,167,128),2)
        for x in range(-400+(y%7)*53,10400,445):
            c.line([(x,y),(x-37,y+76)],(202,178,139),1.5)
    for x in range(-230,10500,186):
        y=572+int(36*sin(x*.13));c.line([(x,y),(x+34,y-1),(x+58,y+2)],(209,185,146),1)
    desk(c,615,False);reel_lab(c);radio(c);sandbox(c);controller(c);archive(c);gate(c);pool(c);desk(c,8930,True)
    belt(c)
    # Sparse engraved directions are physical on the edge of the bench.
    for x,s in [(1160,'读取'),(3230,'入站'),(4050,'执行'),(5200,'挂载'),(6360,'取数'),(7440,'启动'),(8580,'返回')]:
        text(c,x,591,s+'  →',17,(125,115,88),True)
    gen=np.random.default_rng(47)
    for y in range(0,len(im),80):
        part=im[y:y+80]
        noise=gen.normal(0,1.55,(*part.shape[:2],1)).astype('int16')
        part[:]=np.clip(part.astype('int16')+noise,0,255)
    cv2.imwrite(str(HERE/'连续工作台.jpg'),cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':build()
