"""python -B klip.py video word_timestamps.json aday.json cikti [--uret N] [--kisi kisi.json]"""
import argparse,json,math,subprocess
from pathlib import Path

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
def plan(words, candidates, duration):
    ranked=[]
    for c in candidates:
        i,j=c["ilk"],c["son"]
        if not 0<=i<=j<len(words):
            raise ValueError("Word range")
        points=c["puan"]
        if len(points)!=5 or any(type(x)!=int or not 0<=x<=5 for x in points):
            raise ValueError("Five scores from 0 to 5 are required")
        if not c.get("gerekce") or c.get("bagimsiz") is not True:
            continue
        a,b=words[i]["span"]["start"],words[j]["span"]["end"]
        prev=words[i-1]["span"]["end"] if i else 0
        nxt=words[j+1]["span"]["start"] if j+1<len(words) else duration
        if not 0<=prev<=a<b<=nxt or b>duration:
            raise ValueError("Overlapping times: listen and correct them")
        start=max(0,a-120,(prev+a)//2)
        end=min(duration,b+180,(b+nxt)//2)
        ranked.append({**c,"bas_ms":start,"son_ms":end,"toplam":sum(points)*4,
                       "metin":" ".join(w["text"] for w in words[i:j+1])})
    selected=[]
    for c in sorted(ranked,key=lambda x:-x["toplam"]):
        if all(c["ilk"]>x["son"] or x["ilk"]>c["son"] for x in selected):
            selected.append(c)
    return selected
def yuz_odak(kisi,c,w,h):
    # the crop window sits on the median of the face and stays fixed; stops if the face leaves the window
    yuz=[p for p in kisi["yuz"] if c["bas_ms"]/1000-.3<=p["t"]<=c["son_ms"]/1000+.3]
    if not yuz:
        raise ValueError("No face measurement in this range")
    s=max(1080/w,1920/h)
    odak=[]
    for tam,pen,a,b in ((w*s,1080,"x","w"),(h*s,1920,"y","h")):
        orta=sorted(p[a]+p[b]/2 for p in yuz)[len(yuz)//2]*tam
        bas=min(max(0,orta-pen*(.5 if a=="x" else .4)),tam-pen)
        if any(p[a]*tam<bas-1 or (p[a]+p[b])*tam>bas+pen+1 for p in yuz):
            raise ValueError("The face does not fit a fixed frame; split the clip into shots or remove the focus")
        odak.append(bas/(tam-pen) if tam-pen>1 else .5)
    return odak
def render(src,out,words,c):
    a,b=c["bas_ms"],c["son_ms"]
    vf="scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
    if "odak" in c:
        x,y=c["odak"]
        if not (0<=x<=1 and 0<=y<=1):
            raise ValueError("Focus must be 0 to 1")
        vf=f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-ow)*{x}:(ih-oh)*{y}"
    cmd=["ffmpeg","-v","error","-nostdin","-n","-ss",str(a/1000),"-i",str(src),"-t",str((b-a)/1000),
         "-map","0:v:0","-map","0:a:0","-vf",vf+",setsar=1,fps=30","-af","afade=t=in:d=0.01,afade=t=out:st="+str(max(0,(b-a)/1000-.015))+":d=0.015",
         "-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out)]
    subprocess.run(cmd,check=True)
    info=probe(out)
    if (abs(float(info["format"]["duration"])-(b-a)/1000)>.12 or
        not any(s.get("width")==1080 and s.get("height")==1920 for s in info["streams"]) or
        not any(s["codec_type"]=="audio" for s in info["streams"])):
        raise ValueError("The clip could not be verified")
    def stamp(t):
        h,r=divmod(t,3600000)
        m,r=divmod(r,60000)
        return f"{h:02}:{m:02}:{r//1000:02},{r%1000:03}"
    with out.with_suffix(".srt").open("x",encoding="utf8") as f:
        for n,k in enumerate(range(c["ilk"],c["son"]+1,3),1):
            g=words[k:min(k+3,c["son"]+1)]
            print(n,stamp(g[0]["span"]["start"]-a)+" --> "+stamp(g[-1]["span"]["end"]-a),
                  " ".join(w["text"] for w in g),"",sep="\n",file=f)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ["video","words","aday","out"]:
        p.add_argument(key,type=Path)
    p.add_argument("--uret",type=int,default=0)
    p.add_argument("--kisi",type=Path)
    args=p.parse_args()
    # Accepts edit times (transcript.json) as well as WhisperX source times.
    words=[w if "span" in w else {"text":w["text"],"span":{"start":w["start"],"end":w["end"]}}
           for w in read(args.words)["words"]]
    result=plan(words,read(args.aday),round(float(probe(args.video)["format"]["duration"])*1000))
    for c in result:
        if c.get("odak")=="yuz":
            if not args.kisi:
                raise SystemExit("--kisi is required for odak: yuz")
            v=next(s for s in probe(args.video)["streams"] if s["codec_type"]=="video")
            c["odak"]=yuz_odak(read(args.kisi),c,v["width"],v["height"])
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/"plan.json").open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    for n,c in enumerate(result[:max(0,args.uret)],1):
        render(args.video,args.out/f"short-{n:02}.mp4",words,c)
    print(len(result),"independent candidates")
