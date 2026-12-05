from pathlib import Path
import json,re,cv2,subprocess,numpy as np,runpy
from fractions import Fraction
out=Path(__file__).resolve().parents[1]; project=out.parent;film=next(out.glob('*.mp4')); source=next(project.glob('小帅用*.mp4'))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,channels,r_frame_rate,width,height,duration,nb_frames:format=duration','-of','json',str(film)]))
v,a=probe['streams'];assert (v['r_frame_rate'],v['width'],v['height'],a['channels'])==('50/1',1920,1080,2)
assert int(v['nb_frames'])==14211 and abs(float(v['duration'])-float(a['duration']))<.022
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(film),'-f','null','-'],check=True)
def blocks(f):return [z.splitlines() for z in f.read_text().strip().split('\n\n')]
def ms(x):
    h,m,s,v=map(int,re.split('[:,]',x));return ((h*60+m)*60+s)*1000+v
original=blocks(project/'字幕.srt');shifted=blocks(out/'字幕_1.25倍速.srt')
assert len(original)==len(shifted)==78
r0=cv2.VideoCapture(str(source));r1=cv2.VideoCapture(str(film));errors=[];yellow=[]
def frame(cap,n):
    cap.set(cv2.CAP_PROP_POS_FRAMES,n);ok,img=cap.read();assert ok;return img
for u,w in zip(original,shifted):
    assert u[0]==w[0] and u[2:]==w[2:]
    so=[ms(x) for x in u[1].split(' --> ')];de=[ms(x) for x in w[1].split(' --> ')]
    assert all(abs(Fraction(x*4,5)-y)<=Fraction(1,2) for x,y in zip(so,de))
    n=4*round((sum(de)/2)*.05/4)
    ref=frame(r0,n*5//4);current=frame(r1,n)
    err=float(np.abs(current.astype(np.int16)-ref.astype(np.int16)).mean());errors.append(err)
    area=current[976:1065].astype(np.int16);yellow.append(int((np.max(np.abs(area-[98,209,255]),axis=2)<30).sum()))
assert max(errors)<3.5 and min(yellow)>450,(max(errors),min(yellow))
api=runpy.run_path(str(project/'工程/核对新语音.py'));asr=api['model']()
def hear(start,end):
    b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(film),'-t',str(end-start),'-vn','-ac','1','-ar','16000','-f','f32le','-'])
    st=asr.create_stream();st.accept_waveform(16000,np.pad(np.frombuffer(b,'<f4'),(2000,2000)));asr.decode_stream(st);return st.result.text
sample=[hear(0,3.02),hear(206,211),hear(280.58,283.51)]
assert '小帅' in sample[0] and '下期见' in sample[-1],sample
report=dict(streams=probe['streams'],decoded=int(v['nb_frames']),cues=len(shifted),maxFrameMeanError=round(max(errors),3),minHighlightPixels=min(yellow),speech=sample)
(out/'工程/倍速核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=1));print(report)

