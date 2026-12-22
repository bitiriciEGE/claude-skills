"""Measures face and hand positions locally and filters jitter: kisi.json for katman.py and for framing in ekip-shorts.

Usage:
  python -B kisi.py <video> <job_folder> [--eller 5.9-9.8,12-15] [--maske] [--nokta palm|index_tip|pinch] [--model-indir]
Writes: <job>/kisi.json {"yuz":[{t,x,y,w,h}], "eller":{"sol":[{t,x,y}],"sag":[...]}, "kesim":[sn]}  (0..1; sol/sag = left/right of the SCREEN)
        <job>/maske.webm (--maske; only for the "arka" (behind) placement)
The face is measured 4 times per second in the whole video, hands 15 times per second in the --eller ranges only.
The video never leaves the computer. Models (face ~12 MB, hand ~20 MB, mask ~170 MB) are downloaded on first use;
--model-indir is only passed after the user has agreed.
"""
import argparse, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

HF = [shutil.which("npx") or "npx", "--yes", "hyperframes@0.10.57"]
DEPO = Path(os.environ.get("AI_HUB", Path.home() / "ai-hub")) / "caches" / "hyperframes"
MODEL = {"yuz": ["opencv/*/opencv.js", "opencv/*/haarcascade_frontalface_alt2.xml"], "el": ["mediapipe/*/hand_landmarker.task"], "maske": ["**/u2net_human_seg.onnx"]}


def ortam():
    e = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "HYPERFRAMES_CACHE_DIR": str(DEPO)}
    if not e.get("HYPERFRAMES_BROWSER_PATH"):  # browser already installed: do not download it a second time
        c = sorted(p for p in (Path.home() / ".cache/hyperframes/chrome").rglob("chrome-headless-shell*") if p.is_file() and p.suffix in ("", ".exe"))
        if c: e["HYPERFRAMES_BROWSER_PATH"] = str(c[-1])
    return e


