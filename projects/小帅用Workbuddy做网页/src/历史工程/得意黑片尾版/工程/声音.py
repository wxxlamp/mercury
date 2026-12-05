"""按定稿镜头的时间点编排配乐、场所环境和动作声。"""
from pathlib import Path
import json
import subprocess
import wave
from functools import lru_cache
import numpy as np

HERE = Path(__file__).resolve().parent
TAKES = HERE.parent / '素材/拟音'
with wave.open(str(HERE/'新旁白.wav'),'rb') as f:
    sr=f.getframerate()
    voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
n=len(voice)
assert sr==24000
clock=np.array(json.loads((HERE/'运镜时钟.json').read_text())['pairs'])
def when(old): return np.interp(old,clock[:,1],clock[:,0])
score,room,fx=[np.zeros((n,2),np.float32) for _ in range(3)]
tau=np.pi*2

def axis(sec): return np.arange(round(sr*sec))/sr

def put(bus,at,sound,pan=0):
    start=max(0,int(round(at*sr)));length=min(len(sound),n-start)
    if length<=0: return
    bus[start:start+length,0]+=sound[:length]*np.sqrt((1-pan)/2)
    bus[start:start+length,1]+=sound[:length]*np.sqrt((1+pan)/2)

@lru_cache(None)
def band(sec,low,high,seed):
    rng=np.random.default_rng(seed)
    m=round(sec*sr);f=np.fft.rfftfreq(m,1/sr)
    mask=np.minimum(1,np.maximum(0,(f-low)/max(40,low*.42)))*np.minimum(1,np.maximum(0,(high-f)/(high*.33)))
    y=np.fft.irfft(np.fft.rfft(rng.normal(size=m))*mask,m)
    return (y/max(np.std(y),.001)).astype(np.float32)

def pitched(note,sec,kind,amp):
    t=axis(sec);f=440*2**((note-69)/12);s=tau*f*t
    if kind=='felt':
        # Felt electric piano. Soft onset, differently damped partials, short room.
        y=(np.sin(s)+.34*np.sin(2*s+.03)*np.exp(-t*4)+.20*np.sin(3.006*s)*np.exp(-t*6)+.06*np.sin(5.01*s)*np.exp(-t*10))
        env=(1-np.exp(-95*t))*np.exp(-t*3.5/sec)
    elif kind=='mallet':
        y=np.sin(s)*np.exp(-t*1.2)+.26*np.sin(3.01*s)*np.exp(-t*16)+.14*np.sin(6.9*s)*np.exp(-t*22)
        env=(1-np.exp(-200*t))*np.exp(-t*4/sec)
    elif kind=='bass':
        y=np.sin(s)+.46*np.sin(2*s)*np.exp(-t*2)+.19*np.sin(3*s)*np.exp(-t*5)
        env=(1-np.exp(-t*70))*np.exp(-t*4/sec)
    else:
        y=(np.sin(s+.15*np.sin(t*5))+.28*np.sin(2.002*s)+.11*np.sin(3*s))*.7
        env=(1-np.exp(-6*t))*np.minimum(1,(sec-t)/.38)
    return y*env*amp*np.minimum(1,(sec-t)*90)

def play(at,note,sec,kind,amp,pan=0):
    y=pitched(note,sec,kind,amp)
    put(score,at,y,pan)
    if kind in ('felt','mallet'): put(score,at+.115,y*.16,-pan)

# The opening, the mechanisms and the return each have their own orchestration.
# The three notes follow the short–tall–middle contour of the sales chart.
acts=[(0,49,96,0),(49,102.10,104,1),(102.10,165.9,96,2),
      (165.9,197.94,82,3),(197.94,243.9,100,2),(243.9,272.98,110,1),(272.98,298.83,91,0)]
