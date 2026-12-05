"""从交付的 MP4 核对画布、切点、字幕、共享道具、轨道和响度。"""
from pathlib import Path
import json
import re
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
FILM = D.parent / '小帅用WorkBuddy做网页_小帅原稿版.mp4'
CLOCK = np.array(json.loads((D/'运镜时钟.json').read_text())['pairs'])
PAPER = np.array([247, 244, 235])

def timing(v):
    return float(np.interp(v, CLOCK[:,1], CLOCK[:,0]))

def probe():
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,width,height,start_time,duration,nb_frames,r_frame_rate,channels,sample_rate:format=size,duration','-of','json',str(FILM)]))

def check_all_frames():
    w,h = 160,90
    cmd = ['ffmpeg','-nostdin','-v','error','-xerror','-i',str(FILM),'-an','-vf',f'scale={w}:{h}:flags=area',
           '-pix_fmt','rgb24','-f','rawvideo','-']
    p = subprocess.Popen(cmd,stdout=subprocess.PIPE)
    changes,coverage,edge_counts=[],[],[]
    previous=None
    while True:
        raw=p.stdout.read(w*h*3)
        if not raw:break
        assert len(raw)==w*h*3
        # Exclude subtitles and the first pixels touched by H.264 chroma padding.
        pix=np.frombuffer(raw,np.uint8).reshape(h,w,3)[1:-9,1:-1].astype(np.int16)
        paper=np.max(np.abs(pix-PAPER),axis=2)<=9
        coverage.append(float(paper.mean()))
        blocks=[paper[:4,:8],paper[:4,-8:],paper[-4:,:8],paper[-4:,-8:]]
        edge_counts.append(sum(float(b.mean())>.80 for b in blocks))
        if previous is not None:
            changes.append(float(abs(pix-previous).mean()))
        previous=pix
    assert p.wait()==0
    top=sorted(range(len(changes)),key=lambda i:changes[i],reverse=True)[:16]
    worst=int(np.argmin(coverage))
    return {'解码帧':len(coverage),'背景最小占比':round(coverage[worst],4),'背景最少秒数':worst/50,
            '四角至少一处可见暖白的帧比例':round(float(np.mean(np.array(edge_counts)>0)),6),
            '相邻帧差异最大时刻':[[round((i+1)/50,3),round(changes[i],3)] for i in top]}

def compare_samples(cap):
    def read(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES,n)
        ok,b=cap.read();assert ok,n
        return cv2.cvtColor(b,cv2.COLOR_BGR2RGB)
    caption_dir=D/'画面/字幕核对'
    caps=list(caption_dir.glob('*.png'))
    assert len(caps)==(D.parent/'字幕.srt').read_text().count(' --> ')
    cap_mae=[];yellow=[]
    for f in caps:
        strip=read(int(f.stem))[982:1054]
        gray=cv2.cvtColor(strip,cv2.COLOR_RGB2GRAY)
        yellow.append(int((np.max(np.abs(strip.astype('int16')-[255,209,98]),axis=2)<30).sum()))
        ref=np.asarray(Image.open(f).convert('L'))
        edges=cv2.Canny(ref,55,145)>0
        assert edges.sum()>30,f
        cap_mae.append(float(np.abs(gray.astype(int)-ref)[edges].mean()))
    pages=D/'画面/交接核对'
    tests=json.loads((pages/'实际位置.json').read_text())
    result=[]
    for s in tests:
        templ=np.asarray(Image.open(pages/s['filename']).convert('RGBA'))
        mask=templ[:,:,3]>251
        assert mask.sum()>1500,s
        got=read(s['frame'])
        interior=cv2.erode(mask.astype('uint8'),np.ones((7,7),np.uint8))!=0
        errors=np.abs(got.astype(np.int16)-templ[:,:,:3])[interior]
        result.append([s['join'],s['frame']/50,int(interior.sum()),round(float(errors.mean()),2)])
    loops=[]
    for t,cx,cy,scale in [(57,639,302,1.596),(146.5,320.63,350.45,1.0246),(158.55,741.37,350.45,.8175)]:
        when=timing(t);image=read(round(when*50)).astype(np.int16)
        rings=[]
        for start,color in [(np.pi,[215,138,104]),(0,[65,130,116])]:
            hits=0
            for ang in np.linspace(start+.07,start+np.pi-.07,90):
                x=round(1.5*(cx+scale*117*np.cos(ang)));y=round(1.5*(cy+scale*56*np.sin(ang)))
                delta=np.abs(image[y-4:y+5,x-4:x+5]-color).max(axis=2)
                hits+=int(delta.min()<26)
            rings.append(round(hits/90,3))
        loops.append(dict(秒=round(when,3),上半轨命中=rings[0],下半轨命中=rings[1]))
    expected=np.asarray(Image.open(D/'画面/片尾无字幕.png').convert('RGB')).astype(np.int16)
    final=read(int(cap.get(cv2.CAP_PROP_FRAME_COUNT))-1)
    error=float(np.abs(final.astype(np.int16)-expected).mean())
    assert min(yellow)>400 and error<4,(min(yellow),error)
    return {'核对字幕数':len(caps),'每行最少黄底像素':min(yellow),'片尾与定版卡平均像素差':round(error,2),'字幕最大边缘差':round(max(cap_mae),2),'三处网页实体交接':result,'同一循环双色轨道':loops}

