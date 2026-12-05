"""Original stereo score, spatial room tone and matched paper/mechanical contacts."""
import json
import subprocess
import wave
from functools import lru_cache
import numpy as np
from route import HERE,OUT,ORIGINAL,PLAN,TIMES,FPS,X,CX,LENS,V,DURATION

SR=24000
TAU=2*np.pi
gen=np.random.default_rng(230)
with wave.open(str(ORIGINAL/'人声.wav')) as f:
    assert f.getframerate()==SR
    voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
N=len(voice)
MUSIC=np.zeros((N,2),'float32');SPACE=np.zeros_like(MUSIC);FX=np.zeros_like(MUSIC)
def put(bus,at,y,pan=0):
    n=max(0,min(N-1,round(at*SR)));size=min(N-n,len(y))
    if size<=0:return
    bus[n:n+size,0]+=y[:size]*np.sqrt((1-pan)*.5)
    bus[n:n+size,1]+=y[:size]*np.sqrt((1+pan)*.5)
def axes(sec):return np.arange(round(sec*SR))/SR
def sinhz(f,t):return np.sin(TAU*f*t)
def note(midi):return 440*2**((midi-69)/12)
def keys(p,length,amp):
    t=axes(length);f=note(p)
    env=(1-np.exp(-t*60))*np.exp(-t*(3.8/length))
    return amp*env*(sinhz(f,t)+.23*sinhz(f*2.001,t)+.14*np.exp(-t*4)*sinhz(f*3,t))
def bass(p):
    t=axes(.79);f=note(p)
    return .060*(1-np.exp(-t*65))*np.exp(-t*4.1)*(sinhz(f,t)+.47*sinhz(f*2,t)+.15*sinhz(f*3,t))
def noise_band(duration,low,high,seed):
    rng=np.random.default_rng(seed);n=round(SR*duration)
    hz=np.fft.rfftfreq(n,1/SR)
    a=np.clip((hz-low)/max(25,low*.7),0,1)*np.clip((high-hz)/(high*.27),0,1)
    y=np.fft.irfft(np.fft.rfft(rng.normal(size=n))*a,n)
    return (y/max(.0001,np.std(y))).astype('float32')
def brush(strength,seed):
    t=axes(.13)
    return noise_band(.13,1500,5800,seed)*np.exp(-t*38)*strength
def knock(freq,level=.23):
    t=axes(.29)
    return level*(sinhz(freq,t)*np.exp(-t*22)+.44*sinhz(freq*2.64,t)*np.exp(-t*44)+.20*noise_band(.29,390,2400,42)*np.exp(-t*61))
@lru_cache(64)
def sample(name):
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(OUT/'声音素材'/(name+'.ogg')),'-ar',str(SR),'-ac','1','-f','f32le','pipe:1']),dtype='<f4')
    # Measure the source onset; all cue times in the edit refer to contact.
    where=np.flatnonzero(np.abs(y)>.003*np.abs(y).max())
    if len(where):y=y[max(0,where[0]-80):]
    return y/max(.001,np.abs(y).max())
patterns=[[62,66,69,71],[59,62,66,69],[55,59,62,66],[57,61,64,67]]
beat=60/104
for bar,base in enumerate(np.arange(.18,DURATION,beat*4)):
    chord=patterns[bar%4]
    # A quiet trio: brushed pulse, short bass, answering electric piano and mallet.
    for count,pitch,gain,pan in [(0,chord[0],.069,-.34),(.04,chord[1],.041,.17),
           (1.53,chord[2],.062,.32),(2.55,chord[3],.047,-.12)]:
        snd=keys(pitch,1.05,gain)
        put(MUSIC,base+beat*count,snd,pan);put(MUSIC,base+beat*count+.16,.17*snd,-pan)
    put(MUSIC,base,bass(chord[0]-24),-.035)
    if bar%2==1:put(MUSIC,base+2.55*beat,bass(chord[2]-24)*.70,.05)
    for count in (1,3):put(MUSIC,base+count*beat,brush(.026 if count==3 else .020,bar*5+count),.28)
    if bar%4 in (0,3):
        for off,pitch in [(2.83,chord[1]+12),(3.47,chord[0]+12)]:
            put(MUSIC,base+off*beat,keys(pitch,.62,.031),-.37)
