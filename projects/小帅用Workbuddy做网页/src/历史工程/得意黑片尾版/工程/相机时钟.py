"""让旁白词位驱动镜头，抹平相邻词间逐段插值的速度折痕。"""
import json
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parent
base=json.loads((D/'时钟.json').read_text())
knots=np.array(base['pairs']);length=base['duration']
time=np.linspace(0,length,round(length*100)+1)
old=np.interp(time,knots[:,0],knots[:,1])
events=json.loads((D/'动作词实测.json').read_text())
word_raw=np.array([x['old'] for x in events])
word_time=np.interp(word_raw,knots[:,1],knots[:,0])
# Low-pass the time warp rather than the visible object. The number and pointer
# meet exactly because all object positions still use the same single scene time.
for width in [.135,.115,.095,.075,.055]:
    sigma=width/(time[1]-time[0])
    radius=int(np.ceil(4*sigma))
    weights=np.exp(-.5*(np.arange(-radius,radius+1)/sigma)**2)
    smooth=np.convolve(np.pad(old,(radius,radius),mode='edge'),weights/weights.sum(),mode='valid')
    # Anchor the first and last exposures, where no preceding/following time exists.
    smooth-=smooth[0]*np.exp(-time/.20)
    smooth+=(old[-1]-smooth[-1])*np.exp(-(length-time)/.20)
    assert np.all(np.diff(smooth)>0)
    offsets=np.interp(word_raw,smooth,time)-word_time
    if max(abs(offsets))<.115:break
pairs=np.column_stack((time,smooth)).round(6).tolist()
out=dict(duration=length,pairs=pairs,filterSeconds=width,maximumWordOffset=float(max(abs(offsets))))
(D/'运镜时钟.json').write_text(json.dumps(out,separators=(',',':')))
print(f'相机速度平滑 {width:.3f}s，动作词与旁白相差最多 {max(abs(offsets)):.3f}s')
