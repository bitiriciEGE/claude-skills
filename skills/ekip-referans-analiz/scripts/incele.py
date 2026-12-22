"""Extracts cut candidates, silences and sample frames from a source video.
Usage: python -B incele.py <video> <new_output_folder>"""
import re, json, statistics, subprocess, sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
src=src.resolve(strict=True)
dst.mkdir(parents=True,exist_ok=False)
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(src)]))
duration=float(meta["format"]["duration"])
video=next(s for s in meta["streams"] if s["codec_type"]=="video")
audio=any(s["codec_type"]=="audio" for s in meta["streams"])
def run(*opts):
    return subprocess.run(["ffmpeg","-nostdin","-n","-hide_banner","-i",str(src),*opts],capture_output=True,check=True).stderr.decode(errors="replace")
log=run("-vf",r"scale=320:-2,select=gt(scene\,0.30),showinfo",*(["-af","silencedetect=n=-35dB:d=0.28"] if audio else []),"-f","null","-")
cuts=sorted({float(t) for t in re.findall(r"pts_time:([0-9.]+)",log) if 0<float(t)<duration})
lengths=[round(y-x,3) for x,y in zip([0]+cuts,cuts+[duration])]
data=dict(sure=duration,boyut=[video["width"],video["height"]],ses=audio,kesim_adaylari=cuts,
          ilk_uc_sn=[x for x in cuts if x<3],medyan_plan_sn=statistics.median(lengths),
          sessizlik=[(k,float(t)) for k,t in re.findall(r"silence_(start|end): ([0-9.]+)",log)])
(dst/"olcum.json").write_text(json.dumps(data,indent=2),encoding="utf8")
for tag,step,limit in [("acilis",.5,min(3,duration)),("genel",max(duration/16,.1),duration)]:
    run("-t",str(limit),"-vf",f"fps=1/{step}:round=up,scale=256:-2,tile=4x4:padding=4","-frames:v","1",str(dst/(tag+".jpg")))
run("-vf","scale=-2:360","-c:v","libx264","-pix_fmt","yuv420p","-b:v","450k","-maxrate","550k","-bufsize","1M",
    "-force_key_frames","expr:gte(t,n_forced*100)","-c:a","aac","-b:a","64k","-f","segment","-segment_time","100",
    "-segment_format_options","movflags=+faststart","-reset_timestamps","1",str(dst/"izle-%03d.mp4"))
if any(p.stat().st_size>10000000 for p in dst.glob("izle-*.mp4")):
    raise SystemExit("Compress the large part again before watching")
print(data["medyan_plan_sn"],"s median shot")