voicings=[(50,57,62,66,69),(47,54,59,62,66),(43,55,59,62,66),(45,55,61,64,69)]
for start,end,bpm,part in acts:
    start,end=when(start),when(end)
    beat=60/bpm
    for bar,at in enumerate(np.arange(start+.12,end-.4,beat*4)):
        root,fifth,a,b,c=voicings[bar%4]
        for count,which in [(0,root),(2.67,fifth)]:
            if count and (bar%2==0 or part==3): continue
            if at+count*beat<end-.2: play(at+beat*count,which-12,.83,'bass',.075,-.03)
        for count,chord in [(0,(a,b)),(1.67,(b,c)),(3.04,(a,))]:
            if part==3 and count>1: continue
            if part==2 and count==0 and bar%2: continue
            tt=at+count*beat
            if tt>=end-.4: continue
            for j,note in enumerate(chord):
                play(tt+j*.026,note,1.13 if part!=3 else 2.0,'felt',.050 if part!=2 else .040,-.29+j*.28)
        if part in (1,2):
            for count in ([1,3] if part==1 else [1.75,3]):
                tt=at+count*beat
                if tt<end-.2:
                    t=axis(.12);put(score,tt,band(.12,900,5100,(bar%8)+9)*.025*np.exp(-t*36),.32)
        if part==3 and bar%2==0: play(at+.09,a-12,2.75,'bow',.033,.32)
        if part in (0,1) and bar%4 in (0,3):
            for off,step in [(1.08,0),(1.77,7),(3.26,4)]:
                if at+off*beat<end-.5: play(at+off*beat,62+step,.66,'mallet',.046,.29)
# Pauses create contrast at the lid, the empty plot, the blocked write and the last question.
for a,b,lowest in [(15.8,19.75,.22),(37.0,39.8,.33),(80.2,85.4,.35),
                   (110.3,112.9,.43),(181.7,185.0,.35),(230.4,233.32,.19),(292.0,298.8,.25)]:
    lo,hi=int(when(a)*sr),min(n,int(when(b)*sr));u=np.linspace(0,1,hi-lo)
    fade=np.minimum(1,np.minimum(u/.16,(1-u)/.16))
    score[lo:hi]*=(1-(1-lowest)*fade[:,None])
for at in (when(46.5),when(277.3)):
    for dt,p in [(0,62),(.17,69),(.39,66)]: play(at+dt,p,.9,'mallet',.077,.06)

# A quiet continuation of the existing desk motif leaves room for the sign-off.
for at,note,dur,level,pan in [(264.49,54,2.1,.026,-.17),(264.58,62,1.7,.026,.10),
                              (266.21,69,1.38,.019,.19),(267.68,66,1.07,.037,-.07),
                              (267.79,62,.93,.027,.18)]:
    play(at,note,dur,'felt',level,pan)

# A room at the desk, electronics inside, then a separate fan for the warm pool.
for start in range(0,n,sr):
    end=min(n,start+sr);ix=np.arange(start,end);ts=ix/sr
    mix=np.interp(ts,when([0,18,22,68,72,96,103,165,169,196,200,269,273,298.9]),
                          [0,0,.56,.56,0,.34,.92,.92,.30,.3,.68,.92,0,0])
    for ch in (0,1):
        air=band(4,130,1030,51+ch)
        fan=band(5,330,1500,63+ch)
        low=np.sin(tau*113.9*ts+ch*.08)+.38*np.sin(tau*227.8*ts)
        room[start:end,ch]=air[ix%len(air)]*.005+mix*(fan[ix%len(fan)]*.006+low*.005)*(1+.1*np.sin(ts*2))

@lru_cache(None)
def take(name):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(TAKES/(name+'.ogg')),'-ar',str(sr),'-ac','1','-f','f32le','-'])
    y=np.frombuffer(raw,dtype='<f4')
    onset=np.flatnonzero(abs(y)>np.max(abs(y))*.015)
    if len(onset):y=y[max(0,onset[0]-30):]
    return y/max(.01,np.max(abs(y)))

