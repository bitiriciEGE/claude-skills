"""Ranks takes that were listened to; suggests cuts for complete alternatives within one recording.
Usage: python -B deneme.py <takes.json> <new_cuts.json>"""
import json,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
groups=json.loads(src.read_text(encoding="utf-8-sig"))
cuts=[]
ranges=[]
for group in groups:
    valid=[]
    for t in group:
        a,b=t["bas"],t["son"]
        if not 0<=a<b or any(a<y and b>x for x,y in ranges):
            raise ValueError("Ranges must not overlap")
        ranges.append((a,b))
        if t["durum"] not in ("tam","yarim","gecersiz") or not t["neden"]:
            raise ValueError("State the reason for the decision")
        if t["durum"]=="tam":
            p=t["puan"]
            if len(p)!=3 or any(type(x)!=int or not 0<=x<=5 for x in p):
                raise ValueError("Clarity, naturalness, continuity: 0 to 5")
            valid.append((2*p[0]+2*p[1]+p[2],a,t))
    if not valid:
        raise ValueError("No complete and correct take")
    best=max(valid)[2]
    print("Keep:",best["bas"],best["son"])
    for t in group:
        if t is not best:
            cuts.append(dict(bas=t["bas"],son=t["son"],neden=t["neden"]+" / chosen "+str(best["bas"])))
with dst.open("x",encoding="utf8") as f:
    json.dump(sorted(cuts,key=lambda t:t["bas"]),f,ensure_ascii=False,indent=2)
