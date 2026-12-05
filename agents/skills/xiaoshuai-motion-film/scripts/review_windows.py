"""从已编码的成片取实帧，核对留读和跨镜交接。"""
import argparse
from bisect import bisect_left
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont


FONT = Path(__file__).resolve().parents[1] / "assets/series/素材/得意黑/SmileySans-Oblique.ttf"
KINDS = {"read": "停留读数", "handoff": "跨镜交接"}
COL, FULL_H, DETAIL_H = 544, 306, 210


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"需要有限数字，收到 {value!r}")
    return Fraction(str(value))


def frame_clock(movie):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_entries", "frame=best_effort_timestamp,duration:stream=time_base,duration_ts",
        "-of", "json", str(movie)]))
    if not data.get("streams") or len(data.get("frames", [])) < 3:
        raise ValueError("成片至少需要三个可解码的视频帧")
    stream, frames = data["streams"][0], data["frames"]
    try:
        unit = Fraction(stream["time_base"])
        timestamps = [int(frame["best_effort_timestamp"]) for frame in frames]
    except (KeyError, ValueError, ZeroDivisionError) as error:
        raise ValueError("无法读取视频帧的播放时刻") from error
    ticks = [value - timestamps[0] for value in timestamps]
    if unit <= 0 or any(a >= b for a, b in zip(ticks, ticks[1:])):
        raise ValueError("帧时间戳须严格递增")
    duration = int(frames[-1].get("duration", 0))
    end = ticks[-1] + duration if duration > 0 else int(stream.get("duration_ts", 0))
    if end <= ticks[-1]:
        raise ValueError("无法确定末帧结束时刻")
    return ticks, unit, end


def select_windows(spec, ticks, unit, end, rate):
    windows = spec.get("windows") if isinstance(spec, dict) else None
    if not isinstance(windows, list) or not windows:
        raise ValueError("windows 需要至少一个审片窗口")
    chosen = []
    for i, row in enumerate(windows, 1):
        if not isinstance(row, dict) or row.get("kind") not in KINDS:
            raise ValueError(f"第 {i} 个窗口的 kind 须为 read 或 handoff")
        label = row.get("label")
        if not isinstance(label, str) or not label.strip():
            raise ValueError(f"第 {i} 个窗口需要 label")
        label = " ".join(label.split())
        start, stop = number(row.get("start")) / rate / unit, number(row.get("end")) / rate / unit
        if not 0 <= start < stop <= end:
            raise ValueError(f"窗口「{label}」超出成片时间或起止颠倒")
        first = bisect_left(ticks, start)
        last = bisect_left(ticks, stop) - 1
        if last - first < 2:
            raise ValueError(f"窗口「{label}」在交付速度下不足三帧")
        midpoint = (ticks[first] + ticks[last]) / 2
        after = bisect_left(ticks, midpoint)
        middle = min(range(max(first + 1, after - 1), min(after, last - 1) + 1),
                     key=lambda idx: abs(ticks[idx] - midpoint))
        roi = row.get("roi")
        if roi is not None:
            if not isinstance(roi, list) or len(roi) != 4:
                raise ValueError(f"窗口「{label}」的 roi 需要 [x,y,w,h]")
            x, y, w, h = map(number, roi)
            if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1280 or y + h > 720:
                raise ValueError(f"窗口「{label}」的 roi 超出 1280×720")
        chosen.append((label, row["kind"], (first, middle, last), roi))
    return chosen


