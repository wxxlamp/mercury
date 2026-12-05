from pathlib import Path
import csv
import subprocess

import numpy as np
import sherpa_onnx

project = Path(__file__).resolve().parents[1]
model = Path('/Users/wxx/Movies/自媒体/20261001/成品/自然完整版/work/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17')
source = project / '原片/BV1y8sA62Ehm.mp4'
rate = 16000
audio = np.frombuffer(subprocess.check_output([
    'ffmpeg','-v','error','-i',str(source),'-vn','-ac','1','-ar',str(rate),'-f','f32le','-'
]), dtype='<f4')
block = 320
windows = audio[:len(audio) // block * block].reshape(-1, block)
levels = np.mean(windows * windows, axis=1)
smoothed = np.convolve(levels, np.ones(9)/9, 'same')
recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=str(model/'model.int8.onnx'), tokens=str(model/'tokens.txt'), language='zh',
    num_threads=3, use_itn=True
)
start = 0
out = project/'审片证据/口播转写.tsv'
with out.open('w', encoding='utf-8') as file:
    writer = csv.writer(file, delimiter='\t', lineterminator='\n')
    writer.writerow(['起点秒','终点秒','口播机器识别（分块边界约值，专名可能误识）'])
    while start < len(audio):
        end = len(audio)
        if end - start > rate*20:
            lo = (start+rate*9)//block
            hi = (start+rate*18)//block
            end = (lo + np.argmin(smoothed[lo:hi]))*block
        stream = recognizer.create_stream()
        stream.accept_waveform(rate, np.ascontiguousarray(audio[start:end]))
        recognizer.decode_stream(stream)
        writer.writerow([f'{start/rate:.2f}',f'{end/rate:.2f}',stream.result.text.strip()])
        file.flush()
        start = end
print(out)

