"""核对实际 MP4 的人物来源、镜头、语音、声画长度和编码。"""
from pathlib import Path
import json, subprocess, re
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MASTER=ROOT/'小帅用Workbuddy做网页_立绘运镜版.mp4'
stages=np.array(json.loads((HERE/'时钟.json').read_text())['pairs'])
def from_old(t):return float(np.interp(t,stages[:,1],stages[:,0]))
def ffprobe(file):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,channels,sample_rate,start_time,duration,nb_frames:format=size,duration','-of','json',str(file)]))
def read_loud(file,fltr=None):
    af='ebur128=peak=true'
    if fltr:af=fltr+','+af
    r=subprocess.run(['ffmpeg','-nostdin','-v','info','-nostats','-i',str(file),'-vn','-af',af,'-f','null','-'],
                     check=True,capture_output=True,text=True)
    tail=r.stderr.rsplit('Summary:',1)[1]
    return {k:float(re.search(pattern,tail).group(1)) for k,pattern in [
        ('LUFS_I',r'I:\s+([-\d.]+) LUFS'),('peak_dBTP',r'Peak:\s+([-\d.]+) dBFS')]}
def sheet(images,filename,cols=3,tw=410):
    h=round(tw*9/16);pad=9
    im=Image.new('RGB',(cols*(tw+pad)+pad,((len(images)+cols-1)//cols)*(h+38)+pad),'#f7f4e9')
    dc=ImageDraw.Draw(im);fnt=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',17)
    for i,(b,lab) in enumerate(images):
        x=pad+i%cols*(tw+pad);y=pad+i//cols*(h+38)
        im.paste(b.resize((tw,h),Image.Resampling.LANCZOS),(x,y));dc.text((x+3,y+h+2),lab,fill='#242c40',font=fnt)
    im.save(HERE/filename,quality=91)
def check_visual():
    cap=cv2.VideoCapture(str(MASTER))
    def frame(t):
        cap.set(cv2.CAP_PROP_POS_FRAMES,round(t*50));ok,b=cap.read()
        assert ok,t
        return Image.fromarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGB))
    hero=Image.open(ROOT/'素材/小帅全身.png').convert('RGBA')
    # Compare the interior ink, skin, jacket and shoes of the source to the
    # decoded first shot. Transparent perimeter and the moving cursor are excluded.
    scale=1.5*1.07; hh=round(525*scale);ww=round(hh*hero.width/hero.height)
    matte=np.array(hero.resize((ww,hh),Image.Resampling.LANCZOS))
    left=round(1.5*640-ww/2);top=round(1.5*(350+(621-525-352)*1.07))
    fg=matte[:,:,3]>242
    sample=frame(.12);render=np.array(sample)[top:top+hh,left:left+ww,:3]
    err=np.abs(render.astype(np.int16)-matte[:,:,:3].astype(np.int16)).mean(axis=2)
    interior=round(float(np.mean(err[fg])),2)
    assert fg.sum()>45000 and interior<14,(fg.sum(),interior)
    assert top>0 and top+hh<976
    steps=[(.12,'小帅全身'),(.76,'鼠标落在小帅肩头'),(2.95,'镜头转向电脑'),(5.85,'拖入销售表'),(16.0,'本机屏幕'),(24.82,'模型请求读表'),
           (31.72,'三月原表'),(34.12,'按表头取数'),(37.92,'预览空值'),(39.1,'找出错误字段'),(42.7,'改回销售额'),(46.6,'复核三月')]
    sheet([(frame(t),f'{t:.2f} 秒   {label}') for t,label in steps],'成片抽核_开场与纠错.jpg')
    later=[(79.9,'远程指挥才引入手机'),(109.9,'另一个文件覆盖'),(130.3,'边界处停止'),(148.7,'弧线传递指令'),
           (181.8,'新机接回目录'),(191.6,'恢复运行快照'),(201.68,'刷新请求循弧线取数'),
           (228.4,'读操作回执'),(231.56,'写请求被挡'),(255.9,'预热分配'),(277.3,'三月仍是一万五'),(296.6,'电脑合盖')]
    sheet([(frame(from_old(t)),f'{from_old(t):.2f} 秒   {l}') for t,l in later],'成片抽核_机制与结尾.jpg')
    cap.release()
    return {'portrait_opaque_pixels':int(fg.sum()),'portrait_mean_pixel_difference':interior,'portrait_frame_y':[top,top+hh]}
def check_stream():
    probe=ffprobe(MASTER);v,a=probe['streams']
    size=float(probe['format']['duration'])
    assert v['r_frame_rate']=='50/1' and (v['width'],v['height'])==(1920,1080) and a['channels']==2
    assert abs(float(a['duration'])-float(v['duration']))<.025
    # Decode all frames and the actual soundtrack; fail immediately on corrupt media.
    proc=subprocess.run(['ffmpeg','-xerror','-v','error','-nostdin','-i',str(MASTER),'-map','0:v','-map','0:a',
        '-progress','pipe:1','-nostats','-f','null','-'],capture_output=True,text=True,check=True)
    decoded=int(re.findall(r'^frame=(\d+)$',proc.stdout,re.M)[-1])
    assert decoded==int(v['nb_frames'])
    data={'format':probe,'decoded_frames':decoded,'mix':read_loud(MASTER),'dry':read_loud(HERE/'新旁白.wav'),
          'background':read_loud(ROOT/'音乐环境与动作声.m4a'),'events':len(json.loads((HERE/'实际声音落点.json').read_text()))}
    return data
def check_caption_frames():
    stamps=sorted((int(f.stem),f) for f in (HERE/'画面/字幕核对').glob('*.png'))
    assert len(stamps)==len(re.findall(r'--> ',(ROOT/'字幕.srt').read_text()))
    def balanced(items):
        if len(items)==1:return f'eq(n\\,{items[0][0]})'
        mid=len(items)//2
        return '('+balanced(items[:mid])+'+'+balanced(items[mid:])+')'
    select=balanced(stamps)
    args=['ffmpeg','-nostdin','-v','error','-i',str(MASTER),'-an','-vf',
          'select='+select+',crop=1920:72:0:982,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
    buf=subprocess.check_output(args);data=np.frombuffer(buf,np.uint8).reshape(-1,72,1920)
    assert len(data)==len(stamps)
    errors=[]
    for pic,(_,file) in zip(data,stamps):
        golden=np.asarray(Image.open(file).convert('L'))
        mae=np.mean(np.abs(pic.astype(np.int16)-golden.astype(np.int16)))
        edges=cv2.Canny(golden,50,150)>0
        edge_mae=np.mean(np.abs(pic.astype(np.int16)-golden.astype(np.int16))[edges])
        errors.append((float(mae),float(edge_mae),file.stem))
    assert max(r[0] for r in errors)<7 and max(r[1] for r in errors)<20,sorted(errors,reverse=True)[:5]
    return {'caption_frames_checked':len(stamps),'max_caption_MAE':round(max(r[0] for r in errors),2),
            'max_caption_edge_MAE':round(max(r[1] for r in errors),2)}
if __name__=='__main__':
    proof=check_visual()
    proof.update(check_stream())
    proof.update(check_caption_frames())
    (HERE/'成片核验.json').write_text(json.dumps(proof,ensure_ascii=False,indent=1))
    print(json.dumps(proof,ensure_ascii=False))
