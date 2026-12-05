from pathlib import Path
import json
import math
import subprocess
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw

here=Path(__file__).resolve().parent
out=here.parent
movie=out/'小帅用Workbuddy做网页.mp4'
scenes=json.loads((here/'场次.json').read_text())
actions=json.loads((here/'动作表.json').read_text())
meta=json.loads((here/'时间线.json').read_text())
cues=meta['cues']
assert ''.join(c['text'] for c in cues)==''.join((out/'口播稿.md').read_text().splitlines())
assert cues[0]['text'].startswith('这个男生叫小帅，他想用Workbuddy做一个网页')
assert all(a['end']<=b['start']+.0001 for a,b in zip(cues,cues[1:]))

def stamp(s):
    m,sec=divmod(s,60)
    return f"{int(m):02d}:{sec:04.1f}"
def clock(s):
    return f"{int(s)//60:02d}:{int(s)%60:02d}"
board=['# 小帅用 Workbuddy 做网页 · 按配音定时的分镜','','片中的金额是示例。桌边动作与网页操作为情境演绎；进入云端以后讲解通用系统设计。开头与片尾共同验收三月的 15,000 元。','','## 美术与声音','','暖色纸面、细描边。小帅固定为黑色短发、青绿外套和黄色内搭。黄色跟随当前操作，青绿用于已通过或属于小帅的状态，红色用于覆盖、报错和拒绝。工作目录、网关、实例与模型各保留自己的位置。人声使用本机合成普通话，音乐为本片生成的稀疏键音，操作提示以轻触音、低音和成功音区分。','','## 逐镜执行','','以下时间取自最终配音。镜末至下一句之间的留白保留给读图。']
for i,scene in enumerate(scenes):
    board+=['',f'### {i+1:02d}　{scene[0]}','','素材　'+scene[2],'','| 时间 | 口播 | 起幅与运镜 | 动作和落幅 | 声音 |','|---|---|---|---|---|']
    for b,text in enumerate(scene[3:]):
        cs=[c for c in cues if c['scene']==i and c['beat']==b]
        board+=['| '+' | '.join([stamp(cs[0]['start'])+'–'+stamp(cs[-1]['end']),text,*actions[i][b]])+' |']
board+=['','## 实现范围','','Workbuddy 承接小帅的任务入口。后文关于循环位置、隔离、持久化、授权和预热的示意取自作者文稿。片中界面为重绘；销售数据可在同目录的演示网页复查。腾讯官方公开介绍支持以自然语言搭建网页和工具。[腾讯云产品简介](https://cloud.tencent.com/document/product/1831/134384)']
(out/'逐镜分镜.md').write_text('\n'.join(board)+'\n')
if not movie.exists():raise SystemExit('已生成分镜；待渲染后核验影片。')
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,duration,nb_frames,avg_frame_rate,sample_rate','-of','json',str(movie)]))
v,a=probe['streams'];assert v['codec_name']=='h264' and v['width']==1280 and v['height']==720 and a['codec_name']=='aac'
assert abs(float(v['duration'])-meta['duration']) < .1
assert abs(float(a['duration'])-meta['duration']) < .1
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v','-map','0:a','-fps_mode','passthrough','-enc_time_base:v','demux','-f','null','-'],check=True)
cap=cv2.VideoCapture(str(movie))
sheets=Image.new('RGB',(4*336,3*209),'#ebe5d9');dr=ImageDraw.Draw(sheets)
for s in range(len(scenes)):
    sc=[c for c in cues if c['scene']==s]
    time=sc[0]['start']+.64*(sc[-1]['end']-sc[0]['start'])
    cap.set(cv2.CAP_PROP_POS_MSEC,time*1000);ok,f=cap.read();assert ok
    x=s%4*336;y=s//4*209;sheets.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f,(336,189)),cv2.COLOR_BGR2RGB)),(x,y));dr.text((x+5,y+190),clock(time),fill='#28303a')
cap.release();sheets.save(here/'成片抽帧.jpg',quality=90)
probe.update({'字幕条数':len(cues),'场次':len(scenes),'口播与字幕核对':'逐字一致','解码':'全片音画解码通过'})
(here/'媒体核验.json').write_text(json.dumps(probe,ensure_ascii=False,indent=2))
print(float(probe['format']['duration']),len(cues),len(scenes),flush=True)
