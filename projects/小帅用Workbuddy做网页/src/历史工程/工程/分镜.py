from 画件 import *

def desk(c,b,p,t,final=False):
    # Same desk, window and laptop establish the visual rhyme at either end.
    c.rect(0,430,1280,250,0,(230,215,189),None)
    c.line([(0,430),(1280,430)],(169,151,123),2)
    box(c,53,101,170,137,(224,211,179),BROWN,8)
    box(c,62,110,152,119,(205,226,223),None,5)
    c.oval(172,143,20,20,(251,226,161))
    c.poly([(62,202),(111,166),(153,190),(182,160),(214,182),(214,229),(62,229)],(166,192,172),None)
    c.line([(138,110),(138,229)],BROWN,3);c.line([(62,168),(214,168)],BROWN,3)
    for x in (406,1020):box(c,x,456,14,111,BROWN,NAVY,3)
    box(c,365,438,711,26,(216,175,128),NAVY,6)
    pose='phone' if not final and b==2 else 'point'
    guy(c,290,370,1.25,t,pose)
    laptop(c,725,436,1.40)
    if final:
        month=2 if b>0 or p>.40 else 1
        web(c,530,156,1.14,1,month)
        sheet(c,945,244,.75,month==2)
        pointer(c,690+109*ramp(p,0,.45) if b==0 else 800,375)
        if b==1:tag(c,740,505,'三月   15,000 元',ICE,TEAL,24)
        if b==2:tag(c,738,512,'下一步，谁在执行？',HONEY,NAVY,25)
    else:
        window(c,540,169,372,223,'Workbuddy · 任务示意',bar=ICE)
        tx(c,564,241,'把销售表做成网页',25,NAVY,True,True)
        tx(c,564,282,'能按月份切换查看',19,MUTE,False,True)
        box(c,726,322,153,42,HONEY,NAVY,9)
        tx(c,802,343,'发送任务' if b<2 else '任务已发送',18,NAVY,True)
        if b==0:sheet(c,958,235,.72)
        elif b==1:
            doc(c,mix(1006,658,ramp(p,.02,.35)),mix(300,341,ramp(p,.02,.35)),.56)
            pointer(c,mix(987,816,ramp(p,.05,.8)),329)
            sheet(c,970,235,.68,True)
        else:
            phone(c,1014,296,.86)
            tag(c,745,506,'合上电脑，还能继续吗？',HONEY,NAVY,22)

def table_to_web(c,b,p,t):
    sheet(c,84,229,1.08,True)
    if b==0 or (b==1 and p<.43):
        window(c,821,211,383,258,'浏览器预览',bar=SKY)
        tx(c,1013,349,'等待读表' if b==0 else '正在生成网页…',24,MUTE)
    else:web(c,821,211,1.12,1,2,empty=(b==1 or p<.53))
    window(c,397,188,351,260,'执行工具',bar=(233,220,185))
    labels=['读取 sales.csv','生成 index.html','浏览器预览']
    active=min(2,int(p*3)) if b==0 else (2 if b==1 or p>.53 else 1)
    for j,label in enumerate(labels):
        yy=264+j*59
        box(c,421,yy-16,301,40,HONEY if j==active else (239,237,226),None,7)
        tx(c,442,yy+4,label,22,NAVY,j==active,True)
    arrow(c,344,329,392,329);arrow(c,751,329,817,329)
    if b==0:token(c,262,201,565,155,p,'表头 / 销售额',ICE)
    if b==1:tag(c,991,508,'代码读取「金额」',PINK,RED,21)
    if b==2:
        tag(c,570,500,'列名 → 销售额',ICE,TEAL,21)
        if p>.4: pointer(c,1081,413)
        if p>.65:tag(c,1012,507,'三月已核对',ICE,TEAL,20)

def loop_glyph(c,x,y,k,t,active=True):
    a=c.local(x,y,k)
    a.arc(0,0,49,49,24,315,TEAL,6)
    a.poly([(39,-42),(42,-21),(23,-30)],TEAL,None)
    for j,label in enumerate(['决','做','看']):
        ang=-pi/2+j*2*pi/3
        u,v=45*cos(ang),45*sin(ang)
        a.oval(u,v,14,14,HONEY if active and j==int(t*.95)%3 else WHITE,NAVY,1.4)
        tx(a,u,v,label,16,NAVY,True)

def where(c,b,p,t):
    laptop(c,505,484,1.63)
    loop_glyph(c,477,291,1.5,t)
    tx(c,492,416,'本地 Agent Loop',25,NAVY,True)
    cloud(c,964,270,1.85)
    arrow(c,759,262,836,262);arrow(c,840,311,761,311)
    if b<2:
        returning=p>.47;token(c,955 if returning else 656,216,656 if returning else 955,216,(p*2)%1,'下一步' if returning else '需求与结果',HONEY if returning else SKY)
        tag(c,950,397,'模型在云端',SKY,NAVY,22)
    else:
        guy(c,155,390,.8,t,'phone');tag(c,824,502,'电脑关机 → 本地循环停下',PINK,RED,23)

