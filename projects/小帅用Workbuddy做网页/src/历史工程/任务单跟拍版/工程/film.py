"""Render the complete continuous camera take at 48 fps. Chapters are encoding partitions only."""
import bisect
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import math
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from route import *
from stage import Canvas,guy,text,box,plate,paper,slab,screw,spool,I,GR,DARK,MINT,PALE,PAPER,MILK,OCH,WOOD,CORAL,GOLD,BLUE,STEEL,SCALE,X0,Y0

W,H=1280,720
def smooth(x):
    u=max(0.,min(1.,x));return u*u*(3-2*u)
def gate(t,a,b):return smooth((t-a)/(b-a))
def pulse(t,at,decay=4):
    u=max(0,t-at);return (1-math.exp(-u*40))*math.exp(-u*decay)
def xy(c,x,y):return c.P(x,y)
@lru_cache(1)
def mural():return cv2.cvtColor(cv2.imread(str(HERE/'连续工作台.jpg')),cv2.COLOR_BGR2RGB)
@lru_cache(12)
def font(s):return ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',s,index=1)

@lru_cache(180)
def receipt(status,ghost=False):
    # Ticket stamp, clipped corner, perforated stub, punched hole and permanent red stripe.
    k=3;im=Image.new('RGBA',(172*k,91*k))
    d=ImageDraw.Draw(im)
    def coords(pts):return [(int(x*k),int(y*k)) for x,y in pts]
    def rect(bb,col):d.rectangle([int(i*k) for i in bb],fill=col)
    def line(pts,col,w):d.line(coords(pts),fill=col,width=int(w*k),joint='curve')
    pts=[(7,5),(153,5),(167,19),(167,80),(162,85),(8,85),(4,81),(4,11)]
    d.polygon(coords(pts),fill=(241,200,109) if not ghost else (209,208,184))
    line(pts+[pts[0]],I,1.8)
    rect((9,9,16,80),CORAL if not ghost else STEEL)
    line([(151,6),(151,21),(166,21)],WOOD,1)
    for yy in range(11,79,8):line([(34,yy),(34,yy+4)],WOOD,1)
    d.ellipse(tuple(int(v*k) for v in (20,39,29,48)),fill=(104,101,78),outline=I,width=2)
    for j,h in enumerate([9,6,10,7,10,5,9,8]):rect((44+j*3,13,45+j*3,13+h),DARK)
    d.text((82*k,9*k),'小帅的网页',font=font(12*k),fill=DARK)
    line([(43,34),(155,34)],(168,125,74),.8)
    size=24 if len(status)<=6 else 18
    d.text((43*k,42*k),status,font=font(size*k),fill=I)
    a=np.asarray(im)
    # Pre-multiply to interpolate edges without black halos.
    alpha=a[:,:,3:4].astype('float32')/255
    return np.concatenate([(a[:,:,:3]*alpha).astype('uint8'),a[:,:,3:4]],axis=2)

def sprite(im,rgba,x,y,scale,tilt,opacity=1):
    h,w=rgba.shape[:2];sw,sh=w*scale,h*scale;r=math.radians(tilt)
    bw=int(abs(sw*math.cos(r))+abs(sh*math.sin(r)))+5;bh=int(abs(sh*math.cos(r))+abs(sw*math.sin(r)))+5
    left=max(0,math.floor(x-bw/2));top=max(0,math.floor(y-bh/2));right=min(W,math.ceil(x+bw/2));bot=min(H,math.ceil(y+bh/2))
    if right<=left or bot<=top:return
    mat=cv2.getRotationMatrix2D((w/2,h/2),tilt,scale)
    mat[:,2]+=[x-left-w/2,y-top-h/2]
    v=cv2.warpAffine(rgba,mat,(right-left,bot-top),flags=cv2.INTER_LINEAR)
    bg=im[top:bot,left:right]
    a=(v[:,:,3:4].astype('float32')/255)*opacity
    bg[:]=np.clip(v[:,:,:3]*opacity+bg*(1-a),0,255).astype('uint8')

def chart(c,x,y,t,correct,selected):
    if correct<=0:
        box(c,x-63,y-6,126,28,(242,214,191),None,4)
        text(c,x,y+9,'字段：金额 ×',17,CORAL,True);return
    for i,h in enumerate([23,46,34]):
        height=max(1,h*correct);box(c,x-67+i*34,y+44-height,21,height,[MINT,BLUE,GOLD][i],None,2)
    text(c,x+47,y+12,'15,000' if selected else '预览',18,GR,True)
