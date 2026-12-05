"""按乐段写柔和键音和场所底噪，供没有现成音乐的本片再编排。"""
from pathlib import Path
import json,wave
import numpy as np
p=Path(__file__).resolve().parent
def main():
    spec=json.loads((p/'乐段.json').read_text());sr=24000
    with wave.open(str(p.parent/'audio/旁白.wav')) as f:duration=f.getnframes()/f.getframerate()
    n=round(duration*sr);music=np.zeros((n,2),np.float32)
    for section in spec:
        a,b=section['a'],section['b']
        if not 0<=a<b<=duration+.001:raise ValueError(section)
        beat=60/section.get('bpm',88);root=section.get('root',50)
        end=min(n,round(b*sr))
        for bar,at in enumerate(np.arange(a,b,beat*4)):
            motif=section.get('motif',[0,7,4])
            for j,tone in enumerate(motif):
                start=round((at+j*beat*1.2)*sr);samples=min(round(beat*1.65*sr),end-start)
                if samples<=0:continue
                t=np.arange(samples)/sr;hz=440*2**((root+tone+(12 if j else 0)-69)/12);phase=2*np.pi*hz*t
                env=(1-np.exp(-t*47))*np.exp(-t*3.8)*np.minimum(1,(samples/sr-t)/.085)
                y=(np.sin(phase)+.25*np.sin(phase*2+.03)*np.exp(-t*5)+.10*np.sin(phase*3.004))*env
                gain=section.get('gain',.19)*(.75 if j else 1)
                music[start:start+samples]+=y[:,None]*gain*np.array([.75+.09*(j%2),.84-.09*(j%2)])
    rng=np.random.default_rng(107)
    kernel=np.exp(-np.arange(90)/15);kernel/=kernel.sum()
    room=np.column_stack([np.convolve(rng.normal(0,.09,n),kernel,'same')[:n] for _ in range(2)])
    fade=np.minimum(1,np.arange(n)/(.3*sr))*np.minimum(1,(n-np.arange(n))/(.8*sr))
    for filename,track in [('音乐.wav',music),('环境.wav',room)]:
        with wave.open(str(p.parent/'audio'/filename),'wb') as f:
            f.setparams((2,2,sr,0,'NONE','not compressed'));f.writeframes((np.clip(track*fade[:,None],-.95,.95)*32767).astype('<i2').tobytes())
if __name__=='__main__':main()

