"""Adds a cable/wood animation layer that does not cover the screen to a video in which the user is visible.

Usage:
  python -B katman.py <video> <job_folder> [--sadece-plan] [--kare 1.5,4]     (--sadece-plan: plan only, --kare: frames)
Reads:  <job>/katman.json  {"format":"yatay|dikey","renk":"gece","katmanlar":[
           {"id":"k1","yer":"bos|bos:sol|bos:sag|bos:ust|bos:alt|el:sol|el:sag|arka","nesne":"terazi","ayar":{...},"t":1.2,"son":5.0,"boyut":420}]}
        <job>/kisi.json    {"yuz":[{"t","x","y","w","h"}],"eller":{"sol":[{"t","x","y"}],"sag":[...]}}  (0..1, source frame; sol/sag = left/right of the SCREEN)
        <job>/maske.webm   only for "arka" (behind): output of hyperframes remove-background (same duration as the source)
Writes: <job>/katman/ (HyperFrames project), <job>/yerlesim.json, <job>/out/<name>_katman.mp4 (sound of the source, re-encoded).
Times are seconds of the cut video. "yer" (place): bos = free area (sol left, sag right, ust top, alt bottom), el = hand, arka = behind.
Rules in the code: never on face or shoulders, at most 35% of the screen, one object at a time, at least 2 s between
objects, "arka" at most once.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

ORTAK = Path(__file__).resolve().parents[2] / "konusarak-video-uretme" / "scripts" / "sablon" / "assets"
HF = [shutil.which("npx") or "npx", "--yes", "hyperframes@0.10.57"]
BOYUT = {"yatay": (1920, 1080), "dikey": (1080, 1920)}
# area for content: in vertical video outside the platform interface (format.md)
ALAN = {"yatay": (60, 50, 1860, 900), "dikey": (120, 288, 888, 1248)}
ASILI = {"tambur": 170, "terazi": 180, "levha": 0}  # comes down on a cable; value: height at which the cable is attached (of 600 units)
EN_KUCUK = {"yatay": 260, "dikey": 300}


def calistir(k, **a):
    r = subprocess.run(k, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}, **a)
    if r.returncode:
        raise SystemExit(f"error: {' '.join(map(str, k[:4]))}\n{(r.stderr or r.stdout)[-1800:]}")
    return r.stdout


def bilgi(v):
    s = json.loads(calistir(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(v)]))
    a, b = s["streams"][0]["r_frame_rate"].split("/")
    return s["streams"][0]["width"], s["streams"][0]["height"], float(a) / float(b), float(s["format"]["duration"])


def ara(iz, t):
    """Position at time t; None without a track or if the nearest measurement is more than 0.6 s away."""
    if not iz or min(abs(p["t"] - t) for p in iz) > 0.6:
        return None
    once = [p for p in iz if p["t"] <= t] or iz[:1]
    sonra = [p for p in iz if p["t"] >= t] or iz[-1:]
    a, b = once[-1], sonra[0]
    k = 0 if b["t"] == a["t"] else (t - a["t"]) / (b["t"] - a["t"])
    return {q: a[q] + (b[q] - a[q]) * k for q in a if q != "t"}


def kesisir(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path); ap.add_argument("is_klasoru", type=Path)
    ap.add_argument("--sadece-plan", action="store_true"); ap.add_argument("--kare", help="frames at these seconds instead of a render")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    ik = a.is_klasoru.resolve()
    plan = json.loads((ik / "katman.json").read_text(encoding="utf-8"))
    kisi = json.loads((ik / "kisi.json").read_text(encoding="utf-8"))
    bicim = plan.get("format", "yatay"); W, H = BOYUT[bicim]
    ax0, ay0, ax1, ay1 = plan.get("alan") or ALAN[bicim]
    vw, vh, fps, sure = bilgi(a.video)
    # source -> canvas: fill the frame; in vertical video the crop window sits on the median of the face and stays fixed
    olcek = max(W / vw, H / vh); sw, sh = vw * olcek, vh * olcek
    yx = sorted((p["x"] + p["w"] / 2) * sw for p in kisi["yuz"]) or [sw / 2]
    kx = min(max(0, yx[len(yx) // 2] - W / 2), sw - W); ky = (sh - H) / 2
    tuval = lambda x, y: (x * sw - kx, y * sh - ky)

    hata, yer, el_iz = [], [], {}
    K = sorted(plan["katmanlar"], key=lambda k: k["t"])
    for i, k in enumerate(K):
        t0, t1 = k["t"], min(k["son"], sure)
        if t1 - t0 < 1.5: hata.append(f"{k['id']}: shorter than 1.5 s, not readable")
        for o in K[:i]:
            if o["son"] + 2 > t0 + 1e-6: hata.append(f"{k['id']}: less than 2 s since {o['id']} ended ({t0 - o['son']:.1f} s)")
            if o["yer"] == k["yer"] == "arka": hata.append(f"{k['id']}: 'arka' at most once per video")
        yuzler = [(t0 + j * 0.2, ara(kisi["yuz"], t0 + j * 0.2)) for j in range(int((t1 - t0) / 0.2) + 1)]
        bos = [t for t, p in yuzler if not p]; yuzler = [p for _, p in yuzler if p]
        if bos: hata.append(f"{k['id']}: no face measurement from {bos[0]:.1f} s on; shorten the range or measure again"); continue
        kose = [(*tuval(p["x"], p["y"]), *tuval(p["x"] + p["w"], p["y"] + p["h"])) for p in yuzler]
        fw = max(q[2] - q[0] for q in kose); fh = max(q[3] - q[1] for q in kose)
        x0, y0, x1, y1 = min(q[0] for q in kose), min(q[1] for q in kose), max(q[2] for q in kose), max(q[3] for q in kose)
        bas = (x0 - 0.22 * fw, y0 - 0.38 * fh, x1 + 0.22 * fw, y1 + 0.15 * fh)       # margin for hair and chin
        govde = (x0 - 1.45 * fw, y1 + 0.55 * fh, x1 + 1.45 * fw, H)                   # shoulders, roughly
        if k["yer"].startswith("el"):
            yan = k["yer"].split(":")[1]; iz = kisi.get("eller", {}).get(yan) or []
            nokta = [(t0 + j / 15, ara(iz, t0 + j / 15)) for j in range(int((t1 - t0) * 15) + 1)]
            if sum(p is None for _, p in nokta) > 0.1 * len(nokta): hata.append(f"{k['id']}: {yan} hand is not reliably visible in this range; use yer: bos"); continue
            nokta = [(t, tuval(p["x"], p["y"])) for t, p in nokta if p]
            kutu_el = lambda b: [(x - b / 2, y - b * 0.92, x + b / 2, y - b * 0.05) for _, (x, y) in nokta]
            b = k.get("boyut") or round(1.5 * fw)
            while not k.get("boyut") and b > 0.8 * EN_KUCUK[bicim] and any(kesisir(q, bas) or q[0] < 0 or q[2] > W or q[1] < 0 for q in kutu_el(b)): b -= 10
            kutular = kutu_el(b)
            r = (min(q[0] for q in kutular), min(q[1] for q in kutular), max(q[2] for q in kutular), max(q[3] for q in kutular))
            if any(kesisir(q, bas) for q in kutular): hata.append(f"{k['id']}: the object above the hand touches the face; make it smaller or use bos")
            if r[0] < 0 or r[2] > W or r[1] < 0: hata.append(f"{k['id']}: the object above the hand leaves the frame")
            el_iz[k["id"]] = [[round(t - t0, 3), round(x, 1), round(y, 1)] for t, (x, y) in nokta]
            yer.append({**k, "kutu": [0, 0, b, b]})
        elif k["yer"] == "arka":
            if not (ik / "maske.webm").exists(): hata.append(f"{k['id']}: maske.webm is missing (a person mask is needed)")
            b = k.get("boyut") or int((0.34 * W * H) ** 0.5); yer.append({**k, "kutu": [(W - b) / 2, max(0, bas[1] - 0.1 * b), b, b]})
        else:
            aday = {"sol": [(ax0, ay0, bas[0], min(ay1, govde[1])), (ax0, ay0, govde[0], ay1)],
                    "sag": [(bas[2], ay0, ax1, min(ay1, govde[1])), (govde[2], ay0, ax1, ay1)],
                    "ust": [(ax0, ay0, ax1, bas[1])],
                    "alt": [(ax0, y1 + 0.55 * fh, ax1, ay1)] if bicim == "dikey" else []}  # chest height: face and neck stay free
            istek = k["yer"].split(":")[1:] or list(aday)
            en = max((min(r[2] - r[0], r[3] - r[1]), s, r) for s in istek for r in aday[s]) if any(aday[s] for s in istek) else (0, "", (0, 0, 0, 0))
            b = min(en[0], k.get("boyut") or 0.5 * min(W, H)); r = en[2]
            if b < EN_KUCUK[bicim]: hata.append(f"{k['id']}: no room at {'/'.join(istek)} ({b:.0f}px); choose another side or a short full-screen scene"); continue
            cx = r[0] + (r[2] - r[0]) / 2; cy = r[1] + (r[3] - r[1]) / 2
            yer.append({**k, "yan": en[1], "kutu": [round(cx - b / 2), round(cy - b / 2), round(b), round(b)]})
        if yer[-1]["kutu"][2] ** 2 > 0.35 * W * H: hata.append(f"{k['id']}: larger than 35% of the screen")
    (ik / "yerlesim.json").write_text(json.dumps({"tuval": [W, H], "katmanlar": yer, "hata": hata}, ensure_ascii=False, indent=1), encoding="utf-8")
    for y in yer: print(f"{y['id']}: {y['nesne']} · {y['yer']}{' -> ' + y['yan'] if y.get('yan') else ''} · {y['kutu'][2]:.0f}px · {y['t']}–{y['son']} s")
    if hata: print("PLACEMENT ERROR:\n  " + "\n  ".join(hata)); return 2
    if a.sadece_plan: return 0

    vd = ik / "katman"; as_ = vd / "assets"; (as_ / "doku").mkdir(parents=True, exist_ok=True); (as_ / "fonts").mkdir(exist_ok=True)
    for d in ("mekanik.js", "mekanik.css", "sesizi.css"): shutil.copy2(ORTAK / d, as_ / d)
    for d in (ORTAK / "doku").glob("*.jpg"): shutil.copy2(d, as_ / "doku" / d.name)
    yazi = Path(os.environ.get("SI_FONT") or Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/bahnschrift.ttf")
    if not yazi.is_file(): raise SystemExit(f"font not found: {yazi}. Set SI_FONT to the path of a .ttf font (e.g. Barlow or DIN).")
    shutil.copy2(yazi, as_ / "fonts/bahnschrift.ttf")
    suz = f"scale={round(sw)}:{round(sh)}:flags=lanczos,crop={W}:{H}:{round(kx)}:{round(ky)},setsar=1"
    r_fps = round(fps, 3)
    calistir(["ffmpeg", "-v", "error", "-y", "-i", str(a.video), "-an", "-vf", suz, "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-g", str(round(fps)), "-pix_fmt", "yuv420p", str(as_ / "cekim.mp4")])
    arka = any(k["yer"] == "arka" for k in yer)
    if arka: calistir(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", str(ik / "maske.webm"), "-an", "-vf", suz + ",format=yuva420p", "-c:v", "libvpx-vp9", "-crf", "14", "-b:v", "0", "-g", str(round(fps)), str(as_ / "kisi.webm")])
    html, js = {"on": [], "arka": []}, []
    for y in yer:
        i, (x, y_, b, _), s = y["id"], y["kutu"], round(y["son"] - y["t"], 3)
        ic = f'<div class="mek" id="{i}-m" style="inset:0"></div>'
        html["arka" if y["yer"] == "arka" else "on"].append(f'<svg class="ip" id="{i}-ip" viewBox="0 0 {W} {H}"></svg><div class="kat" id="{i}" style="left:{x}px;top:{y_}px;width:{b}px;height:{b}px">{ic}</div>')
        js.append(f'katman({json.dumps({"id": i, "nesne": y["nesne"], "ayar": y.get("ayar", {}), "t": y["t"], "s": s, "yer": y["yer"], "yan": y.get("yan"), "kutu": y["kutu"], "bag": ASILI.get(y["nesne"]) if y["yer"].startswith("bos") else None, "iz": el_iz.get(i)}, ensure_ascii=False)});')
    video = lambda i, src, z: f'<video id="{i}" src="assets/{src}" data-start="0" data-duration="{sure:.3f}" data-track-index="{z}" muted playsinline style="position:absolute;inset:0;width:{W}px;height:{H}px"></video>'
    (vd / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<link rel="stylesheet" href="assets/sesizi.css" /><link rel="stylesheet" href="assets/mekanik.css" />
<script>window.SI_RENK="{plan.get('renk', 'gece')}"</script><script src="assets/mekanik.js"></script>
<style>html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#000}} #root{{position:relative;width:100%;height:100%}}
.mek-kok.si{{background:none!important;position:absolute;inset:0}} .kat{{position:absolute;visibility:hidden}} .ip{{position:absolute;inset:0;width:{W}px;height:{H}px;visibility:hidden}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{sure:.3f}" data-width="{W}" data-height="{H}" data-fps="{r_fps}">
{video('cekim', 'cekim.mp4', 0)}
<div class="si mek-kok" data-renk="{plan.get('renk', 'gece')}">{''.join(html['arka'])}</div>
{'<div style="position:absolute;inset:0">' + video('kisi', 'kisi.webm', 1) + '</div>' if arka else ''}
<div class="si mek-kok" data-renk="{plan.get('renk', 'gece')}">{''.join(html['on'])}</div>
</div><script>
const tl = gsap.timeline({{ paused: true }}), W = {W}, H = {H};
const KAT = ["kb-golge","kb-kenar","kb-govde","kb-orta","kb-isik"];
function katman(k) {{
  const el = document.getElementById(k.id), ip = document.getElementById(k.id + "-ip"), [x, y, b] = k.kutu, son = k.t + k.s, GIR = 0.55, CIK = 0.4, st = {{ q: 0 }};
  MEK.kur(tl, "#" + k.id + "-m", k.nesne, k.t + 0.3, {{ sure: Math.min(1.4, k.s - 1), ...k.ayar }});
  const iz = (t) => {{ const z = k.iz; let i = 0; while (i + 1 < z.length - 1 && z[i + 1][0] <= t) i++; const p = z[i], r = z[Math.min(i + 1, z.length - 1)], u = r[0] > p[0] ? Math.max(0, Math.min(1, (t - p[0]) / (r[0] - p[0]))) : 0; return [p[1] + (r[1] - p[1]) * u, p[2] + (r[2] - p[2]) * u]; }};
  const hiz = (u) => 1 - (1 - u) ** 4;
  const ciz = () => {{ const t = st.q * k.s, g = hiz(Math.min(1, t / GIR)), c = Math.min(1, Math.max(0, (t - k.s + CIK) / CIK)) ** 3, a = g * (1 - c);
    if (k.iz) {{ const [px, py] = iz(t); el.style.transform = `translate(${{px - b / 2}}px,${{py - b * 0.92}}px) scale(${{Math.max(0.001, a)}})`; el.style.transformOrigin = "50% 92%"; return; }}
    if (k.yer === "arka") {{ el.style.transform = `translateY(${{(1 - a) * b}}px)`; return; }}
    if (k.bag != null) {{ const dy = -(1 - a) * (y + b + 60); el.style.transform = `translateY(${{dy}}px)`; const d = `M${{x + b / 2}} -40V${{y + dy + (k.bag / 600) * b + 8}}`; ip.innerHTML = y + dy + (k.bag / 600) * b > 0 ? KAT.map((s) => `<path class="${{s}}" d="${{d}}" fill="none"/>`).join("") : ""; return; }}
    const yon = k.yan === "sag" ? 1 : -1; el.style.transform = k.yan === "ust" ? `translateY(${{-(1 - a) * (y + b + 60)}}px)` : `translateX(${{yon * (1 - a) * ((yon > 0 ? W - x : x + b) + 60)}}px)`; }};
  tl.set([el, ip], {{ visibility: "visible" }}, k.t); tl.fromTo(st, {{ q: 0 }}, {{ q: 1, duration: k.s, ease: "none", onUpdate: ciz }}, k.t); tl.set([el, ip], {{ visibility: "hidden" }}, son);
}}
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>""", encoding="utf-8")
    if a.kare:
        print(calistir(HF + ["snapshot", "--at", a.kare], cwd=vd)[-600:]); return 0
    (ik / "out").mkdir(exist_ok=True); ham = ik / "out" / "_ham.mp4"; cikti = ik / "out" / f"{a.video.stem}_katman.mp4"
    calistir(HF + ["render", "-o", str(ham), "--quality", "looks"], cwd=vd)
    calistir(["ffmpeg", "-v", "error", "-y", "-i", str(ham), "-i", str(a.video), "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{sure:.3f}", "-movflags", "+faststart", str(cikti)])
    ham.unlink(); print("ready:", cikti); return 0


if __name__ == "__main__":
    raise SystemExit(main())
