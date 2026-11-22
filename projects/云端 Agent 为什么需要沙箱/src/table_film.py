"""Render the silent tabletop sequence from the approved manuscript."""
import bisect
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import table_devices
import table_logic
import table_workshop

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review" / "桌面动画"
FPS = 24
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
# The first spoken character of each fragment is a cut. Internal cues mark
# when a physical change on the table should coincide with reading a phrase.
SHOTS = [
    ("intro","一张销售表能做什么","现在，千问办公", [("整理文件",.12),("生成 PPT",.32),("网页",.65),("直到把成品",.83)]),
    ("send","关机以后，谁来接着做","举个例子", [("发了一张",.25),("指令刚发出",.64),("电脑关了",.90),("要回答",.97)]),
    ("headers","模型怎样知道表里有什么","首先，看一下", [("得先知道",.17),("读取表头",.33),("把读到的",.56),("送回模型",.84)]),
    ("test","一次失败的筛选","模型拿到列名", [("写出网页代码",.09),("点一下",.29),("还是全国",.36),("修改筛选条件",.63),("再试一次",.81)]),
    ("cycle","一轮 Agent Loop","像这样，模型决定", [("程序执行",.29),("结果送回来",.60),("一轮",.78),("ReAct",.94)]),
    ("local","任务在本地执行","回到最开始", [("来执行",.35),("电脑关了",.62),("任务就会停",.84)]),
    ("cloud","任务在云端执行","要想在电脑关机", [("放到服务端",.09),("已经上传",.20),("接下了任务",.32),("你再关电脑",.44),("还能接着运行",.76)]),
    ("clash","同名文件被覆盖","但是，有一个问题", [("两个任务",.13),("销售看板",.33),("能写同一个目录",.45),("盖掉前一个",.74),("自己的文件",.92)]),
    ("isolate","每个任务有自己的目录","这时候，沙箱", [("各分一个沙箱",.17),("各自在自己的目录",.42),("算错了华东",.61),("重新生成",.74),("自己的看板",.93)]),
    ("boundary","沙箱划出了哪些边界","那什么是沙箱", [("装浏览器",.22),("跑代码",.32),("内存设个上限",.53),("存储和网络权限",.87)]),
    ("deny","一次越界写入","云端 Agent 可以", [("开放了一个项目",.16),("存进项目目录",.29),("路径写错",.46),("拦下这次写入",.75),("不同客户",.95)]),
    ("outside","程序在外，工具在内","那么还有一个问题", [("服务端负责 Loop",.14),("沙箱打开网页",.29),("点击结果送回来",.60),("下一轮",.79),("手脑分离",.90)]),
    ("inside","程序也可以进沙箱","另一种是把整套", [("放进沙箱",.19),("读表、检查",.51),("给它权限",.81)]),
    ("persist","换一个沙箱，打开昨天的文件","OK，销售看板做好了", [("沙箱可以回收",.12),("昨天的东西",.42),("独立保存的工作目录",.51),("接上这个目录",.76),("打开昨天的看板",.90)]),
    ("checkpoint","任务从哪一步恢复","如果昨天任务只做到一半", [("状态存下来",.22),("检查点",.37),("网页已经保存",.54),("下一步该测",.66),("重新打开网页",.83)]),
    ("pass","一张会过期的通行证","再往前走一步", [("业务系统取数",.10),("临时通行证",.27),("只能读这张表",.51),("到点就失效",.75)]),
    ("gateway","密钥留在网关","也可以把真正能访问", [("密钥留在沙箱外",.11),("经过网关",.28),("核对身份",.36),("目标服务",.45),("带上密钥",.58),("发给业务系统",.70)]),
    ("cold","从零准备一台环境","最后还有个体验问题", [("浏览器",.12),("从头准备",.32),("先等浏览器装好",.71)]),
    ("pool","从预热池取一台环境","平台可以提前", [("干净的实例",.13),("直接分配",.38),("按需恢复",.50),("空闲时照样占资源",.62),("闲多久才休眠",.77),("回收",.92)]),
    ("finish","回到关机时的那个问题","回到开头。关上电脑", [("谁来把销售报表",.12),("答案一定是云端",.24),("真正动手和执行",.48),("隔离不同用户",.68),("数据安全",.91)]),
]
DEVICE = {"intro","send","local","cloud","finish"}
WIDTH = 1172