def contact(at,kind,pan,i):
    if kind in ('tap','type','ok','error','write','deny','dock','lid','latch','paper','fold','whoosh','scan','wake','power'):
        sample={'tap':'click_001','type':'chip-lay-1','ok':'confirmation_001','error':'error_004',
                'write':'card-place-2','deny':'card-place-2','dock':'chips-stack-2','lid':'card-place-2','latch':'click_001',
                'paper':'card-slide-1','fold':'card-shove-1','whoosh':'card-slide-6',
                'scan':'click_001','wake':'confirmation_001','power':'card-slide-3'}[kind]
        volume={'tap':.17,'type':.095,'ok':.17,'error':.14,'write':.18,'deny':.22,'dock':.20,'lid':.20,
                'latch':.13,'paper':.17,'fold':.16,'whoosh':.10,'scan':.085,'wake':.13,'power':.10}[kind]
        y=take(sample)*volume
        if kind in ('paper','fold','whoosh'):put(fx,at-min(.22,len(y)/sr*.68),y,pan)
        else:put(fx,at,y,pan)
    if kind in ('deny','dock','lid','write','latch'):
        f={'deny':104,'dock':155,'lid':124,'write':250,'latch':380}[kind]
        t=axis(.32);y=(np.sin(tau*(f*t+1.8*(1-np.exp(-t*12))))*np.exp(-23*t)+
            .27*np.sin(tau*f*2.71*t)*np.exp(-39*t)+.15*band(.32,450,2500,i%12)*np.exp(-47*t))
        put(fx,at,.22*y,pan)
    if kind in ('scan','power','wake'):
        t=axis(.28);sweep={'scan':(750,490),'power':(420,-550),'wake':(350,800)}[kind]
        put(fx,at+.025,.064*np.sin(tau*(sweep[0]*t+sweep[1]*t*t))*np.sin(np.pi*t/.28)**2,pan)
    if kind=='type':
        for j in range(1,4):put(fx,at+[0,.107,.18,.295][j],take('click_001')*(.043+j*.004),pan+.03*j)

def moving_sound(at,kind,pan):
    # Passing the camera, travelling along a wire, and focusing on a cell
    # have different envelopes and destinations in the stereo picture.
    duration={'pan':.58,'in':.36,'release':.32,'flow':.42,'focus':.19,
              'pin':.132,'touch':.105,'wakefan':.82,'settle':.38}[kind]
    t=axis(duration); pos=t/duration
    if kind in ('pan','in','release','flow'):
        crest={'pan':.66,'in':.83,'release':.27,'flow':.68}[kind]
        amp=np.sin(np.pi*.5*np.minimum(1,pos/crest))**1.9*np.cos(np.pi*.5*np.maximum(0,(pos-crest)/(1-crest)))**2
        air=band(duration,310,1900,73)*.038+band(duration,900,4000,26)*(.018+.020*amp)
        start={'pan':190,'in':190,'release':512,'flow':290}[kind]
        stop={'pan':288,'in':510,'release':183,'flow':460}[kind]
        phase=tau*(start*t+(stop-start)*t*t/(2*duration))
        y=amp*(air+.052*np.sin(phase)+.012*np.sin(phase*2))
        offset=duration*crest
    elif kind=='wakefan':
        amp=np.sin(np.pi*pos)**1.4
        y=amp*(.06*band(duration,260,2100,81)+.045*np.sin(tau*(82*t+44*t*t)))
        offset=duration*.45
    elif kind=='settle':
        y=(np.sin(tau*(176*t-.9*np.exp(-t*12)))*.11*np.exp(-t*14)
           +.035*band(duration,600,2400,31)*np.exp(-t*27))*np.minimum(1,t/.008)
        offset=.012
    else:
        hz={'focus':580,'pin':710,'touch':440}[kind]
        y=(np.sin(tau*hz*t)+.26*np.sin(tau*hz*1.998*t))*np.exp(-t*(29 if kind=='focus' else 37))
        y*=.094*np.minimum(1,t/.008)
        offset=.007
    begin=max(0,round((at-offset)*sr));length=min(len(t),n-begin)
    if length<=0:return
    stereo=np.clip(pan+(pos-.5)*(.64 if kind in ('pan','flow') else .12),-.82,.82)
    fx[begin:begin+length,0]+=y[:length]*np.sqrt((1-stereo[:length])*.5)
    fx[begin:begin+length,1]+=y[:length]*np.sqrt((1+stereo[:length])*.5)

