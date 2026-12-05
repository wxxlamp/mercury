from pathlib import Path
import json
import re
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont

p=Path(__file__).resolve().parent
thumbs=p/'画面'
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',14)
film=p.parent/'小帅用Workbuddy做网页_镜头重构版.mp4'
def contact(images,dest,cols=4,w=335):
    h=round(w*9/16)
    base=Image.new('RGB',(cols*(w+8)+8,((len(images)+cols-1)//cols)*(h+29)+8),'#F7F3E9')
    draw=ImageDraw.Draw(base)
    for i,(shot,title) in enumerate(images):
        x=8+(i%cols)*(w+8);y=8+(i//cols)*(h+29)
        base.paste(shot.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+2,y+h+3),title,font=font,fill='#232940')
    base.save(p/dest,quality=90)
def from_frames():
    shots=[(Image.open(f),f.stem+' s') for f in sorted(thumbs.glob('[0-9]*.jpg'),key=lambda f:float(f.stem))]
    if shots:contact(shots,'制作中构图检查.jpg')
def from_master():
    movie=cv2.VideoCapture(str(film))
    def frame(at):
        movie.set(cv2.CAP_PROP_POS_MSEC,at*1000)
        ok,img=movie.read()
        if not ok:raise ValueError(at)
        return Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB))
    times=[1.4,5.6,9.9,16.6,18.2,25.4,33.7,38.7,42.5,46.9,55.95,73.2,84.1,93.9,108.5,111.9,117.3,131.9,149.3,157.8,171.4,180.8,187.4,196,203.3,207.9,218.6,228.8,231.45,236.98,251.9,256.6,269.4,277.4,286.8,296.5]
    for ix in range(0,len(times),12):
        contact([(frame(at),f'{at//60:02.0f}:{at%60:05.2f}') for at in times[ix:ix+12]],f'审片_全片_{ix//12+1}.jpg')
    for name,times in [('合盖停手',[15.2,15.7,16.2,16.42,16.9,17.24,17.5,18.15]),
                       ('读写对照',[226.5,227.18,228.34,229.0,230.55,231.12,231.4,232.0])]:
        contact([(frame(at),f'{at:06.2f}s') for at in times],'审片_'+name+'.jpg')
    movie.release()

def checks():
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,channels,sample_rate:format=size,duration','-of','json',str(film)]))
    video,audio=probe['streams']
    assert video['nb_frames']==str(round(298.84*50)),video
    assert (video['width'],video['height'],video['r_frame_rate'])==(1920,1080,'50/1')
    assert abs(float(audio['duration'])-float(video['duration']))<.06,audio
    # All frames decoded; ignore subtitle area for motion diagnostics.
    proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',str(film),'-an','-vf','crop=iw:ih*0.9:0:0,scale=192:96,format=gray',
            '-f','rawvideo','-'],stdout=subprocess.PIPE)
    w,h=192,96; last=None;metric=[];num=0
    while True:
        raw=proc.stdout.read(w*h*25)
        if not raw:break
        fs=np.frombuffer(raw,np.uint8).reshape(-1,w*h)
        if last is not None: fs=np.concatenate((last,fs))
        d=np.abs(np.diff(fs.astype(np.int16),axis=0))
        metric.extend(np.mean(d,axis=1).tolist())
        last=fs[-1:];num+=len(raw)//(w*h)
    assert proc.wait()==0 and num==int(video['nb_frames'])
    m=np.array(metric); eq=(m==0); changes=np.flatnonzero(np.diff(np.r_[False,eq,False]))
    stills=[(round(i/50,2),round((j-i)/50,2)) for i,j in zip(changes[::2],changes[1::2]) if j-i>=40]
    ff=subprocess.run(['ffmpeg','-v','info','-i',str(film),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],check=True,capture_output=True,text=True)
    levels=json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',ff.stderr).group())
    out=dict(media=probe,decoded_frames=num,above_subtitle_median_frame_difference=float(np.median(m)),
             holds_over_08s_at_192px=stills,
             loudness_lufs=levels['input_i'],true_peak_dbtp=levels['input_tp'],
             events=len(json.loads((p/'声画事件.json').read_text())))
    (p/'成片核验.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='draft': from_frames()
    else: from_master();checks()