@lru_cache(None)
def face(size, heavy=False):
    return ImageFont.truetype(FONT, size, index=int(heavy))

def pause_units(s):
    return sum(.23 if ch.isspace() else .55 if ord(ch)<128 else 1 for ch in s) + sum(s.count(p)*1.3 for p in "。！？")

def split_cues(text):
    # Preserve punctuation on its word, and keep quoted column names together.
    clauses = re.findall(r'.+?(?:[。！？；，：](?![^“”]*”)|$)', text)
    result, current = [], ""
    for clause in clauses:
        if current and (face(42).getlength(current + clause)>WIDTH or
                        (current[-1] in "。！？" and pause_units(current)>8)):
            result.append(current)
            current = ""
        current += clause
    if current:
        result.append(current)
    assert "".join(result)==text
    return result

def layout_lines(s):
    if face(42).getlength(s)<=WIDTH:
        return [s]
    candidates = [i for i in range(1,len(s)) if s[i] not in '。！？，：；、”' and
                  not (s[i-1].isascii() and s[i].isascii() and s[i-1].isalnum() and s[i].isalnum())]
    valid = [i for i in candidates if max(face(42).getlength(s[:i]),face(42).getlength(s[i:]))<=WIDTH]
    if not valid:
        raise ValueError(s)
    i = min(valid,key=lambda k: abs(face(42).getlength(s[:k])-face(42).getlength(s[k:])) -
            (150 if s[k-1] in "，；：、" else 0))
    return [s[:i],s[i:]]

def schedule():
    lines=(ROOT/"manuscript/script.md").read_text().splitlines()
    text="".join(s.strip() for s in lines if s.strip() and not re.match(r"^S\d+（",s))
    cuts=[text.index(spec[2]) for spec in SHOTS]+[len(text)]
    assert cuts[0]==0 and cuts==sorted(cuts)
    result=[]
    for n,(key,title,_,beats) in enumerate(SHOTS):
        fragment=text[cuts[n]:cuts[n+1]]
        cues=[]
        times=[0]
        for s in split_cues(fragment):
            units=[pause_units(c) for c in s]
            duration=max(32, round((sum(units)/7.65 + .30)*FPS))
            for i in range(len(s)):
                times.append(times[-1]+duration*units[i]/sum(units))
            cues.append((s,duration))
            layout_lines(s)
        lengths=sum(c[1] for c in cues)
        points=[(0,0)]+[(times[fragment.index(word)],progress) for word,progress in beats]+[(lengths,1)]
        assert [x for x,_ in points] == sorted(x for x,_ in points),key
        result.append((key,title,cues,points))
    return result

def node_camera():
    version=(ROOT.parents[1]/".nvmrc").read_text().strip().lstrip("v")
    node=Path.home()/f".nvm/versions/node/v{version}/bin/node"
    code="const {ease}=require(process.argv[1]); console.log(JSON.stringify(Array.from({length:257},(_,i)=>ease.camera(i/256))))"
    return json.loads(subprocess.check_output([node,"-e",code,ROOT/"src/table_motion/motion-kit.cjs"]))

def progress_at(f,points):
    i=min(len(points)-2,bisect.bisect_right([p[0] for p in points],f)-1)
    a,ua=points[i]
    b,ub=points[i+1]
    return ua+(ub-ua)*(f-a)/max(1,b-a)

