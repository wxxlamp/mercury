from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
old=p.parents[1]/'任务单跟拍版'/'小帅用Workbuddy做网页_任务单跟拍版.mp4'
ref=p.parents[3]/'reference/奶茶参考原片.mp4'
v=p.parents[5]/'reference/vibe-motion/series'
rows=[('BILIBILI  /  ORIGINAL',ref,[1.8,7.2,15,44,45.35]),('PREVIOUS  /  WORKBUDDY',old,[1.8,7.2,15,44,45.35]),('VIBE  /  05',v/'BV1uhEB63EfU.mp4',[32,33,34,35,36]),('VIBE  /  04',v/'BV1yPGd6cEJu.mp4',[90,91,92,93,94]),('VIBE  /  12',v/'DY12.mp4',[81,82,83,84,85])]
im=Image.new('RGB',(1130,5*167+20),'#f7f3e9');draw=ImageDraw.Draw(im)
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',13)
for i,(name,f,times) in enumerate(rows):
    cap=cv2.VideoCapture(str(f));y=12+i*167;draw.text((10,y),name,fill='#232940',font=font)
    for j,t in enumerate(times):
        cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,b=cap.read()
        assert ok,(str(f),t)
        frame=Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGB));frame.thumbnail((217,121))
        x=10+223*j; im.paste(frame,(x+(217-frame.width)//2,y+22));draw.text((x,y+144),f'{t:.2f}s',fill='#454b58',font=font)
    cap.release()
im.save(p/'原片与旧版对照.jpg',quality=91)
