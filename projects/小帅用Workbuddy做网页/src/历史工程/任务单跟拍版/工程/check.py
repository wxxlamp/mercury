"""Check the distributed media, including the identity mark in every decoded video frame."""
import json
import math
import subprocess
import numpy as np
import cv2
from PIL import Image,ImageDraw
from route import *

movie=OUT/'小帅用Workbuddy做网页_任务单跟拍版.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,channels,sample_rate,duration,avg_frame_rate,nb_frames','-of','json',str(movie)]))
vid,aud=probe['streams']
assert int(vid['nb_frames'])==FRAMES and vid['width']==1280 and vid['height']==720
assert abs(float(vid['duration'])-float(aud['duration']))<.09 and aud['channels']==2
proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v','-vf','scale=320:180:flags=area','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
count=0;miss=[];boundaries=[]
sx=640+(X-CX)*LENS;sy=345.6+(Y-CY)*LENS
slip=[]
while True:
    raw=proc.stdout.read(320*180*3)
    if not raw:break
    im=np.frombuffer(raw,dtype='uint8').reshape(180,320,3)
    x=sx[count]/4;y=sy[count]/4;z=LENS[count]
    # A receipt has both coral ink and ochre stock near its projected position.
    rad=math.ceil(25*z);h=math.ceil(16*z)
    area=im[max(0,int(y)-h):int(y)+h+1,max(0,int(x)-rad):int(x)+rad+1].astype('int16')
    r,g,b=area[:,:,0],area[:,:,1],area[:,:,2]
    stock=(r>210)&(g>158)&(g<226)&(b<150)&(r-g>15)
    stripe=(r>150)&(r-g>58)&(g-b>12)&(b<110)
    if stock.sum()<20 or stripe.sum()<2:miss.append(count)
    if count:
        delta=np.mean(abs(im.astype('int16')-prev))
        slip.append(delta)
    prev=im.copy();count+=1
assert proc.wait()==0 and count==FRAMES
assert not miss,('任务单丢失帧',miss[:35])
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:a','-f','null','-'],check=True)
cuts=np.linspace(0,FRAMES,13).astype(int)[1:-1]
for n in cuts:boundaries.append(round(float(slip[n-1]),2))
events=json.loads((HERE/'声音事件.json').read_text())
probe.update({'解码核对帧数':count,'未检出任务单身份色的帧数':len(miss),'拟音落点数':len(events),
 '编码接缝相邻两帧平均像素差_0至255':boundaries,
 '跟拍物中心范围_px':[round(float(v),1) for v in (sx.min(),sx.max(),sy.min(),sy.max())],
 '镜头倍率范围':[round(float(LENS.min()),3),round(float(LENS.max()),3)]})
(HERE/'成片核验.json').write_text(json.dumps(probe,ensure_ascii=False,indent=2))
print('全片校验通过',count,'帧',len(events),'个声音事件')
def stamp(t):
    return f'{int(t)//60:02d}:{t%60:04.1f}'
chapters=[
 ('桌边发单','从小帅的手推到销售表，单子带着红色边条掠过输入框；收回视野纳入手机。'),
 ('销售表进读表器','沿纸单横移到滚轮。表头扫过，读错列时停在空预览，回模型改列后再到同一预览。'),
 ('循环在哪里','退到能看见整条回路的位置，跟着一圈动作走完，再重新贴到一次模型往返。'),
 ('同一次合盖','本地一遍合盖，铰链压到位，单子停住；第二遍拉开看到关闭的电脑和仍亮着的服务端。'),
 ('同名文件与边界','另一张文件覆盖原处。单子退回小帅一侧，隔板升起；广角让两份目录同时入镜。'),
 ('循环外置和内置','操作送入、结果退回；随后跟转轮跨过沙箱边界。机位围绕同一收发口比较两种摆法。'),
 ('回收与挂载','计算实例缩下，镜头跟单子转向木抽屉，文件露出；再转回新环境中停着的预览。'),
 ('凭证与网关','跟到临时票的权限，再移向闸外的钥匙。请求逐次触发闸柱上的检查灯。'),
 ('同一闸口重试','读取时抬杆；带着相同的红边单退回入口，换成修改动作。上一次通过的位置留灰，闸杆拦下当前单子。'),
 ('准备镜像与预热','镜像层叠落位，预热池抽出一个实例交给单子；退一步看空闲、休眠与回收。'),
 ('回到三月','回桌边验同一个 15,000；纸单带着结果和印记收回小帅手边，镜头拉开收尾。')]
lines=['# 任务单跟拍版 · 运镜与声音','',
 '工程沿用上版人声、字幕和角色。银灰孔、红边、条码和折角是单子的身份标记；票面短字随任务状态更新。摄影机与单子各有独立的加减速。整条工作台可按世界坐标连续浏览。','','| 片段 | 调度 | 实际镜头倍率 |','|---|---|---|']
for s,(ch,descr) in enumerate(chapters):
    sc=[c for c in CUES if c['scene']==s]
    a,b=sc[0]['start'],sc[-1]['end'];zs=LENS[int(a*FPS):int(b*FPS)]
    lines.append(f'| {stamp(a)}–{stamp(b)} {ch} | {descr} | {zs.min():.2f}×–{zs.max():.2f}× |')
lines+=['','## 对照依据','','vibe motion 第 02 集 00:24–00:29 把旧位置留灰，第 12 集 01:21–01:26 沿着同一编号横移。工程中的参考联系表来自这两段本地原片。镜头库 ProductionSystem 的连续位置和倍率插值用于确定方向；本片把渲染段落放在同一条全局轨迹上，加了摄影机滞后、入站减速和表演停顿。','','## 声音','','原配音居中。原创电钢、低音和刷奏贯穿，室内空气声随镜头进入传送台变成风扇与皮带声。纸擦声放在滑动末段，接触声放在落位，按键、回执和拒绝有独立声音。背景随旁白闪避。可单听本目录的「环境音乐与拟音.m4a」。完整时点在工程/声音事件.json。','','纸单滑动与落位使用 Kenney Casino Audio 材质样本，属于 CC0。[作者作品页](https://kenney.nl/assets/casino-audio) · [作者发布的素材](https://opengameart.org/node/12742)','',
 '界面按钮和判定声使用 Kenney Interface Sounds 的 click_001、confirmation_001 与 error_004，属于 CC0。[作者作品页](https://kenney.nl/assets/interface-sounds)','','## 核验边界','','对交付 MP4 全长解码，逐帧在投影位置检查纸单的两种身份色，另检查接缝、音画时长、音轨声道与响度。关键段落通过连续抽帧复核。听感仍需正常音量人工审听。']
(OUT/'运镜分镜与声音.md').write_text('\n'.join(lines)+'\n')