def hinge(c,x,y,lid):
    # Real rotation about back hinge, with near/far edges changing exposure.
    ht=147*math.sin(lid*math.pi*.49);back=40*(1-lid)
    p=[(x-105,y-5),(x+103,y-5),(x+103+back,y-ht-6),(x-105+back,y-ht-6)]
    c.poly(p,(82,102,102),I,2.5)
    if ht>20:
        c.poly([(x-97,y-13),(x+96,y-13),(x+96+back,y-ht+2),(x-97+back,y-ht+2)],(203,222,203),I,1)
        if lid>.54:text(c,x+back/2,y-ht*.48,'本地执行',21,DARK,True)
def action_world(c,t,x):
    if x<1220 or x>8460:
        end=x>8460;mid=8930 if end else 615
        pose='phone' if (12.6<t<20 or t>290) else 'point'
        guy(c,mid-252,387,1.08,t,pose)
        if end:
            # Result appears as the same month is selected, not at the start of the take.
            if t<276.48:
                box(c,mid+40,282,134,45,PAPER,None,2);text(c,mid+100,304,'18,000',27,GR,True)
            dot=gate(t,274.7,275.8);sx=mid+91+100*dot
            c.poly([(sx,380),(sx+5,401),(sx+10,394),(sx+18,394)],I,PAPER,1)
            if 276.47<t<278.0:c.arc(sx,379,12+28*gate(t,276.47,277.8),12+28*gate(t,276.47,277.8),30,340,GOLD,2.5)
        else:
            slide=gate(t,4.4,6.3)
            if slide<1:
                xx=mid-74+205*slide;yy=343-58*math.sin(slide*math.pi)-49*slide
                paper(c,xx,yy,53,63,PALE);text(c,xx+26,yy+32,'表',19,GR,True)
            if 9.4<t<15.2:plate(c,mid+165,394,'任务已发送',15,PALE)
    if 940<x<2240:
        spool(c,1318,436,23,t*3.2);spool(c,1456,436,23,t*3.2)
        # The output page visibly fails, then regenerates from the corrected field.
        if t>34.9:chart(c,1874,329,t,0 if t<42.45 else gate(t,42.45,43.3),t>44)
        else:
            text(c,1878,354,'等待读取',17,BLUE)
        spool(c,1596,277,40,t*1.1,MINT)
        if 26.5<t<34.4:
            yy=289+68*gate(t,27.1,30.6)
            c.line([(1312,yy),(1446,yy)],GOLD,4)
            spool(c,1318,436,23,t*4.8);spool(c,1456,436,23,t*4.8)
        if 40.15<t<44.3:
            text(c,1876,335,'金额',15,CORAL)
            c.line([(1850,335),(1850+52*gate(t,40.4,41.32),335)],CORAL,2)
            if t>41.4:text(c,1876,358,'销售额',17,GR,True)
        if t>47.5:
            angle=t*1.2;c.oval(1637+226*math.cos(angle),376+115*math.sin(angle),6,6,CORAL,I,1)
        if 34.8<t<42.6:
            c.line([(1312,328),(1435,328)],CORAL,2)
    if 2100<x<3300:
        lid=1-gate(t,82.0,83.05)+gate(t,85.5,86.5)-gate(t,92.9,93.65)
        hinge(c,2612,450,max(0,min(1,lid)))
        for j in range(4):
            on=(t>88 or t<82) and math.sin(t*3.6+j)>.05
            c.oval(2851,304+j*36,4,4,GOLD if on else (117,139,122))
        if 82.7<t<85.7:text(c,2605,388,'暂停',27,CORAL,True)
        if t>89: text(c,2920,505,'执行中',19,GR,True)
    if 3150<x<4130:
        h=132*gate(t,112.7,114.8)
        if h>0:
            c.poly([(3685,477),(3711,446),(3711,446-h),(3685,477-h)],(124,164,150),GR,2)
            c.line([(3685,477-h),(3711,446-h)],PAPER,4)
        if 104.5<t<113:
            u=gate(t,107.9,110.2);xx=3851-153*u;yy=365+45*u
            paper(c,xx-62,yy-29,125,58,(201,219,226));text(c,xx,yy,'index.html',16,I,True)
        if 124<t<133.4:
            for j,label in enumerate(['网络','内存']):
                yy=290+j*30
                text(c,3518,yy,label,16,GR,True)
                box(c,3559,yy-5,92,9,(161,174,144),I,2,1);box(c,3559,yy-5,(45+10*j)*gate(t,124+j*.6,125.8+j*.6),9,GOLD,None,2)
    if 4080<x<5200:
        u=gate(t,154.40,156.33)
        cx=4408+294*u;cy=340-58*math.sin(math.pi*u)+28*u
        spool(c,cx,cy,49,t*.85,MINT)
        text(c,cx,cy-70,'循环',20,DARK,True)
        if t>155.2: c.arc(cx,cy,63,63,40,318,GR,2)
        if t>160: text(c,4406,399,'启动 / 回收',15,I,True)
    if 5080<x<6250:
        exist=1-gate(t,169,170.6)+gate(t,179.0,181.0)
        if exist>.01:
            h=89*exist;slab(c,5406,374-h,130,h,12,STEEL)
            for j in range(3):box(c,5418,374-h+(j+1)*h/5,96,max(1,h*.07),DARK,None,2)
            c.oval(5524,374-h*.5,4,4,GOLD if t<169 else CORAL)
        if t>183.5:plate(c,5482,377,'预览已停',16,(244,214,187))
        drawer=gate(t,173.5,175.2)-gate(t,192.1,193.1)
        if drawer>.005:
            dy=34*drawer;slab(c,5788-10*drawer,326+dy,248,53,19,(210,164,110))
            paper(c,5835,315-46*drawer,146,74);text(c,5904,341-46*drawer,'index.html',17,GR,True)
        if t>191: text(c,5693,367,'可恢复',14,GR,True)
    if 6230<x<7440:
        # First authorized read lifts arm. Reset in full view before replaying write.
        for j in range(3):
            lit=t>215+j*.8 and not (t>231.7 and j==2)
            c.oval(6875+j*19,326,5,5,CORAL if t>231.7 and j==2 else (GOLD if lit else STEEL),I,1)
        if 208<t<212:plate(c,6600,337,'只读 · 会过期',15,PALE)
        if 228.2<t<230:plate(c,7240,460,'15,000 元',17,PALE)
        if 232<t<243.7:text(c,6893,251,'写入未获授权',17,CORAL,True)
    if 7370<x<8500:
        for j,(label,co) in enumerate([('系统',BLUE),('浏览器',MINT),('依赖',OCH)]):
            a=gate(t,249.4+j*.63,250.4+j*.63)
            if a>.005:
                yy=392-j*32-72*(1-a);slab(c,7607,yy,178,27,16,co);text(c,7692,yy+14,label,16,I,True)
        for j in range(3):c.oval(7924+j*95,420,5,5,GOLD if 254+j*.32<t<269+j*.35 else STEEL)
        if 255<t<258.5:
            a=gate(t,255.1,256.5);slab(c,8048+99*a,393+18*a,52,32,8,MINT)
        spool(c,8305,397,28,t*(1 if t<259 else 2.5),STEEL)
        if t>262:plate(c,8010,469,'空闲仍占资源',16,(244,219,176))