def calistir(k):
    r = subprocess.run(k, capture_output=True, text=True, encoding="utf-8", errors="replace", env=ortam())
    if r.returncode: raise SystemExit(f"error: {' '.join(map(str, k[2:5]))}\n{(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def olc(tur, video, a, b, *ek):
    s = calistir(HF + ["measure", tur, str(video), "--start", f"{a:.3f}", "--end", f"{b:.3f}", *ek])
    return json.loads(s[s.index("{"):])


def bir_euro(iz, alan, kesim, fmin=1.2, beta=6.0):
    """1€ filter: removes jitter in slow motion without lag in fast motion. Restarts at cuts and after gaps longer than 0.5 s."""
    alfa = lambda f, dt: 1 / (1 + 1 / (2 * math.pi * f * dt))
    out, on, hiz = [], None, {}
    for p in iz:
        if on is None or p["t"] - on["t"] > 0.5 or any(on["t"] < k <= p["t"] for k in kesim):
            on, hiz = dict(p), {q: 0.0 for q in alan}
        else:
            dt = max(1e-3, p["t"] - on["t"]); y = dict(p)
            for q in alan:
                hiz[q] += alfa(1.0, dt) * ((p[q] - on[q]) / dt - hiz[q])
                y[q] = on[q] + alfa(fmin + beta * abs(hiz[q]), dt) * (p[q] - on[q])
            on = y
        out.append({q: round(v, 4) for q, v in on.items()})
    return out


def tek_yuz(yuz, kesim):
    """Drops false detections: single frames that differ from the median of their neighbours by more than half a face width."""
    out = []
    for i, p in enumerate(yuz):
        k = [q for q in yuz[max(0, i - 3):i + 4] if not any(min(p["t"], q["t"]) < c <= max(p["t"], q["t"]) for c in kesim)]
        if len(k) < 3: out.append(p); continue
        m = lambda a: sorted(q[a] for q in k)[len(k) // 2]
        if abs(p["x"] - m("x")) < 0.5 * m("w") and abs(p["y"] - m("y")) < 0.5 * m("h") and 0.6 < p["w"] / m("w") < 1.7: out.append(p)
    return out


def yan_ayir(adaylar, yuz):
    """Sorts hand points into left/right of the face on the screen; the label of the model (reversed in mirrored video) is not used."""
    el = {"sol": [], "sag": []}
    yakin = lambda yan, t, n: math.hypot(n[0] - el[yan][-1]["x"], n[1] - el[yan][-1]["y"]) if el[yan] and t - el[yan][-1]["t"] <= 0.5 else None
    for t in sorted(adaylar):
        nok = []
        for x, y in adaylar[t]:
            if all(math.hypot(x - a, y - b) > 0.03 for a, b in nok): nok.append((x, y))
        yk = min(yuz, key=lambda p: abs(p["t"] - t), default=None); orta = yk["x"] + yk["w"] / 2 if yk else 0.5
        nok.sort()
        if len(nok) >= 2: cift = [("sol", nok[0]), ("sag", nok[-1])]
        else:  # one hand: keeps the label if it continues the hand tracked just before, otherwise by the face
            uz = {y: yakin(y, t, nok[0]) for y in el}; son = [(u, y) for y, u in uz.items() if u is not None and u < 0.12]
            cift = [(min(son)[1] if son else "sol" if nok[0][0] < orta else "sag", nok[0])]
        for yan, (x, y) in cift: el[yan].append({"t": round(t, 3), "x": x, "y": y})
    return el


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path); ap.add_argument("is_klasoru", type=Path)
    ap.add_argument("--eller", default=""); ap.add_argument("--nokta", default="palm", choices=["palm", "index_tip", "pinch"])
    ap.add_argument("--maske", action="store_true"); ap.add_argument("--model-indir", action="store_true", help="only after the user has agreed")
    a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    ik = a.is_klasoru.resolve(); ik.mkdir(parents=True, exist_ok=True)
    gerek = ["yuz"] + (["el"] if a.eller else []) + (["maske"] if a.maske else [])
    eksik = [g for g in gerek if not all(any(DEPO.glob(k)) for k in MODEL[g])]
    if eksik and not a.model_indir:
        print(f"missing model: {', '.join(eksik)} ({DEPO}). Ask the user; if they agree, run again with --model-indir."); return 3
    DEPO.mkdir(parents=True, exist_ok=True)
    sure = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(a.video)]))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(a.video), "-an", "-vf", "scale=320:-2,select='gt(scene,0.3)',showinfo", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    kesim = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    yuz, t = [], 0.0
    while t < sure - 0.05:
        b = min(sure, t + 15)
        for q in olc("face", a.video, t, b, "--samples", str(max(2, round((b - t) * 4))))["boxes"]:
            if not yuz or q["t"] > yuz[-1]["t"] + 0.01: yuz.append(dict(zip("txywh", [q["t"], *q["box"]])))
        t = b
    yuz = bir_euro(tek_yuz(yuz, kesim), "xywh", kesim, 0.6, 3.0)
    adaylar = {}
    for ar in filter(None, a.eller.split(",")):
        b0, b1 = map(float, ar.split("-")); b1 = min(b1, sure)
        while b0 < b1 - 0.05:
            b = min(b1, b0 + 15)
            for hangi in ("left", "right"):
                o = olc("hands", a.video, b0, b, "--point", a.nokta, "--which", hangi, "--fps", "15")
                for i, p in enumerate(o["points"]):
                    if p: adaylar.setdefault(round(o["window"][0] + i * o["step"], 3), []).append((p[0], p[1]))
            b0 = b
    eller = {y: bir_euro(iz, "xy", kesim) for y, iz in yan_ayir(adaylar, yuz).items()}
    (ik / "kisi.json").write_text(json.dumps({"kaynak": "hyperframes measure + 1€ filter", "yuz": yuz, "eller": eller, "kesim": kesim}, ensure_ascii=False), encoding="utf-8")
    if a.maske: calistir(HF + ["remove-background", str(a.video), "-o", str(ik / "maske.webm")])
    print(f"face: {len(yuz)} measurements / {sure * 4:.0f} · left hand {len(eller['sol'])} · right hand {len(eller['sag'])} · cuts {len(kesim)}" + (" · mask ready" if a.maske else ""))
    if len(yuz) < 0.7 * sure * 4: print("WARNING: no face found in more than 30% of the frames; place no object in those ranges")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
