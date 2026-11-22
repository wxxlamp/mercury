"""Validate the silent master and extract its review frames from the MP4."""
import io
import json
import re
import subprocess

from PIL import Image, ImageDraw
from table_film import FFMPEG, FPS, OUT, ROOT, face, schedule, timestamp

def main():
    plan=schedule()
    movie=OUT/"云端 Agent 为什么需要沙箱.mp4"
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",movie]))
    video,=info["streams"]
    assert (video["codec_type"],video["codec_name"],video["width"],video["height"])==("video","h264",1280,720)
    subprocess.run([FFMPEG,"-v","error","-xerror","-i",movie,"-map","0:v","-f","null","-"],check=True)

    captions=(OUT/"字幕.srt").read_text().strip().split("\n\n")
    spoken=[]
    for i,block in enumerate(captions):
        counter,_,*lines=block.splitlines()
        assert int(counter)==i+1
        spoken.append("".join(lines))
    manuscript="".join(s.strip() for s in (ROOT/"manuscript/script.md").read_text().splitlines()
                       if s.strip() and not re.match(r"^S\d+（",s))
    assert manuscript=="".join(spoken)

    sheet=Image.new("RGB",(1600,1290),"#E9EDF1")
    draw=ImageDraw.Draw(sheet)
    f=cue_index=0
    chosen={"intro":.26,"send":.35,"headers":.72,"test":.97,"cycle":.39,"local":.89,
            "cloud":.96,"clash":.94,"isolate":.96,"boundary":.92,"deny":.77,
            "outside":.41,"inside":.72,"persist":.96,"checkpoint":.89,"pass":.94,
            "gateway":.74,"cold":.66,"pool":.58,"finish":.97}
    for i,(key,title,cues,_) in enumerate(plan):
        frames=sum(count for _,count in cues)
        probe_at=(f+chosen[key]*frames)/FPS
        encoded=subprocess.check_output([FFMPEG,"-v","error","-ss",f"{probe_at:.4f}","-i",movie,
            "-frames:v","1","-vf","scale=400:225:flags=lanczos","-f","image2pipe","-c:v","png","-"])
        x,y=(i%4)*400,(i//4)*258
        sheet.paste(Image.open(io.BytesIO(encoded)),(x,y))
        draw.text((x+12,y+240),f"{int(f/FPS)//60:02}:{int(f/FPS)%60:02}   {title}",font=face(17,True),fill="#192E42",anchor="lm")
        for _,length in cues:
            assert captions[cue_index].splitlines()[1]==f"{timestamp(f)} --> {timestamp(f+length)}"
            cue_index+=1
            f+=length
    assert int(video["nb_frames"])==f
    assert abs(float(video["duration"])-f/FPS)<1/FPS
    sheet.save(OUT/"关键帧.jpg",quality=93,subsampling=0)
    print(f"{len(plan)} 镜，{len(captions)} 条字幕，{f} 帧，{f/FPS:.3f} 秒。全文逐字相符，全片解码成功，仅视频流。")

if __name__=="__main__":
    main()
