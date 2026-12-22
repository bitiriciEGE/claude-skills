"""Independent ambience and effect sounds tied to a scene border (audio bridges). Times in ms."""
import math, wave, re, shutil

def ekle(isdir,video,scenes,rows):
    clips=[]
    ids=[s["id"] for s in scenes]
    seen=set()
    for i,r in enumerate(rows):
        k=ids.index(r["hedef"])
        if k==0 or k in seen:
            raise ValueError("Choose one bridge per inner border")
        seen.add(k)
        left,right=scenes[k-1]["edit"],scenes[k]["edit"]
        t=right["start"]
        if left["end"]!=t:
            raise ValueError("The scenes must be adjacent")
        name=r["wav"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\.wav",name):
            raise ValueError("Only the name of a local WAV file")
        src=isdir/"kopru"/name
        if not src.is_file():
            if name not in ("kayma.wav","ding.wav","muhur.wav","pop.wav","tik.wav","tus.wav","hata.wav"):
                raise FileNotFoundError(src)
            src=video/"assets"/"foley"/name
        with wave.open(str(src),"rb") as f:
            length=1000*f.getnframes()/f.getframerate()
        d=r["ms"]
        vol=r.get("ses",.10)
        if r["tip"] not in ("J","L") or type(d)!=int or not 0<d<length or not 0<vol<=1:
            raise ValueError("tip must be J/L, ms positive and shorter than the WAV, ses in (0,1]")
        start=t-d if r["tip"]=="J" else t+d-length
        if start<left["start"] or start+length>right["end"]:
            raise ValueError("The bridge reaches beyond the neighbouring scenes")
        dst=video/"assets"/f"kopru-{i}.wav"
        shutil.copyfile(src,dst)
        clips.append(f'      <audio id="kopru-{i}" class="clip" src="assets/{dst.name}" data-start="{start/1000:.6f}" data-duration="{length/1000:.6f}" data-track-index="{7+i}" data-volume="{vol:.4f}"></audio>')
    return clips