def gate_arm(c,t):
    lift=gate(t,219.7,220.7)-gate(t,224.2,225.0)+gate(t,226.8,227.65)-gate(t,229.65,230.48)
    a=lift*math.pi*.86
    # The near end crosses the lane in depth, so its contact with the nose stays visible.
    cx,cy=6908,415
    vx=-32*math.cos(a)-70*math.sin(a)
    vy=94*math.cos(a)-58*math.sin(a)
    c.line([(cx,cy),(cx+vx,cy+vy)],I,15)
    c.line([(cx,cy),(cx+vx,cy+vy)],MILK,10)
    for j in (.12,.43,.76):
        c.line([(cx+j*vx,cy+j*vy),(cx+(j+.15)*vx,cy+(j+.15)*vy)],CORAL,10)
    c.oval(cx,cy,9,9,OCH,I,2)

def foreground(c,cx,cy,z):
    # Near-camera brass guides cross the upper corner during long transfers; depth is separate from the belt.
    for x in (1150,2136,3184,4118,5140,6240,7388,8500):
        sx=(x-cx)*z*1.33+W/2
        if -145<sx<W+145:
            a=Canvas(c.im,z*1.22,sx,-40-(cy-355)*z*.22)
            a.line([(-8,-40),(-8,64),(22,91)],(87,95,79),8)
            a.poly([(4,80),(30,76),(65,118),(-19,118)],(77,109,94),I,2)
            a.line([(-16,118),(62,118)],OCH,5)

