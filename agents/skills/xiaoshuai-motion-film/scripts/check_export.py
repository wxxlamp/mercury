"""核对小帅系列渲染器的实际 MP4、SRT 和原速时间轴。"""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import subprocess


def probe(path):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                                   "-of", "json", str(path)])
    return json.loads(raw)


def stamp_ms(value):
    parts = re.fullmatch(r"(\d+):(\d{2}):(\d{2}),(\d{3})", value)
    if not parts:
        raise ValueError(f"无效的字幕时码 {value}")
    h, m, s, ms = map(int, parts.groups())
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def verify(project, rate):
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("倍速必须为正数")
    standard = (project / "project.json").is_file()
    source = project / ("src" if standard else "工程")
    delivery = project / ("exports" if standard else "交付")
    base = delivery / f"成片_{rate:g}倍速"
    movie = Path(str(base) + ".mp4")
    spec = json.loads((source / "时间轴.json").read_text())
    lines = Path(str(base) + ".srt").read_text(encoding="utf-8-sig").strip().split("\n\n")
    meta = probe(movie)
    video = next(s for s in meta["streams"] if s["codec_type"] == "video")
    audio = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    fps = Fraction(video["avg_frame_rate"])
    if (video["width"], video["height"], fps, audio["channels"]) != (1920, 1080, 50, 2):
        raise ValueError("画幅、帧率或音轨不符合本系列导出设置")
    source_duration = float(probe((project / "audio" if standard else source) / "混音.wav")["format"]["duration"])
    frame_count = int(video["nb_frames"])
    if abs(frame_count - source_duration / rate * fps) > 0.51:
        raise ValueError("源混音与导出帧数的倍速关系异常")
    if abs(float(audio["duration"]) - frame_count / fps) > 0.022:
        raise ValueError("音画时长相差超过约一帧")
    cues = spec["cues"]
    if not cues or len(lines) != len(cues):
        raise ValueError("时间轴与导出字幕条数不一致")
    frames = []
    for number, (cue, block) in enumerate(zip(cues, lines), 1):
        fields = block.splitlines()
        if len(fields) != 3 or fields[0] != str(number):
            raise ValueError(f"第 {number} 条字幕未按一句一行写出")
        a, b = cue["a"] / rate, cue["b"] / rate
        times = fields[1].split(" --> ")
        if len(times) != 2 or any(abs(stamp_ms(s) - t * 1000) > 0.51 for s, t in zip(times, (a, b))):
            raise ValueError(f"第 {number} 条字幕未对齐交付倍速")
        if re.sub(r"[【】]", "", cue["text"]) != fields[2] or not re.search("【[^【】]+】", cue["text"]):
            raise ValueError(f"第 {number} 条字幕的文字或重点标记异常")
        first, last = max(0, math.ceil(a * fps - 1e-8)), min(frame_count - 1, math.ceil(b * fps - 1e-8) - 1)
        if first > last:
            raise ValueError(f"第 {number} 条字幕在交付速度下没有可见帧")
        frames.append((first + last) // 2)

    # Decode once; inspect the subtitle band on one encoded frame per cue.
    expr = "+".join(f"eq(n,{n})" for n in frames)
    vf = f"select='{expr}',crop=1920:102:0:976,scale=480:26:flags=area"
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(movie),
                                   "-map", "0:v:0", "-vf", vf, "-fps_mode", "passthrough",
                                   "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1",
                                   "-map", "0:a:0", "-f", "null", "-"])
    stride = 480 * 26 * 3
    if len(raw) != stride * len(frames):
        raise ValueError("抽取字幕实帧数量异常")
    for i in range(len(frames)):
        band = raw[i * stride:(i + 1) * stride]
        count = sum(abs(r - 255) < 28 and abs(g - 209) < 26 and abs(b - 98) < 26
                    for r, g, b in zip(band[0::3], band[1::3], band[2::3]))
        if count < 15:
            raise ValueError(f"第 {i + 1} 条字幕的实帧未检出黄底色，请查看该句")
    print(f"{frame_count} 帧，{float(frame_count / fps):.2f} 秒，{len(cues)} 条字幕时码及黄底色抽查通过，音视频解码通过")
    windows = source / "审片窗口.json"
    if windows.is_file():
        from review_windows import review

        output = (project / "review" if standard else delivery) / f"镜头审看_{rate:g}倍速"
        review(movie, windows, rate, output)
        print(f"镜头实帧对照图已写入 {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("rate", nargs="?", type=float, default=1.25)
    args = parser.parse_args()
    verify(args.project.resolve(), args.rate)