@lru_cache(maxsize=160)
def caption_band(title,s):
    band=Image.new("RGB",(1280,145),"#192E42")
    d=ImageDraw.Draw(band)
    d.text((51,21),title,font=face(22,True),fill="#A2D4CF",anchor="lm")
    lines=layout_lines(s)
    for j,line in enumerate(lines):
        y=85 if len(lines)==1 else 64+48*j
        d.text((640,y),line,font=face(42,True),fill="#FFFFFF",anchor="mm")
    return band

# Camera stops are (magnification, point of interest). Each lens move follows
# the next actor in the current sentence, including the trip back with the result.
WIDE=(1.01,640,292)
CAMERAS={
 "intro":[(1.24,596,235),(1.49,526,183),(1.21,665,245),(1.39,727,200),(1.13,820,385),WIDE],
 "send":[(1.36,246,284),(1.58,247,355),(1.08,564,298),(1.28,882,368),(1.50,800,380),(1.15,644,324),WIDE],
 "headers":[(1.33,205,239),(1.15,493,306),(1.48,917,248),(1.29,966,222),(1.15,564,273),(1.43,268,174)],
 "test":[(1.35,309,246),(1.09,651,272),(1.45,927,287),(1.25,917,344),(1.42,326,307),(1.07,636,293),(1.39,939,325)],
 "cycle":[(1.34,237,235),(1.22,465,327),(1.34,932,292),(1.08,625,268),(1.37,208,236),(1.20,456,362)],
 "local":[(1.13,391,263),(1.30,695,223),(1.48,716,276),(1.08,605,326),(1.34,367,341)],
 "cloud":[(1.30,312,302),WIDE,(1.34,886,301),(1.21,381,348),(1.08,646,277),(1.50,923,235)],
 "clash":[WIDE,(1.32,278,258),(1.16,602,312),(1.31,984,264),(1.43,685,343),(1.19,747,382)],
 "isolate":[(1.10,641,288),(1.33,311,304),WIDE,(1.34,348,327),(1.43,419,359),(1.10,916,342)],
 "boundary":[(1.07,587,282),(1.29,365,276),(1.37,557,267),(1.19,487,392),(1.36,611,385),(1.32,952,282),WIDE],
 "deny":[(1.09,621,283),(1.33,424,316),(1.43,377,336),(1.16,669,282),(1.32,956,308),(1.44,813,319),WIDE],
 "outside":[WIDE,(1.34,275,243),(1.21,505,322),(1.35,953,275),(1.11,642,308),(1.39,263,225),(1.16,517,324),(1.32,962,282)],
 "inside":[(1.11,537,300),(1.37,650,322),(1.19,800,327),(1.26,938,280),WIDE],
 "persist":[(1.24,338,314),(1.08,611,298),(1.46,924,322),(1.19,794,343),(1.08,570,320),(1.35,375,322)],
 "checkpoint":[(1.19,721,308),(1.39,931,337),(1.08,646,293),(1.31,482,317),(1.25,813,304),(1.40,787,397),(1.12,661,300)],
 "pass":[WIDE,(1.33,977,261),(1.48,587,259),(1.18,681,301),(1.39,615,382),WIDE],
 "gateway":[(1.28,257,335),(1.35,657,294),WIDE,(1.31,750,269),(1.18,915,291),(1.23,365,309)],
 "cold":[(1.12,658,294),(1.34,379,285),(1.19,602,285),(1.47,383,332),(1.19,829,308),(1.31,410,351)],
 "pool":[WIDE,(1.31,843,227),(1.24,824,378),(1.09,557,286),(1.35,827,369),(1.15,845,267),WIDE],
 "finish":[(1.31,320,354),(1.09,612,323),(1.33,814,302),(1.14,623,319),(1.44,750,282),(1.25,715,284)],
}

