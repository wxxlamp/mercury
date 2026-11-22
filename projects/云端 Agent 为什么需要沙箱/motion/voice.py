"""Build frame-aligned Mandarin narration and captions from the approved manuscript."""
import hashlib
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

MOTION = Path(__file__).resolve().parent
FILM = MOTION.parent
CACHE = MOTION / "node_modules/.render-tmp/film"
FPS = 30
RATE = 48000
SAMPLES = RATE // FPS
TITLES = ["从一张销售表开始", "关掉电脑还能做完吗", "模型和程序怎样合作",
          "谁在接着干活", "两个同名的看板", "程序能动到哪里", "循环放在哪里",
          "明天怎样接着做", "怎样读到今天的销量", "让新任务少等一会儿", "谁交付了网页"]


def manuscript():
    chapters = [{"id": "intro", "text": []}]
    for line in (FILM / "manuscript/script.md").read_text().splitlines():
        if match := re.fullmatch(r"(S\d+)（.+）", line.strip()):
            chapters.append({"id": match[1], "text": []})
        elif line.strip():
            chapters[-1]["text"].append(line.strip())
    return chapters


def phrases(paragraph):
    group = ""
    for piece in re.findall(r"[^，。？！：；]+[，。？！：；]?", paragraph):
        if group and len(group + piece) > 27:
            yield group
            group = ""
        group += piece
        if group.endswith(("。", "？", "！")) or len(group) >= 18:
            yield group
            group = ""
    if group:
        yield group


def voice(text):
    key = hashlib.sha256(("Tingting/215/" + text).encode()).hexdigest()[:20]
    target = CACHE / (key + ".wav")
    if not target.exists():
        aiff = target.with_suffix(".aiff")
        subprocess.run(["say", "-v", "Tingting", "-r", "215", "-o", str(aiff), text], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(aiff),
                        "-ar", str(RATE), "-ac", "1", str(target)], check=True)
    with wave.open(str(target)) as audio:
        data = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
    audible = np.flatnonzero(np.abs(data.astype(float)) > 110)
    if not len(audible):
        target.unlink(missing_ok=True)
        raise ValueError(f"Empty speech for {text}")
    return data[max(0,audible[0]-960):audible[-1]+1921]


def stamp(frame):
    ms = round(frame * 1000 / FPS)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def build():
    CACHE.mkdir(parents=True, exist_ok=True)
    (FILM / "audio").mkdir(exist_ok=True)
    (FILM / "delivery").mkdir(exist_ok=True)
    scenes, subtitles = [], []
    cursor = 0
    with wave.open(str(CACHE / "narration.wav"), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for chapter, title in zip(manuscript(), TITLES, strict=True):
            scene = dict(id=chapter["id"], title=title, start=cursor, cues=[])
            out.writeframes(bytes(10*SAMPLES*2))
            cursor += 10
            for para in chapter["text"]:
                lines = list(phrases(para))
                assert "".join(lines) == para
                for line in lines:
                    data = voice(line)
                    duration = (len(data)+SAMPLES-1)//SAMPLES
                    gap = 7 if line.endswith(("？","。","！")) else 3
                    start, end = cursor, cursor+duration
                    scene["cues"].append(dict(text=line, start=start, end=end))
                    subtitles.append(f"{len(subtitles)+1}\n{stamp(start)} --> {stamp(end)}\n{line}\n")
                    out.writeframes(data.tobytes())
                    out.writeframes(bytes(((duration+gap)*SAMPLES-len(data))*2))
                    cursor = end+gap
            hold = 34 if chapter["id"] == "S09" else 8
            out.writeframes(bytes(hold*SAMPLES*2))
            cursor += hold
            scene["end"] = cursor
            scenes.append(scene)
            print(chapter["id"], round((cursor-scene["start"])/FPS,1), flush=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(CACHE/"narration.wav"),
                    str(FILM/"audio/普通话旁白.flac")],check=True)
    (MOTION/"src/timing.json").write_text(json.dumps(scenes,ensure_ascii=False,indent=2)+"\n")
    (FILM/"delivery/云端 Agent 为什么需要沙箱.srt").write_text("\n".join(subtitles))


if __name__ == "__main__":
    build()