def shot(n):
    t=n/FPS;xx=X[n];yy=Y[n];z=LENS[n];cx=CX[n];cy=CY[n]
    # Inverse map from the screen to a subpixel crop of one painted world.
    mat=np.float32([[SCALE/z,0,(cx-X0-W/(2*z))*SCALE],[0,SCALE/z,(cy-Y0-H*.48/z)*SCALE]])
    im=cv2.warpAffine(mural(),mat,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    c=Canvas(im,z,W/2-cx*z,H*.48-cy*z)
    action_world(c,t,xx)
    i=max(0,INDEX[n]);status=PLAN[i][8];since=t-TIMES[i]
    # Visible history bends around the same path as the paper. It disappears after arrival.
    if abs(V[n])>28:
        pts=[(X[k],Y[k]+12) for k in range(max(0,n-21),n+1,3)]
        if len(pts)>1:c.line(pts,(194,132,82),2.7)
    if 229.6<t<233.6:
        gx,gy=c.P(7114,473)
        sprite(im,receipt('读取通过',True),gx,gy,z*.66/3,0,.62)
    physical=.89
    age=max(0,since)
    hit=.07*math.exp(-age*7)*math.sin(age*23) if PLAN[i][7] else 0
    lift=PHASE[n]*18
    c.oval(xx+4,yy+28+lift*.25,53*(1-.18*PHASE[n]),7,(166,148,109))
    px,py=c.P(xx,yy-lift*.3)
    tilt=ANGLE[n]+.52*math.sin(t*2.1)*PHASE[n]
    face=receipt(status)
    if i>0 and 0<=since<.23:
        # The same punched stub survives. The thermal head writes the new status across the face.
        face=receipt(PLAN[i-1][8]).copy()
        edge=int(3*(42+115*smooth(since/.23)))
        face[109:236,:edge]=receipt(status)[109:236,:edge]
    sprite(im,face,px,py,z*(physical+hit)/3,tilt)
    if 6230<xx<7440:gate_arm(c,t)
    foreground(c,cx,cy,z)
    # Fixed narration baseline keeps readable captions independent of the moving world.
    idx=bisect.bisect_right(CUE_TIMES,t)-1
    if idx>=0 and t<CUES[idx]['end']+.09:
        sub=CUES[idx]['text'];bb=caption(sub);h,w=bb.shape[:2]
        dst=im[H-h-22:H-22,(W-w)//2:(W-w)//2+w]
        alpha=bb[:,:,3:4]/255
        dst[:]=(bb[:,:,:3]*alpha+dst*(1-alpha)).astype('uint8')
    return im

CUE_TIMES=[c['start'] for c in CUES]
@lru_cache(112)
def caption(s):
    f=font(29);bb=f.getbbox(s);w=bb[2]-bb[0]+42
    im=Image.new('RGBA',(w,49));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,48),radius=14,fill=(35,48,46,224))
    d.text((w/2,23),s,font=f,fill=(255,251,234),anchor='mm')
    return np.array(im)
def preview():
    times=[1.1,8.0,15,22.5,31.8,42.5,55.0,82.7,90.5,112.3,123.0,148.4,156.8,177.0,186.0,213.0,227.9,232.6,256.8,276.7]
    cells=[cv2.resize(shot(round(t*FPS)),(320,180),interpolation=cv2.INTER_AREA) for t in times]
    Image.fromarray(np.vstack([np.hstack(cells[i:i+4]) for i in range(0,len(cells),4)])).save(HERE/'分镜预检.jpg',quality=92)
def render_piece(args):
    i,a,b=args;cv2.setNumThreads(1)
    path=HERE/'片段';path.mkdir(exist_ok=True)
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(path/f'{i:02d}.mp4')]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for n in range(a,b):proc.stdin.write(shot(n).tobytes())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError(i)
    return i
def render():
    cuts=np.linspace(0,FRAMES,13).astype(int)
    with ProcessPoolExecutor(max_workers=4) as ex:
        for piece in ex.map(render_piece,[(i,int(a),int(b)) for i,(a,b) in enumerate(zip(cuts,cuts[1:]))]):print('完成分段',piece+1,flush=True)
    (HERE/'片段/顺序.txt').write_text('\n'.join(f"file '{i:02d}.mp4'" for i in range(len(cuts)-1)))
if __name__=='__main__':
    if '--preview' in sys.argv:preview()
    else:render()
