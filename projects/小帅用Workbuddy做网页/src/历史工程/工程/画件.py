from 画布 import *
import math

NAVY=(40,48,58); INK=(62,61,62); MUTE=(100,100,93); PAPER=(246,241,229)
WHITE=(255,252,242); HONEY=(244,187,77); TEAL=(67,143,130); ICE=(215,234,222)
BLUE=(108,138,176); SKY=(221,231,242); RED=(192,91,73); PINK=(251,222,206)
BROWN=(151,111,82); HAIR=(56,48,47); SKIN=(248,199,156); SHADOW=(219,211,193)
def box(c,x,y,w,h,fill=WHITE,edge=NAVY,r=13,weight=2):
    c.rect(x,y,w,h,r,fill,edge,weight)
def tx(c,x,y,v,size=23,color=INK,bold=False,left=False):
    c.txt(x,y,str(v),size,color,bold,left)
def tag(c,x,y,s,fill=WHITE,col=NAVY,size=19):
    w=max(55,len(s)*size*.98+26);box(c,x-w/2,y-18,w,36,fill,None,9);tx(c,x,y,s,size,col,True)
def window(c,x,y,w,h,title,fill=WHITE,bar=SKY):
    box(c,x+5,y+6,w,h,SHADOW,None,13)
    box(c,x,y,w,h,fill);box(c,x+1,y+1,w-2,39,bar,None,11)
    c.line([(x,y+39),(x+w,y+39)],NAVY,1.5)
    for j,col in enumerate([RED,HONEY,TEAL]):c.oval(x+16+11*j,y+19,3,3,col)
    tx(c,x+57,y+20,title,18,NAVY,True,True)
def arrow(c,x1,y1,x2,y2,col=TEAL):
    dx=x2-x1;dy=y2-y1;ll=math.hypot(dx,dy) or 1;dx/=ll;dy/=ll
    c.line([(x1,y1),(x2,y2)],col,2.7)
    c.poly([(x2,y2),(x2-10*dx+5*dy,y2-10*dy-5*dx),(x2-10*dx-5*dy,y2-10*dy+5*dx)],col,None)
def pointer(c,x,y):
    c.poly([(x,y),(x+6,y+26),(x+13,y+18),(x+23,y+16)],NAVY,WHITE,1.4)
def doc(c,x,y,k=1,kind='sheet'):
    d=c.local(x,y,k);fill=ICE if kind=='sheet' else SKY
    d.poly([(-36,-43),(15,-43),(36,-22),(36,43),(-36,43)],fill,NAVY,2.5)
    d.poly([(15,-43),(15,-22),(36,-22)],WHITE,NAVY,1.5)
    if kind=='sheet':
        for n in range(4):d.line([(-22,-9+n*10),(21,-9+n*10)],TEAL,2)
        d.line([(-4,-10),(-4,22)],TEAL,2)
    else:tx(d,0,9,'</>',21,BLUE,True)
def token(c,x1,y1,x2,y2,p,s,fill=HONEY):
    u=smooth(clamp(p));x=mix(x1,x2,u);y=mix(y1,y2,u)-sin(pi*u)*21
    tag(c,x,y,s,fill,NAVY,17)
def guy(c,x,y,k,t,pose="point"):
    a=c.local(x,y,k);breath=sin(t*2)*1.4
    a.oval(0,129,89,9,SHADOW)
    a.poly([(-46,55),(36,58),(33,117),(7,124),(0,79),(-11,119),(-40,119)],(58,68,87),NAVY,2.5)
    a.oval(-29,121,22,7,WHITE,NAVY,2.6);a.oval(24,122,24,7,WHITE,NAVY,2.6)
    b=a.local(0,breath,1)
    b.poly([(-46,-38),(-21,-51),(15,-50),(42,-39),(58,36),(38,39),(38,67),(-49,67),(-53,23),(-67,26),(-70,11)],TEAL,NAVY,3)
    b.poly([(-16,-47),(12,-47),(20,-34),(1,0),(-19,-31)],HONEY,NAVY,1.8)
    b.line([(-17,-44),(-27,-27),(-13,-15),(-20,1)],NAVY,1.5)
    b.line([(14,-45),(26,-26),(14,-15)],NAVY,1.5)
    b.line([(-45,47),(36,47)],(50,111,99),1.4)
    for i in [10,28,45]:b.oval(0,i,2.3,2.3,NAVY)
    box(b,-37,0,16,15,None,(48,104,96),2,1)
    b.oval(-60,28,10,13,SKIN,NAVY,2.2)
    # 小帅伸手、拿手机和指向屏幕是三种不同的表演。
    shift=3*sin(t*2.6)
    hand=(78+shift,-68) if pose=='phone' else ((81+shift,-15) if pose=='point' else (63+shift,28))
    hx,hy=hand
    b.line([(39,-25),(52,3),(hx-8,hy+4)],NAVY,18)
    b.line([(39,-25),(52,3),(hx-8,hy+4)],TEAL,14)
    b.oval(hx,hy,10,8,SKIN,NAVY,2)
    if pose=='point':b.line([(hx+4,hy-3),(hx+20,hy-10)],SKIN,6)
    if pose=='phone':
        box(b,hx-1,hy-33,23,40,NAVY,NAVY,4);box(b,hx+2,hy-28,17,28,ICE,None,2)
    b.rect(-13,-60,28,21,5,SKIN,NAVY,2)
    b.oval(0,-94,47,49,SKIN,NAVY,2.6)
    b.oval(-43,-90,9,13,SKIN,NAVY,2)
    b.poly([(-46,-95),(-52,-113),(-45,-134),(-49,-145),(-32,-142),(-19,-155),(-5,-148),(7,-156),(17,-148),(28,-150),(42,-137),(48,-127),(40,-114),(23,-118),(27,-107),(12,-119),(4,-111),(-4,-118),(-17,-99),(-22,-106),(-32,-85),(-38,-95)],HAIR,NAVY,2.5)
    blink=t%3.8<.13
    for ex in [-8,28]:
        b.line([(ex-6,-105),(ex+4,-107 if pose!='phone' else -110)],HAIR,2.5)
        if blink:b.line([(ex-4,-96),(ex+3,-96)],NAVY,2)
        else:b.oval(ex,-96,3.2,4.8,NAVY)
    b.line([(15,-94),(19,-85),(14,-84)],BROWN,1.7)
    b.arc(11,-79,9,6,4,110,NAVY,2)
    b.oval(-19,-82,7,3,(241,170,144))