def lid_scene(c,b,p,t):
    phone(c,183,313,1.48)
    h=1-.94*ramp(p,.30,.77) if b==0 else (1-.94*ramp(p,.37,.72) if b==1 else .06)
    laptop(c,561,413,1.36,h)
    if h>.7:loop_glyph(c,555,285,.83,t)
    server(c,976,326,1.2,b>0)
    arrow(c,249,306,333,306)
    if b==0:
        tag(c,567,483,'本地执行',SKY,NAVY,23)
        if p>.69:tag(c,561,209,'执行中断',PINK,RED,21)
        tx(c,967,471,'远端模型',19,MUTE)
    else:
        arrow(c,570,177,914,177);token(c,250,196,971,196,ramp(p,0,.52) if b==1 else 1,'季度筛选',HONEY)
        loop_glyph(c,1051,245,.61,t,True);tag(c,966,474,'服务端继续执行',ICE,TEAL,23)

def space(c,x,y,w,h,title,bar):
    window(c,x,y,w,h,title,bar=bar)
    xx=x+25; yy=y+h-42
    tx(c,xx,yy,'index.html',24,NAVY,True,True)
def isolation(c,b,p,t):
    if b==0:
        window(c,371,167,526,293,'共享目录',bar=SKY)
        doc(c,629,290,1.2,'web');tx(c,630,383,'index.html',26,NAVY,True)
        token(c,176,269,564,286,ramp(p,.01,.46),'小帅写入',ICE)
        token(c,1101,312,699,300,ramp(p,.40,.89),'另一人写入',PINK)
        if p>.78:tag(c,630,493,'后一次写入覆盖同名文件',PINK,RED,21)
    else:
        space(c,126,177,450,295,'小帅的沙箱',ICE);space(c,703,177,450,295,'另一位用户的沙箱',SKY)
        doc(c,285,309,1.05,'web');doc(c,872,309,1.05,'web')
        tx(c,401,307,'终端  /  浏览器',18,MUTE);tx(c,1000,307,'独立目录',18,MUTE)
        if b==1:
            cursor_x=mix(322,565,ramp(p,.12,.68));pointer(c,cursor_x,349)
            if p>.62:tag(c,631,342,'边界',HONEY)
        else:
            for i,s in enumerate(['目录范围','网络目标','资源上限']):
                if p>=i*.20:tag(c,326+i*306,519,s,[ICE,SKY,(245,227,183)][i],NAVY,21)

def layout(c,b,p,t):
    box(c,76,158,915,376,WHITE,NAVY,15);tx(c,108,192,'服务端',24,NAVY,True,True)
    box(c,608,226,360,245,(237,244,230),TEAL,14,3)
    tx(c,635,254,'沙箱',22,TEAL,True,True)
    cloud(c,1093,324,1.08);server(c,804,361,.75)
    if b==0:
        tx(c,786,466,'轻量虚拟机',21,TEAL,True);tag(c,353,349,'谁来推进循环？',HONEY,NAVY,22)
    else:
        x=346 if b==1 else mix(346,702,ramp(p,.0,.33))
        loop_glyph(c,x,347,.96,t)
        tx(c,x,428,'循环',20,NAVY,True)
        if b==1:
            arrow(c,432,318,720,318);arrow(c,720,377,431,377)
            token(c,456 if p<.52 else 716,289 if p<.52 else 401,701 if p<.52 else 453,289 if p<.52 else 401,(p*1.9)%1,'执行操作' if p<.52 else '返回结果',HONEY)
        elif p>.32:
            tag(c,321,327,'启动 · 授权 · 回收',SKY,NAVY,21)
            arrow(c,900,328,1008,328)
    # The model is a separate service, visually outside the execution boundary.
    tx(c,1091,417,'远端 API',18,MUTE)

def persistence(c,b,p,t):
    window(c,102,191,464,276,('旧沙箱' if b==0 or (b==1 and p<.48) else '新沙箱'),bar=PINK if b==0 else SKY)
    window(c,714,191,464,276,'持久化工作目录',bar=ICE)
    doc(c,913,311,1.02,'web');tx(c,953,400,'index.html',22,NAVY,True)
    if b==0:
        tx(c,333,308,'环境已回收',32,RED,True)
        guy(c,643,426,.50,t,'phone')
    elif b==1:
        if p<.51:
            token(c,344,321,834,323,ramp(p,0,.50),'写入文件',HONEY)
        else:
            arrow(c,715,322,566,322);doc(c,337,302,ramp(p,.51,.72),'web')
            tag(c,340,392,'已挂载',ICE,TEAL)
    else:
        doc(c,266,311,.86,'web')
        tag(c,421,303,'预览已停止',PINK,RED,17)
        for j,label in enumerate(['文件：工作目录','运行现场：环境 / 快照','对话进度：平台记录']):
            if p>j*.24:tag(c,263+j*374,523,label,[ICE,SKY,(247,227,184)][j],NAVY,19)

