"""Joins two clips with sound, with separate cut points for picture and sound (J/L cut)."""
import argparse, json, math, subprocess
from pathlib import Path
from fractions import Fraction

def bilgi(path):
    data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))
    v,a=[next((s for s in data["streams"] if s["codec_type"]==kind),None) for kind in ("video","audio")]
    if not v or not a:
        raise ValueError("Both inputs need sound and picture")
    if abs(float(v.get("start_time",0))-float(a.get("start_time",0)))>.045:
        raise ValueError("Align the starts of sound and picture first")
    return v,min(float(s["duration"]) for s in (v,a))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ["ilk","ikinci","cikti"]:
        p.add_argument(key,type=Path)
    p.add_argument("--a",required=True,type=float,help="second at which picture A ends")
    p.add_argument("--b",required=True,type=float,help="second at which picture B starts")
    p.add_argument("--tip",required=True,choices=["J","L"])
    p.add_argument("--ms",required=True,type=int)
    p.add_argument("--plan",action="store_true")
    x=p.parse_args()
    va,da=bilgi(x.ilk)
    vb,db=bilgi(x.ikinci)
    fps=Fraction(va["avg_frame_rate"])
    if any(va[k]!=vb[k] for k in ("width","height","sample_aspect_ratio","avg_frame_rate")) or fps<=0:
        p.error("Bring both clips to the same size, pixel ratio and constant frame rate first")
    a,b=[round(t*fps)/float(fps) for t in (x.a,x.b)]
    d=x.ms/1000*(-1 if x.tip=="J" else 1)
    if x.ms<=0 or not (0<a<=da and 0<=b<db and 0<a+d<=da and 0<=b+d<db):
        p.error("Invalid cut or not enough spare sound. J needs source before B, L needs source after A.")
    print(json.dumps(dict(tip=x.tip,goruntu=a,ses=a+d,ikinci_goruntu=b,ikinci_ses=b+d,sure=a+db-b)))
    if x.plan:
        return
    if x.cikti.suffix.lower()!=".mp4" or x.cikti.exists():
        p.error("Give a new MP4 path")
    # Apply the same offset to both sound borders, so lip sync is kept within A and B.
    chains=[]
    for i,start,end in [(0,0,a),(1,b,db)]:
        sa,ea=(0,a+d) if i==0 else (b+d,db)
        fade=min(.008,(ea-sa)/3)
        f=f"out:st={ea-sa-fade:.7f}" if i==0 else "in:st=0"
        chains.extend([f"[{i}:v:0]setpts=PTS-STARTPTS,trim=start={start}:end={end},setpts=PTS-STARTPTS[v{i}]",
             f"[{i}:a:0]asetpts=PTS-STARTPTS,atrim=start={sa}:end={ea},asetpts=PTS-STARTPTS,aresample=48000,afade=t={f}:d={fade:.7f}[a{i}]"])
    chains.extend(["[v0][v1]concat=n=2:v=1:a=0[v]","[a0][a1]concat=n=2:v=0:a=1[a]"])
    subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-i",str(x.ilk),"-i",str(x.ikinci),
                    "-filter_complex",";".join(chains),"-map","[v]","-map","[a]","-c:v","libx264",
                    "-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(x.cikti)],check=True)
    if abs(bilgi(x.cikti)[1]-(a+db-b))>max(.06,1.5/float(fps)):
        raise ValueError("Check the output duration")
if __name__=="__main__":
    main()