def draw_one(key,title,s,u,fraction,curve):
    renderer=table_devices if key in DEVICE else table_workshop if key in table_workshop.SCENES else table_logic
    img=renderer.frame(key,u)
    stops=CAMERAS[key]
    travel=fraction*(len(stops)-1)
    i=min(int(travel),len(stops)-2)
    h=travel-i
    # Blend the SOP camera curve with linear travel to keep moving through
    # passing marks. Zoom and pan share the same changing optical centre.
    h=.53*curve[round(h*256)]+.47*h
    z,cx,cy=[a+(b-a)*h for a,b in zip(stops[i],stops[i+1])]
    if key=="test":
        # Follow the actual click, the trip to repair the filter, then the retry.
        # The time spent reading the error is much longer than the cursor travel.
        follow=table_devices.ease(u,.08,.21)-table_devices.ease(u,.49,.58)+table_devices.ease(u,.65,.79)
        cx=321+follow*601
        z=1.18+.21*abs(follow-.5)*2+.035*h
        cy=302
    elif key=="checkpoint" and u>.21:
        z=min(z,1.23)
        cx=650+(cx-650)*.2
    elif key in ("isolate","cycle","gateway","cloud","pool"):
        # Comparison shots keep both sides of the table available.
        z=1+(z-1)*.55
        cx=640+(cx-640)*.55
    r=1/z
    left=max(0,min(1280*(1-r),cx-640*r))
    top=max(0,min(575*(1-r),cy-287.5*r))
    plane=img.transform((1280,575),Image.Transform.AFFINE,
                        (r,0,left,0,r,top),Image.Resampling.BILINEAR)
    img.paste(plane)
    img.paste(caption_band(title,s),(0,575))
    return img

def render_shot(job):
    index,(key,title,cues,points),previous,folder,curve=job
    path=Path(folder)/f"{index:02}.mp4"
    command=[FFMPEG,"-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s","1280x720","-r",str(FPS),"-i","-","-an","-c:v","libx264","-threads","2",
             "-preset","veryfast","-crf","18","-pix_fmt","yuv420p",str(path)]
    total=sum(d for _,d in cues)
    f=0
    outgoing=None
    if previous:
        old_key,old_title,old_cues,_=previous
        outgoing=draw_one(old_key,old_title,old_cues[-1][0],1,1,curve).crop((0,0,1280,575))
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        try:
            for s,duration in cues:
                for _ in range(duration):
                    u=progress_at(f,points)
                    img=draw_one(key,title,s,u,f/(total-1),curve)
                    if outgoing is not None and f<12:
                        incoming=img.crop((0,0,1280,575))
                        img.paste(Image.blend(outgoing,incoming,curve[round((f+1)*256/12)]))
                    proc.stdin.write(img.tobytes())
                    f+=1
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError(key)
    print(f"{index+1:02} {key} ({total} 帧)",flush=True)
    return path

def timestamp(frames):
    ms=round(frames*1000/FPS)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    plan=schedule()
    curve=node_camera()
    with tempfile.TemporaryDirectory(prefix=".render-",dir=OUT) as folder:
        jobs=[(i,s,plan[i-1] if i else None,folder,curve) for i,s in enumerate(plan)]
        with ProcessPoolExecutor(max_workers=min(os.cpu_count() or 2,5)) as executor:
            clips=list(executor.map(render_shot,jobs))
        listing=Path(folder)/"shots.txt"
        listing.write_text("".join(f"file '{c.name}'\n" for c in clips))
        movie=Path(folder)/"full.mp4"
        subprocess.run([FFMPEG,"-hide_banner","-loglevel","error","-y","-f","concat","-safe","0",
                        "-i",str(listing),"-map","0:v","-an","-c","copy","-movflags","+faststart",str(movie)],check=True)
        movie.replace(OUT/"云端 Agent 为什么需要沙箱.mp4")
    entries=[]
    f=0
    for _,_,cues,_ in plan:
        for s,duration in cues:
            entries.append(f"{len(entries)+1}\n{timestamp(f)} --> {timestamp(f+duration)}\n"+ "\n".join(layout_lines(s)))
            f+=duration
    (OUT/"字幕.srt").write_text("\n\n".join(entries)+"\n")
    print(f"{f} frames, {f/FPS:.3f}s",flush=True)

if __name__=="__main__":
    main()
