"""Mix the narration, score and foley, then mux the rendered picture and chapter markers."""
import argparse
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

MOTION = Path(__file__).resolve().parent
FILM = MOTION.parent
SOUND = MOTION/"public/sound"
WORK = MOTION/"node_modules/.render-tmp/film"
MIX = MOTION/"public/film/混音.m4a"
TITLE = "云端 Agent 为什么需要沙箱"
FPS, RATE = 30, 48000
SAMPLES = RATE // FPS
timeline = json.loads((MOTION/"src/timing.json").read_text())
edit = json.loads((MOTION/"src/film-edit.json").read_text())


def run(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True)


def samples(path):
    buffer = subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-ac","1",
                                      "-ar",str(RATE),"-f","f32le","-"])
    return np.frombuffer(buffer,dtype="<f4")


def cue_frame(scene, u):
    starts = [c["start"] for c in scene["cues"]] + [scene["end"]]
    return np.interp(u, np.arange(len(starts)), starts)


def source_frame(scene, source):
    cues, frames = np.array(edit[scene["id"]]).T
    return cue_frame(scene, np.interp(source,frames,cues))


def score():
    # Pad and pluck stems keep time across scenes. All levels below are linear
    # amplitudes, applied before final loudness normalization.
    frames = timeline[-1]["end"]
    voice = samples(FILM/"audio/普通话旁白.flac")
    assert len(voice) == frames*SAMPLES
    foley = {k:samples(SOUND/(k+".ogg")) for k in
             ["click_001","confirmation_001","error_004"]}
    rng = np.random.default_rng(22)
    t = np.arange(round(.22*RATE))/RATE
    foley["lid"] = (.32*np.sin(2*np.pi*116*t)*np.exp(-t*31) +
                    .15*rng.normal(size=len(t))*np.exp(-t*98))*np.minimum(1,t/.003)
    output = voice.copy()*.83
    pad_level = np.zeros(frames, dtype=np.float32)
    pulse_level = np.zeros(frames, dtype=np.float32)
    per_scene = {
        "intro":(.12,.047),"S01":(.10,.035),"S02":(.12,.055),
        "S03":(.09,.038),"S04":(.10,.042),"S001":(.085,.014),
        "S05":(.09,.020),"S06":(.09,.027),"S07":(.095,.018),
        "S08":(.10,.046),"S09":(.13,.046),
    }
    events = {"S01":[(1.6,"click_001"),(3.69,"lid")],"S03":[(2.77,"lid"),(8.25,"lid")],
              "S001":[(12.05,"error_004")],"S05":[(4.46,"click_001"),(10.52,"click_001")],
              "S06":[(12.02,"click_001")],"S07":[(9.42,"confirmation_001")],
              "S08":[(6.57,"confirmation_001")],"S09":[(2.50,"click_001")]}
    def add(frame, name):
        x = round(frame)*SAMPLES
        clip = foley[name]
        gain = .36 if name=="lid" else .18
        output[x:x+len(clip)] += clip*gain
    for scene in timeline:
        sid=scene["id"]
        a,b=scene["start"],scene["end"]
        pad_level[a:b],pulse_level[a:b]=per_scene[sid]
        for u,name in events.get(sid,[]):
            add(cue_frame(scene,u),name)
        if sid=="S02":
            for src in [600,990]:
                add(source_frame(scene,src),"click_001")
            pulse_level[round(source_frame(scene,600)):round(source_frame(scene,825))]=0
        if sid=="S04":
            for src in [43,90,204,235,287]:
                add(source_frame(scene,src),"confirmation_001")
        quiet = {"S01":(3,5),"S03":(2.3,4.6),"S06":(7.8,9),"S08":(8,11),"S09":(0,1.8)}
        if sid in quiet:
            low,high=(round(cue_frame(scene,u)) for u in quiet[sid])
            pulse_level[low:high]=0
        if sid=="S09":
            pad_level[a:round(cue_frame(scene,1.8))]=.025
    for levels, name in [(pad_level,"持续音"),(pulse_level,"拨奏")]:
        levels[:50]*=np.linspace(0,1,50)
        levels[-65:]*=np.linspace(1,0,65)
        levels=np.convolve(levels,np.ones(17)/17,mode="same")
        stem=samples(SOUND/(name+".wav"))
        for start in range(0,len(output),len(stem)):
            n=min(len(stem),len(output)-start)
            gain=np.interp((np.arange(n)+start)/SAMPLES,np.arange(frames),levels)
            output[start:start+n] += stem[:n]*gain
    with wave.open(str(WORK/"mix.wav"),"wb") as wav:
        wav.setparams((1,2,RATE,0,"NONE","not compressed"))
        wav.writeframes((np.clip(output,-.99,.99)*32767).astype("<i2").tobytes())
    MIX.parent.mkdir(parents=True,exist_ok=True)
    run("-i",WORK/"mix.wav","-af","loudnorm=I=-16:TP=-1.5:LRA=9","-ar",RATE,
        "-c:a","aac","-b:a","160k",MIX)


def mux():
    meta = WORK/"chapters.ffmeta"
    lines=[";FFMETADATA1","title="+TITLE]
    for s in timeline:
        lines.extend(["[CHAPTER]","TIMEBASE=1/30",f"START={s['start']}",f"END={s['end']}",
                      "title="+s["title"]])
    meta.write_text("\n".join(lines)+"\n")
    run("-i",WORK/"picture.mp4","-i",MIX,"-i",meta,"-map","0:v","-map","1:a",
        "-map_metadata","2","-map_chapters","2","-c","copy","-metadata:s:a:0","language=zho",
        "-movflags","+faststart",FILM/"delivery"/(TITLE+".mp4"))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("step",choices=["score","mux"])
    args=parser.parse_args()
    (score if args.step=="score" else mux)()
