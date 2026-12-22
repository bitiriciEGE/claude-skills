"""Checks the style catalogue, builds the gallery and compiles the styles for HyperFrames."""
import json, re, sys, html
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DOKU = dict(duz="none", nokta="radial-gradient(currentColor 1.3px,transparent 1.6px)",
             cizgi="linear-gradient(currentColor 1px,transparent 1px)")
DOKU["kare"] = DOKU["cizgi"]+",linear-gradient(90deg,currentColor 1px,transparent 1px)"
H = dict(damga={"scale":1.28,"rotation":-7}, iz={"clipPath":"inset(0 100% 0 0)"},
         ayir={"xPercent":-25,"rotation":4}, yirt={"clipPath":"polygon(0 0,0 0,0 100%,0 100%)"},
         yuksel={"yPercent":32}, perde={"clipPath":"inset(0 0 100% 0)"})
def oku(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def katalog():
    data = oku(ROOT/"references/stiller.json")
    out = {}
    for s in data:
        k = s["id"]
        if (k in out or not re.fullmatch("[a-z][a-z0-9-]*", k) or not re.fullmatch("[A-Za-z0-9 ]+",s["font"])
            or not re.fullmatch("[a-f0-9]{6}( [a-f0-9]{6}){2}",s["renk"]) or s["doku"] not in DOKU
            or s["hareket"] not in H or s["ses"] not in "tik tus muhur kayma hata ding pop".split()
            or not s["tarif"].strip() or not s["ad"].strip()):
            raise ValueError(k)
        out[k]=s
    return out
def css(s):
    bg,fg,ac = s["renk"].split()
    q = '.sahne[data-stil="'+s["id"]+'"]'
    return (q+'{--zemin:#'+bg+';--murekkep:#'+fg+';--vurgu:#'+ac+';--font:"'+s["font"]+'",sans-serif;background:var(--zemin);color:var(--murekkep);font-family:var(--font)}\n'
            +q+' .zemin:after{content:"";position:absolute;inset:0;opacity:.10;background-image:'+DOKU[s["doku"]]+';background-size:28px 28px;pointer-events:none}\n')
def derle(isdir,assets):
    d=katalog()
    p=isdir/"stil.json"
    ana=oku(p)["ana"] if p.exists() else None
    if p.exists() and ana not in d:
        raise ValueError("Unknown main style")
    (assets/"stil.css").write_text("".join(map(css,d.values())),encoding="utf8")
    (assets/"stil.js").write_text("window.anaStil="+json.dumps(ana)+";window.stilGiris=(tl,el,t)=>{const a="+json.dumps({k:H[s["hareket"]] for k,s in d.items()})+"""
    const f=a[el.closest('[data-stil]').dataset.stil];
    if(!f) throw Error('Unknown style');
    const end={opacity:1,duration:.36,ease:'power2.out'};
    for(const k in f) end[k]=k==='clipPath'?(f[k].startsWith('polygon')?'polygon(0 0,100% 0,100% 100%,0 100%)':'inset(0 0% 0% 0)'):k==='scale'?1:0;
    return tl.fromTo(el,{...f,opacity:0},end,Math.max(0,t-.1))
    };""",encoding="utf8")
def galeri():
    d=katalog()
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Style atlas</title><style>
    body{background:#121314;color:#eee;font:16px Arial;margin:5vw}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:18px}
    article{position:relative;padding:26px;border-radius:12px;overflow:hidden}p{line-height:1.45}small{letter-spacing:.08em}h2{font-size:29px;margin:16px 0}svg{width:100%;height:100px;color:var(--vurgu)}article>*{position:relative}.zemin{position:absolute;inset:0}
    """+"".join(map(css,d.values()))+"</style><h1>Style atlas</h1><main>"
    for s in d.values():
        k,n,t,m,a=map(html.escape,[s[x] for x in ("id","ad","tarif","hareket","ses")])
        page+=f"""<article class="sahne" data-stil="{k}"><div class="zemin"></div><small>{k.upper()}</small><h2>{n}</h2>
        <svg viewBox="0 0 300 100" fill="none" stroke="currentColor" stroke-width="3"><circle cx="40" cy="50" r="30"/><path d="M70 50H126L168 17H230M126 50L168 83H230"/><rect x="230" y="3" width="56" height="28" rx="5" fill="currentColor"/><rect x="230" y="69" width="56" height="28" rx="5"/></svg>
        <p>{t}.</p><small>{m} · {a}</small></article>"""
    (ROOT/"references/stil-atlasi.html").write_text(page+"</main></html>",encoding="utf8")
    print(len(d),"styles")
if __name__=="__main__":
    galeri()