# Spatial sound beds crossfade as the camera physically approaches each area.
for second in range(int(np.ceil(DURATION))):
    start=second*SR;size=min(SR,N-start);ts=(start+np.arange(size))/SR
    xx=np.interp(ts,np.arange(len(X))/FPS,X)
    mach=np.clip((xx-950)/550,0,1)*np.clip((8750-xx)/550,0,1)
    archive=np.exp(-((xx-5800)/500)**2)
    speed=np.clip(abs(np.interp(ts,np.arange(len(V))/FPS,V))/370,0,1)
    if second==0:
        airy=[noise_band(8,160,1350,10+k) for k in (0,1)]
        whirr=[noise_band(9,540,2750,58+k) for k in (0,1)]
    idx=np.arange(start,start+size)
    for ch in (0,1):
        air=airy[ch][idx%len(airy[ch])];fan=whirr[ch][idx%len(whirr[ch])]
        mod=.78+.22*np.sin(ts*1.34+ch*.31)
        room=.010*air*mod+.0022*sinhz(144,ts)
        motor=(.011*fan+.015*sinhz(112+ch*.12,ts)+.006*sinhz(224,ts))*(.72+.23*sinhz(5.8,ts))
        rush=(.018+.007*sinhz(3.3,ts))*fan*speed**1.6
        SPACE[start:start+size,ch]=(room*(1-mach*.56)+motor*mach*(1-archive*.64)+rush)
# Real card handling, with related takes and different distances.
takes=['card-slide-1','card-slide-3','card-slide-6']
ledger=[]
for i,row in enumerate(PLAN):
    cue,_,x,y,z,_,_,kind,status=row
    if not kind:continue
    at=TIMES[i];frame=min(len(CX)-1,round(at*FPS));pan=float(np.clip((x-CX[frame])*LENS[frame]/460,-.63,.63))
    tag=''
    if kind in ('paper','slide','glide','feed','drawer','shutter'):
        tag={'paper':'card-fan-1','slide':takes[i%3],'glide':'card-shove-1','feed':'card-slide-3','drawer':'card-shove-1','shutter':'card-place-2'}[kind]
        clip=sample(tag);put(FX,max(0,at-min(.34,len(clip)/SR*.65)),clip*(.24 if kind!='glide' else .31),pan)
        put(FX,at,knock(200,.075),pan)
    elif kind in ('load','relay','impact','stamp','unload','lid','stop','key','gear'):
        freq={'load':138,'relay':284,'impact':100,'stamp':161,'unload':121,'lid':145,'stop':190,'key':490,'gear':238}[kind]
        tag='chips-stack-2' if kind in ('gear','key','relay','unload') else 'card-place-2'
        put(FX,at,knock(freq,.31 if kind in ('lid','stop','impact') else .19),pan)
        put(FX,at+.02,sample(tag)*.16,pan*.9)
        if kind=='stop':put(FX,at+.07,sample('error_004')*.16,pan*.7)
    else:
        tag={'confirm':'confirmation_001','click':'click_001','error':'error_004','tick':'chip-lay-1','tap':'card-place-2','scan':'click_001','wake':'confirmation_001'}[kind]
        put(FX,at,sample(tag)*(.23 if kind in ('confirm','error') else .18),pan)
        if kind=='scan':
            t=axes(.19);put(FX,at+.033,.074*np.sin(TAU*(520*t+1200*t*t))*np.sin(np.pi*t/.19)**2,pan)
    ledger.append({'秒':round(at,2),'动作':kind,'任务状态':status,'采样':tag})
# A fraction of a second of room reflections on nearby impacts.
delay=int(SR*.079)
FX[delay:,0]+=.12*FX[:-delay,1];FX[delay:,1]+=.10*FX[:-delay,0]
# Narration-aware ducking, with enough midrange to translate to a small speaker.
h=240;pad=np.pad(voice**2,(0,(-N)%h));rms=np.sqrt(pad.reshape(-1,h).mean(1))
control=np.clip(rms/.075,0,1);k=np.ones(27)/27
duck=np.interp(np.arange(N),np.arange(len(control))*h,np.convolve(control,k,'same')).astype('float32')
fade=np.minimum(1,np.arange(N)/(SR*.40))*np.minimum(1,(N-np.arange(N))/(SR*1.25))
bed=(MUSIC*(1.22-.34*duck[:,None])+SPACE+FX)*fade[:,None]
mix=voice[:,None]*.92+bed
def save(path,a):
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','not compressed'));f.writeframes((np.clip(a,-.998,.998)*32767).astype('<i2').tobytes())
save(HERE/'立体声混音.wav',mix)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-c:a','aac','-b:a','160k',str(OUT/'环境音乐与拟音.m4a')],input=bed.astype('<f4').tobytes(),check=True)
(HERE/'声音事件.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
print('拟音数',len(ledger),'旁白/背景 RMS dBFS',*[round(float(10*np.log10(np.mean(a*a))),1) for a in [voice,bed]],'混音峰值',round(float(np.max(abs(mix))),3))
