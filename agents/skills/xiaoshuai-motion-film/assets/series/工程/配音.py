"""按句群生成或装入录音，记录实测入点。长录音可直接使用人工或识别对齐的时间轴。"""
from pathlib import Path
import hashlib,json,os,subprocess,wave
import numpy as np

here=Path(__file__).resolve().parent
media=here.parent/'assets'
sr=24000
ref_text='这个时候呢，小帅又问，明天的数字它能自动更新吗？这个时候我们就要从销售系统取数。'
default_model='/Users/wxx/Movies/自媒体/20261101/工程/第二集/音色试音/模型/Qwen3-TTS-0.6B-Base-4bit'
def read(path):
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar',str(sr),'-f','f32le','-'])
    return np.frombuffer(data,'<f4').copy()
def write(path,samples):
    temp=path.with_suffix('.part')
    with wave.open(str(temp),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed'))
        w.writeframes((np.clip(samples,-.99,.99)*32767).astype('<i2').tobytes())
    temp.replace(path)
def main():
    plan=json.loads((here/'台词.json').read_text())
    ref=media/'连续音色样本.wav'
    reference_text=plan.get('referenceText',ref_text)
    model_path=Path(os.environ.get('XIAOSHUAI_TTS_MODEL',default_model))
    temp=here.parent/'audio/人声片段';temp.mkdir(exist_ok=True);model=None
    tracks=[];length=0;cues=[]
    def add(a):
        nonlocal length
        tracks.append(a);length+=len(a)
    def pause(seconds):
        if seconds<0:raise ValueError('停顿必须为非负数')
        add(np.zeros(round(sr*seconds),np.float32))
    pause(.14)
    for i,line in enumerate(plan['lines']):
        if 'wav' in line:
            samples=read(here/line['wav'])
        else:
            spoken=line.get('spoken',line['text']);seed=int(line.get('seed',760+13*i))
            digest=hashlib.sha256(ref.read_bytes()+json.dumps([str(model_path),reference_text,spoken,seed],ensure_ascii=False).encode()).hexdigest()[:16]
            file=temp/(digest+'.wav')
            if not file.is_file():
                os.environ.setdefault('HF_HUB_OFFLINE','1')
                import mlx.core as mx
                if model is None:
                    from mlx_audio.tts.utils import load_model
                    model=load_model(str(model_path))
                mx.random.seed(seed);parts=[]
                for r in model.generate(text=spoken,ref_audio=str(ref),ref_text=reference_text,lang_code='chinese',temperature=.67,top_k=48,top_p=.92,repetition_penalty=1.4,max_tokens=520,stream=True,streaming_interval=4):
                    mx.eval(r.audio);parts.append(np.asarray(r.audio,np.float32).reshape(-1))
                raw=np.concatenate(parts)
                if not np.isfinite(raw).all() or len(raw)<480:raise ValueError('无有效录音 '+spoken)
                rms=np.sqrt(np.mean(raw[:len(raw)//240*240].reshape(-1,240)**2,axis=1))
                keep=np.flatnonzero(rms>max(.0006,np.percentile(rms,82)*.06))
                if not len(keep):raise ValueError('空录音 '+spoken)
                raw=raw[max(0,keep[0]*240-1200):min(len(raw),(keep[-1]+1)*240+1680)].copy()
                raw[:120]*=np.linspace(0,1,120);raw[-120:]*=np.linspace(1,0,120)
                write(file,raw)
            samples=read(file)
        if not len(samples) or np.max(np.abs(samples))<.001: raise ValueError('缺少有效口播 '+str(i+1))
        a=length/sr;add(samples);b=length/sr
        cues.append(dict(a=round(a,5),b=round(b,5),text=line['caption']))
        pause(float(line.get('pause',.19)))
    brand=None
    if plan.get('brand',True):
        pause(.32);a=length/sr;brand=max(0,a-.38);add(read(media/'品牌片尾_本人.wav')*.90)
        cues.append(dict(a=round(a,5),b=round(length/sr,5),text='我是【王星星的魔灯】，我们下期见'))
        pause(1.12)
    elif not cues:raise ValueError('台词为空')
    write(here.parent/'audio/旁白.wav',np.concatenate(tracks))
    (here/'时间轴.json').write_text(json.dumps(dict(cues=cues,brandAt=brand),ensure_ascii=False,indent=2))
if __name__=='__main__':main()