def sheet(c,x,y,k=1,selected=False):
    a=c.local(x,y,k);window(a,0,0,235,186,'销售表',bar=ICE)
    tx(a,23,63,'月份',17,MUTE,True,True);tx(a,112,63,'销售额',17,MUTE,True,True)
    for j,(month,val) in enumerate([('一月','12,000'),('二月','18,000'),('三月','15,000')]):
        yy=91+j*32
        if selected and j==2:box(a,9,yy-14,217,29,(250,223,153),None,4)
        tx(a,23,yy,month,18,NAVY,False,True);tx(a,111,yy,val,19,NAVY,j==2,True)
def web(c,x,y,k=1,progress=1,month=2,empty=False):
    a=c.local(x,y,k);window(a,0,0,342,230,'index.html',bar=SKY)
    tx(a,23,64,'月度销售额',22,NAVY,True,True)
    if empty:
        a.line([(26,170),(315,170)],SHADOW,2);tag(a,172,126,'字段没有匹配',PINK,RED,17);return
    for i,val in enumerate([62,95,77]):
        h=val*clamp(progress*1.4-i*.12)
        box(a,46+i*83,187-h,39,max(h,1),HONEY if i==month else (157,197,181),None,5)
        tx(a,66+i*83,207,['一月','二月','三月'][i],16,NAVY,i==month)
    tx(a,268,64,['12,000','18,000','15,000'][month],22,TEAL,True)
def laptop(c,x,y,k=1,lid=1):
    a=c.local(x,y,k);h=max(5,208*lid)
    box(a,-152,-h-7,304,h,(91,102,113),NAVY,11,3)
    if h>24:box(a,-141,-h+4,282,h-20,(234,240,232),NAVY,6,1)
    a.poly([(-164,-5),(164,-5),(187,8),(175,16),(-175,16),(-187,9)],(184,195,190),NAVY,2.6)
    a.line([(-32,4),(32,4)],MUTE,2)
def phone(c,x,y,k=1,on=True):
    a=c.local(x,y,k);box(a,-36,-64,72,129,NAVY,NAVY,12);box(a,-30,-56,60,109,ICE if on else SHADOW,None,8)
    a.line([(-8,-53),(8,-53)],NAVY,3);tx(a,0,-7,'任务',17,NAVY,True)
    a.oval(0,24,7,7,TEAL if on else MUTE)
def server(c,x,y,k=1,active=True):
    a=c.local(x,y,k);box(a,-62,-73,124,145,(206,216,211),NAVY,11)
    for j in range(3):
        box(a,-49,-57+38*j,98,28,NAVY,None,5);a.oval(-35,-43+38*j,4,4,TEAL if active else MUTE)
        for z in range(3):a.line([(18+8*z,-47+38*j),(18+8*z,-39+38*j)],WHITE,2)
def cloud(c,x,y,k=1):
    a=c.local(x,y,k);a.oval(-23,0,34,25,SKY,NAVY,2.2);a.oval(8,-16,34,31,SKY,NAVY,2.2);a.oval(39,0,26,25,SKY,NAVY,2.2)
    box(a,-33,0,75,23,SKY,None,5);tx(a,6,3,'模型',19,NAVY,True)
def key(c,x,y,k=1):
    a=c.local(x,y,k);a.oval(-20,0,15,15,HONEY,NAVY,2.5);a.oval(-20,0,5,5,WHITE,NAVY,1.5)
    a.line([(-5,0),(33,0),(33,9)],NAVY,7);a.line([(21,0),(21,8)],NAVY,6)