def gate(c,b,p,t,check=False):
    window(c,90,222,305,208,'小帅的沙箱',bar=ICE)
    doc(c,170,334,.66,'web');tx(c,281,332,'销售网页',22,NAVY,True)
    if not check and b==1 and p<.49:
        window(c,885,222,307,208,'销售系统',bar=SKY);sheet_mini(c,1031,330)
        arrow(c,400,325,879,325);token(c,330,279,850,279,ramp(p,.03,.43),'临时只读凭证',HONEY)
        tag(c,636,494,'权限范围  /  有效期限',ICE,TEAL,22)
        return
    box(c,517,182,247,289,(220,229,226),NAVY,15)
    box(c,542,208,197,208,WHITE,NAVY,12)
    tx(c,640,244,'网关',29,NAVY,True)
    for j,v in enumerate(['身份','目标','动作']):
        tx(c,580+j*60,303,v,16,TEAL,True)
    key(c,644,368,.77)
    window(c,885,222,307,208,'销售系统',bar=SKY);sheet_mini(c,1031,330)
    arrow(c,399,325,512,325);arrow(c,771,325,883,325)
    if check:
        allowed=b==0 and p<.47
        tok='读三月' if allowed else '改三月'
        token(c,357,173,985 if allowed else 636,173,ramp(p*2 if allowed else (p-.48)*2 if b==0 else 1,.02,.8),tok,ICE if allowed else PINK)
        tag(c,649,497,'放行 · 只读' if allowed else '写入被拒绝',ICE if allowed else PINK,TEAL if allowed else RED,24)
    elif b==0:tag(c,637,506,'谁可以读这张表？',HONEY,NAVY,23)
    elif b==1:
        tag(c,259,474,'临时凭证 · 只读 · 到期失效',ICE,NAVY,18)
        if p>.48:tag(c,651,493,'长期密钥留在外面',HONEY,NAVY,20)
    else:
        token(c,294,178,977,178,ramp(p,.05,.82),'读取请求',SKY)
        if p>.50:tag(c,1018,490,'已附认证信息',ICE,TEAL,20)
def sheet_mini(c,x,y):
    for j,h in enumerate([31,59,44]):box(c,x-65+j*47,y+33-h,29,h,[TEAL,BLUE,HONEY][j],None,4)
    c.line([(x-80,y+36),(x+67,y+36)],NAVY,2)
def startup(c,b,p,t):
    for i,(x,title,color) in enumerate([(107,'准备镜像',SKY),(499,'预热池',ICE),(889,'小帅的任务',(245,225,182))]):
        window(c,x,199,277,254,title,bar=color)
    for j,name in enumerate(['系统','浏览器','稳定依赖']):
        yy=353-j*37-12*(1-ramp(p,j*.19,j*.19+.3)) if b==0 else 353-j*37
        box(c,148,yy,191,32,[ICE,SKY,(239,218,173)][j],NAVY,4)
        tx(c,242,yy+16,name,17,NAVY,True)
    arrow(c,385,321,495,321);arrow(c,779,321,884,321)
    for i in range(3):
        server(c,559+i*69,327,.40,b>0)
    if b==0:doc(c,1023,327,.8,'web')
    elif b==1:
        token(c,642,364,1024,364,ramp(p,.15,.69),'分配',HONEY)
        tag(c,1019,296,'可执行',ICE,TEAL,19)
        if p>.60:tag(c,637,510,'已有环境 → 从休眠恢复',SKY,NAVY,20)
    else:
        arrow(c,466,517,578,517);arrow(c,711,517,822,517)
        for j,name in enumerate(['空闲','休眠','回收']):
            col=HONEY if j==min(2,int(3*p)) else WHITE
            tag(c,401+246*j,517,name,col,NAVY,20)
        tx(c,1019,321,'资源计费',22,NAVY,True)

def draw(c,s,b,p,t):
    if s in (0,10):desk(c,b,p,t,s==10)
    elif s==1:table_to_web(c,b,p,t)
    elif s==2:where(c,b,p,t)
    elif s==3:lid_scene(c,b,p,t)
    elif s==4:isolation(c,b,p,t)
    elif s==5:layout(c,b,p,t)
    elif s==6:persistence(c,b,p,t)
    elif s in (7,8):gate(c,b,p,t,s==8)
    elif s==9:startup(c,b,p,t)
