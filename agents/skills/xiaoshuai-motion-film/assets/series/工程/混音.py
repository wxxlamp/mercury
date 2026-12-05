"""把旁白、配乐、环境与逐个动作的声音落在同一条 1× 时间线上。"""
from pathlib import Path
import json,math,subprocess,wave
import numpy as np
here=Path(__file__).resolve().parent
sr=48000
def read(path,channels):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar',str(sr),'-ac',str(channels),'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,channels)
def lay(bus,clip,start,gain=1):
    if start<0:raise ValueError('声音入点不能为负数')
    end=min(len(bus),start+len(clip))
    if end>start:bus[start:end]+=clip[:end-start]*gain
def main():
    config=json.loads((here/'声音.json').read_text());voice=read(here.parent/'audio/旁白.wav',1);n=len(voice)
    music,room,fx=[np.zeros((n,2),np.float32) for _ in range(3)]
    if config.get('music'):
        lay(music,read(here/config['music'],2),0,10**(config.get('musicDb',-14)/20))
    if config.get('room'):
        lay(room,read(here/config['room'],2),0,10**(config.get('roomDb',-22)/20))
    for e in config['events']:
        sample=read(here/e['file'],1)
        pan=float(e.get('pan',0))
        if not -1<=pan<=1 or not 0<=e['at']<n/sr:raise ValueError(e)
        stereo=np.array([math.sqrt((1-pan)/2),math.sqrt((1+pan)/2)],np.float32)
        lay(fx,sample*stereo,round(e['at']*sr),10**(e.get('db',-16)/20))
    hop=480
    blocks=np.pad(voice[:,0]**2,(0,(-n)%hop)).reshape(-1,hop).mean(1)
    window=min(25,len(blocks))
    envelope=np.convolve(np.clip(np.sqrt(blocks)/.08,0,1),np.ones(window)/window,'same')
    duck=np.interp(np.arange(n),np.arange(len(envelope))*hop,envelope).astype(np.float32)
    mix=voice+music*(1-.45*duck[:,None])+room+fx
    # Preserve headroom before final loudness normalization.
    mix*=min(1,.96/max(.001,float(np.abs(mix).max())))
    filters='loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,apad,atrim=end_sample='+str(n)
    temp=here.parent/'audio/混音.work.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','pipe:0','-af',filters,'-c:a','pcm_s24le',str(temp)],input=mix.astype('<f4').tobytes(),check=True)
    temp.replace(here.parent/'audio/混音.wav')
if __name__=='__main__':main()

