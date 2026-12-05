from pathlib import Path
import subprocess
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
old=p.parents[1]/'任务单跟拍版/小帅用Workbuddy做网页_任务单跟拍版.mp4'
new=p.parent/'小帅用Workbuddy做网页_镜头重构版.mp4'
out=p.parent/'同一句口播_前后对比.mp4'

base=Image.new('RGB',(1920,658),'#F7F3E9')
g=ImageDraw.Draw(base)
font=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',30,index=1)
tiny=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',21)
for x,tag,col in [(25,'上版 · 跟着任务单走','#797D76'),(978,'新版 · 看字段和图表一起变化','#287D79')]:
    g.rounded_rectangle((x,22,x+7,54),radius=3,fill=col)
    g.text((x+21,18),tag,font=font,fill='#232940')
g.text((26,608),'同一段旁白　｜　00:32.60 — 00:48.96',font=tiny,fill='#555F60')
stamp=p/'对照版底图.png'
base.save(stamp)
graph=('[1:v]fps=50,scale=920:518,setsar=1[v1];[2:v]fps=50,scale=920:518,setsar=1[v2];'
       '[0:v][v1]overlay=26:70:shortest=1[one];[one][v2]overlay=978:70:shortest=1,format=yuv420p[show]')
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','50','-i',str(stamp),
      '-ss','32.60','-i',str(old),'-ss','32.60','-i',str(new),'-filter_complex',graph,'-map','[show]','-map','2:a',
      '-t','16.36','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-c:a','aac','-b:a','192k',
      '-movflags','+faststart',str(out)],check=True)