def board(cap,rows,name):
    tw,th=336,189
    im=Image.new('RGB',(4*(tw+8)+8,len(rows)*(th+37)+8),'#F7F4EB')
    dr=ImageDraw.Draw(im); font=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',15)
    for row,entries in enumerate(rows):
        for col,(second,label) in enumerate(entries):
            n=round(second*50);cap.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=cap.read();assert ok
            c=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).resize((tw,th),Image.Resampling.LANCZOS)
            x=8+col*(tw+8);y=8+row*(th+37);im.paste(c,(x,y))
            dr.text((x+3,y+th+4),f'{second:.2f} 秒  {label}',fill='#23333A',font=font)
    im.save(D/name,quality=93)

def loudness():
    ret=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(FILM),'-vn','-af','ebur128=peak=true','-f','null','-'],
                       check=True,capture_output=True,text=True)
    tail=ret.stderr.rsplit('Summary:',1)[1]
    return {'LUFS':float(re.search(r'I:\s*([-\d.]+) LUFS',tail)[1]),'dBTP':float(re.search(r'Peak:\s*([-\d.]+)',tail)[1])}

def check_voice():
    def audio(path):
        data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-vn',
            '-af','highpass=f=170,lowpass=f=4300','-ac','1','-ar','12000','-f','f32le','-'])
        return np.frombuffer(data,'<f4')
    dry=audio(D/'新旁白.wav');mixed=audio(FILM)
    length=min(len(dry),len(mixed))
    # The final AAC contains speech plus stereo cues and music. Scan all voiced
    # seconds in the delivery to detect a substituted take or a drift in timing.
    rate=12000
    def cosine(a,b):
        return float(np.dot(a,b)/max(1e-7,np.sqrt(np.dot(a,a)*np.dot(b,b))))
    lags=np.arange(-32,33)
    lag=int(max(lags,key=lambda k:cosine(dry[rate:4*rate],mixed[rate+k:4*rate+k])))
    scores=[]
    for a in range(rate,length-rate-32,rate):
        x=dry[a:a+rate]
        if np.mean(x*x)>.0004:scores.append(cosine(x,mixed[a+lag:a+rate+lag]))
    return dict(带人声的整秒数=len(scores),对齐毫秒=round(lag/12,3),
                中位相似度=round(float(np.median(scores)),4),最低相似度=round(min(scores),4))

if __name__=='__main__':
    report=probe();report.update(check_all_frames())
    cap=cv2.VideoCapture(str(FILM)); report.update(compare_samples(cap))
    rows=[
        [(timing(-41.9),'鼠标指向小帅'),(timing(-28.2),'原表变月报'),(timing(3.65),'拖入销售表'),(timing(11.4),'三月点击')],
        [(timing(v),l) for v,l in [(36.95,'读数失败'),(42.9,'改字段'),(47.3,'三月回到一万五'),(49.8,'同底介绍循环')]],
        [(timing(v),l) for v,l in [(55.7,'任务循环'),(142.8,'循环在哪里'),(146.5,'循环在服务端'),(158.55,'循环移入沙箱')]],
        [(timing(v),l) for v,l in [(183.7,'旧环境停止'),(191.8,'预览恢复'),(227.7,'读操作'),(232,'写操作退回')]],
        [(timing(v),l) for v,l in [(255.8,'预热池'),(275.2,'回到网页'),(277.4,'三月销售额'),(296.5,'合上电脑')]],
    ]
    board(cap,rows,'导出核对_开场循环与整片.jpg')
    cuts=[102.1,197.94,272.98]
    board(cap,[[(timing(c+v),l) for v,l in [(-1,'先在旧景'),(-.40,'离开旧景'),(.27,'进入新景'),(.94,'文件落位')]] for c in cuts],'导出核对_三次跨场接力.jpg')
    cap.release();report['混音']=loudness();report['成片与全新干声']=check_voice()
    (D/'成片核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    v,a=report['streams']
    assert report['解码帧']==int(v['nb_frames']) and (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'50/1')
    assert a['channels']==2 and abs(float(a['duration'])-float(v['duration']))<.026
    assert max(r[3] for r in report['三处网页实体交接'])<18 and report['字幕最大边缘差']<22
    assert all(min(row['上半轨命中'],row['下半轨命中'])>.78 for row in report['同一循环双色轨道'])
    assert report['成片与全新干声']['中位相似度']>.95 and abs(report['成片与全新干声']['对齐毫秒'])<2
    assert report['成片与全新干声']['最低相似度']>.75
    print(json.dumps({k:v for k,v in report.items() if k not in ('streams','三处网页实体交接')},ensure_ascii=False))