def place(sheet, picture, x, y, w, h):
    scale = min(w / picture.width, h / picture.height)
    size = (max(1, round(picture.width * scale)), max(1, round(picture.height * scale)))
    resized = picture.resize(size, Image.Resampling.LANCZOS)
    sheet.paste(resized, (x + (w - size[0]) // 2, y + (h - size[1]) // 2))


def draw_sheet(window, paths, ticks, unit, filename):
    label, kind, indices, roi = window
    sheet = Image.new("RGB", (3 * COL + 4 * 12, 388 + (DETAIL_H + 28 if roi else 0)), "#F6F3EB")
    draw = ImageDraw.Draw(sheet)
    heading = ImageFont.truetype(str(FONT), 25)
    text = ImageFont.truetype(str(FONT), 20)
    heading_text = f"{KINDS[kind]}　{label[:160]}"
    while draw.textlength(heading_text, font=heading) > sheet.width - 55:
        heading_text = heading_text[:-2] + "…"
    draw.text((12, 5), heading_text, font=heading, fill="#243737")
    for col, idx in enumerate(indices):
        x = 12 + col * (COL + 12)
        with Image.open(paths[idx]) as original:
            full = original.convert("RGB")
        if roi:
            rx, ry, rw, rh = roi
            box = (math.floor(rx * full.width / 1280), math.floor(ry * full.height / 720),
                   math.ceil((rx + rw) * full.width / 1280), math.ceil((ry + rh) * full.height / 720))
            detail = full.crop(box)
            ImageDraw.Draw(full).rectangle((box[0], box[1], box[2]-1, box[3]-1),
                                           outline="#EAA516", width=max(2, full.width // COL * 2))
            place(sheet, detail, x, 388, COL, DETAIL_H)
        place(sheet, full, x, 40, COL, FULL_H)
        seconds = float(ticks[idx] * unit)
        draw.text((x, 351), f"{('前', '中', '后')[col]}　{seconds:.3f} s　帧 {idx}", font=text, fill="#243737")
    sheet.save(filename, format="JPEG", quality=92, subsampling=0)


def review(movie: Path, spec_path: Path, rate: float, outdir: Path) -> list[Path]:
    speed = number(rate)
    if speed <= 0:
        raise ValueError("交付倍速必须为正")
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    ticks, unit, end = frame_clock(movie)
    windows = select_windows(spec, ticks, unit, end, speed)
    wanted = sorted({idx for _, _, indices, _ in windows for idx in indices})
    select = "+".join(f"eq(n,{idx})" for idx in wanted)
    outdir.mkdir(parents=True, exist_ok=True)
    index = outdir / "逐镜索引.md"
    pictures = []
    with TemporaryDirectory(dir=outdir) as tmp:
        stage = Path(tmp)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(movie),
                        "-map", "0:v:0", "-vf", f"select='{select}'", "-frames:v", str(len(wanted)),
                        "-fps_mode", "passthrough", "-threads", "1", str(stage / "%07d.png")], check=True)
        paths = {idx: stage / f"{seq:07d}.png" for seq, idx in enumerate(wanted, 1)}
        if not all(p.is_file() for p in paths.values()):
            raise ValueError("未取得全部指定帧")
        lines = ["# 逐镜索引", "", f"成片 {movie.name}，交付倍速 {rate:g}×。图中时间为成片播放秒数，首帧编号为 0。",
                 "", "停留读数时逐幅辨认同一项结果；跨镜时比较物件身份、位置、方向和大小。带声连看窗口前后两句，核对接触声与读数落点。"]
        for i, window in enumerate(windows, 1):
            label, kind, indices, roi = window
            shot = stage / "sheet.jpg"
            draw_sheet(window, paths, ticks, unit, shot)
            ident = hashlib.sha256(shot.read_bytes()).hexdigest()[:12]
            dest = outdir / f"{i:02d}-{kind}-{ident}.jpg"
            shot.replace(dest)
            pictures.append(dest)
            lines += ["", f"## {i}　{label}", "", f"[{KINDS[kind]}对照图]({dest.name})", "",
                      " → ".join(f"{float(ticks[n]*unit):.3f} 秒（帧 {n}）" for n in indices)]
            if roi:
                lines.append(f"\n黄色边框标出下排局部，逻辑坐标 {roi}")
        page = stage / "index.md"
        page.write_text("\n".join(lines) + "\n", encoding="utf-8")
        page.replace(index)
    return [index, *pictures]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("spec", type=Path)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--rate", type=float, default=1.25)
    args = parser.parse_args()
    try:
        print(review(args.movie, args.spec, args.rate, args.outdir)[0])
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"审片窗口：{error}\n")