events=json.loads((HERE/'声画事件.json').read_text())
# These four contacts in the older film belonged to the animated arms/phone.
events=[e for e in events if e[0] not in (13.67,16.42,17.24,20.16)]
supplement=json.loads((HERE/'镜头音效.json').read_text())
if (HERE/'首段声音定点.json').exists():
    precise=json.loads((HERE/'首段声音定点.json').read_text())
    events=[e for e in events if e[0]>=49]
    supplement=[e for e in supplement if e[0]>=49]+precise
# Sound follows the same file leaving its old setting, crossing the frame,
# and seating in the next object. A short paper contact makes the landing legible.
for old,pan in [(102.10,-.23),(197.94,.12),(272.98,.19)]:
    supplement.extend([[old-.32,'pan',-pan,'镜头随销售网页文件移向下一处'],
                       [old+.79,'touch',pan,'同一文件在接收处落稳']])
combined=[]
lid_times={13.72:(11.80,'hingeDown','屏轴开始前倾'),15.89:(12.83,'hover','悬停留缝'),
           19.82:(15.91,'hingeUp','屏轴重新打开'),83.64:(78.50,'localLid','本机合上后停止'),
           94.13:(87.04,'contactLid','远端继续时本机合盖'),295.84:(261.47,'contactLid','结尾机盖落稳')}
for i,(old,kind,pan,label) in enumerate(sorted(events+supplement)):
    at=float(when(old))
    if old in lid_times:at,kind,label=lid_times[old]
    if kind in ('hingeDown','hingeUp'):
        dur=1.03 if kind=='hingeDown' else 1.14
        t=axis(dur);u=t/dur
        env=np.sin(np.pi*u)**2.4
        # Hinge friction follows angular speed. It falls silent at the hover.
        y=env*(.023*band(dur,190,850,112)+.010*band(dur,760,1800,111)+.014*np.sin(tau*(133*t+12*t*t)))
        put(fx,at,y,pan)
    elif kind=='hover':
        pass
    elif kind in ('contactLid','localLid'):
        t=axis(.20)
        y=np.minimum(1,t/.002)*(.20*np.sin(tau*(110*t+1.1*(1-np.exp(-13*t))))*np.exp(-37*t)
               +.045*band(.20,380,2100,110)*np.exp(-73*t))
        put(fx,at,y,pan)
        if kind=='localLid':contact(at+.035,'power',pan,i)
    elif kind in ('pan','in','release','flow','focus','pin','touch','wakefan','settle'):moving_sound(at,kind,pan)
    else: contact(at,kind,pan,i)
    combined.append(dict(time=round(at,3),original=old,sound=kind,action=label))
(HERE/'实际声音落点.json').write_text(json.dumps(combined,ensure_ascii=False,indent=1))
# Speech-aware gain on the music only. Contacts stay localized and brief.
hop=240
rms=np.sqrt(np.pad(voice**2,(0,(-n)%hop)).reshape(-1,hop).mean(1))
env=np.convolve(np.clip(rms/.09,0,1),np.ones(25)/25,'same')
duck=np.interp(np.arange(n),np.arange(len(env))*hop,env).astype('float32')
fade=np.minimum(1,np.arange(n)/(sr*.23))*np.minimum(1,(n-np.arange(n))/(sr*1.15))
background=(score*(1.53-.38*duck[:,None])+room*1.9+fx*1.16)*fade[:,None]
# Match the bed to this recording's active phrases. This also protects breaths and fillers.
active=voice[np.abs(voice)>max(.011,np.quantile(np.abs(voice),.46))]
target=np.sqrt(np.mean(active**2))*10**(-16.1/20)
background*=np.clip(target/max(.00001,np.sqrt(np.mean(background**2))),.85,1.55)
mix=voice[:,None]*.96+background
def save(file,a):
    with wave.open(str(file),'wb') as w:
        w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(a,-.998,.998)*32767).astype('<i2').tobytes())
save(HERE/'新混音.wav',mix)
save(HERE/'无旁白分轨.wav',background)
print('events',len(combined),'speech/background RMS dBFS',*[round(float(10*np.log10(np.mean(a*a))),1) for a in [voice,background]])
