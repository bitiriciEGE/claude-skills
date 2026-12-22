"""Measurable quality gates (references/gates.md). Measures the rendered video and writes kapilar.json.

Usage:
  python -B kapilar.py hepsi <job_folder> <video.mp4> [--profil dikey|yatay]
  python -B kapilar.py tempo|kare|senkron|ses <job_folder> <video.mp4> [--duzelt]
Commands (hepsi = all):
  tempo   still time (max_static_sec), visual events per 10 s, longest gap between large changes (beat_interval)
  kare    empty/black frames; layout/contrast errors in check.json (hyperframes check)
  senkron is there a visual event at every cue_word of the storyboard (+-0.35 s)?
  ses     LUFS and peak; --duzelt brings the sound to -14 LUFS in two passes and writes <video>_lufs.mp4 (picture copied)
Levels: blocker > major > minor; finish needs blocker = major = 0.
"""
import argparse, json, re, statistics, subprocess, sys
from pathlib import Path

FPS = 10
W, H = 54, 96  # measured at a small size


def kareler(video, dikey=True):
    w, h = (W, H) if dikey else (H, W)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = w * h
    return [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]


def farklar(fr):
    """Percentage of pixels that change between frames (|diff| > 6). A mean difference would miss small moving objects."""
    out = [0.0]
    for a, b in zip(fr, fr[1:]):
        out.append(100.0 * sum(1 for x, y in zip(a, b) if abs(x - y) > 6) / len(a))
    return out


def olaylar(d):
    """Frames at which a new visual event starts: change >5%, twice the mean of the previous 0.5 s, at least 0.8 s apart.
    Calibrated on well-paced short videos, which average 1.7 to 1.9 s between events."""
    ol = []
    for i in range(1, len(d)):
        if d[i] > 5 and d[i] > 2 * statistics.mean(d[max(0, i - 5):i]) and (not ol or i - ol[-1] >= 8):
            ol.append(i)
    return ol


def sureklilik(ik, prof):
    """Vertical video: at least half of the scene changes carry an object over from the previous scene (storyboard 'tasinan')."""
    p = ik / "storyboard_final.json"
    hedef = prof["tempo"].get("tasinan_oran")
    sc = json.loads(p.read_text(encoding="utf-8"))["scenes"][1:] if p.exists() else []
    if not hedef or not sc:
        return None, []
    oran = sum(bool(x.get("tasinan")) for x in sc) / len(sc)
    return round(oran, 2), [] if oran >= hedef else [("major", f"only {oran * 100:.0f}% of the scene changes carry an object over (target {hedef * 100:.0f}%)", None)]


def tempo(fr, prof):
    d = farklar(fr)
    statik, en_uzun, bas, en_bas = 0, 0, 0, 0
    for i, v in enumerate(d):
        if v < 0.15:
            if statik == 0: bas = i
            statik += 1
            if statik > en_uzun: en_uzun, en_bas = statik, bas
        else:
            statik = 0
    max_static = en_uzun / FPS
    tepe = [i for i in range(1, len(d) - 1) if d[i] > 1.5 and d[i] >= d[i - 1] and d[i] >= d[i + 1]]
    sure = len(fr) / FPS
    pencere = []
    for s in range(0, int(sure) - 9, 5):
        pencere.append(sum(1 for i in tepe if s * FPS <= i < (s + 10) * FPS))
    buyuk = [i for i, v in enumerate(d) if v > 10]  # change of scene, background or framing
    araliklar = [(b - a) / FPS for a, b in zip([0] + buyuk, buyuk + [len(d)])]
    t = prof["tempo"]
    bulgu = []
    if max_static > t["max_static_sec"]:
        bulgu.append(("major", f"still for {max_static:.1f} s (at {en_bas / FPS:.1f} s)", en_bas / FPS))
    elif max_static > t.get("uyari_static_sec", 99):
        bulgu.append(("minor", f"still for {max_static:.1f} s (at {en_bas / FPS:.1f} s), at the warning level for vertical video", en_bas / FPS))
    if max(araliklar, default=0) > t["beat_interval_sn"]:
        bulgu.append(("major", f"gap between large visual changes {max(araliklar):.1f} s > {t['beat_interval_sn']}", None))
    ol = olaylar(d)
    ar = [(b - a) / FPS for a, b in zip([0] + ol, ol + [len(d)])]
    if t.get("olay_ort_sn") and statistics.mean(ar) > t["olay_ort_sn"]:
        bulgu.append(("major", f"a new event every {statistics.mean(ar):.1f} s on average (target <= {t['olay_ort_sn']})", None))
    if t.get("olay_tavan_sn") and max(ar) > t["olay_tavan_sn"]:
        k = ar.index(max(ar))
        bulgu.append(("minor", f"no new event for {max(ar):.1f} s (limit {t['olay_tavan_sn']})", ([0] + ol)[k] / FPS))
    if prof["ad"] == "dikey" and pencere and min(pencere) < 5:
        bulgu.append(("minor", f"lowest count is {min(pencere)} visual events in 10 s (target ~{t.get('hareket_10sn', 10)})", None))
    return {"max_static_sec": round(max_static, 2), "hareket_10sn_min": min(pencere, default=0),
            "hareket_10sn_ort": round(statistics.mean(pencere), 1) if pencere else 0,
            "beat_interval_max": round(max(araliklar, default=0), 2),
            "olay_ort_sn": round(statistics.mean(ar), 2), "olay_max_sn": round(max(ar), 2)}, bulgu, d


def kare(fr, vd):
    bos = []
    for i, f in enumerate(fr[::FPS]):
        ort = sum(f) / len(f)
        sd = statistics.pstdev(f)
        if sd < 2.0:
            bos.append(i)
    bulgu = [("major", f"empty/flat frame at {s} s", s) for s in bos]
    hf = None
    cj = vd.parent / "check.json"  # workflow: npx hyperframes check --json > ../check.json
    raporlar = [cj] if cj.exists() else []
    if raporlar and cj.stat().st_mtime < max((p.stat().st_mtime for p in vd.rglob("*.html")), default=0):
        bulgu.append(("major", "check.json is older than the scene files: run the check again", None))
    if raporlar:
        r = json.loads(raporlar[-1].read_text(encoding="utf-8"))
        hata = [x for k in ("lint", "runtime", "layout", "contrast") for x in (r.get(k) or {}).get("findings", []) if x.get("severity") == "error"]
        uyari = [x for k in ("layout", "contrast", "craft") for x in (r.get(k) or {}).get("findings", []) if x.get("severity") == "warning"]
        r["_kaynak"] = cj.name
        hf = {"rapor": raporlar[-1].name, "hata": len(hata), "uyari": len(uyari)}
        bulgu += [("major", f"hyperframes {x.get('code')}: {(x.get('message') or '')[:90]}", x.get("time")) for x in hata]
        bulgu += [("minor", f"hyperframes {x.get('code')}: {(x.get('message') or '')[:90]}", x.get("time")) for x in uyari]
    else:
        bulgu.append(("major", "no hyperframes check report: run 'npx hyperframes check --json' before rendering", None))
    gk = vd.parent / "gorsel_kaynak.json"  # no real photo without a source
    kay = json.loads(gk.read_text(encoding="utf-8")) if gk.exists() else {}
    kul = {m for p in (vd / "compositions").glob("*.html") for m in re.findall(r"kare_(foto_[\w.-]+)", p.read_text(encoding="utf-8"))}
    bulgu += [("major", f"{m}: source and licence not recorded (download it with scripts/foto.py)", None) for m in sorted(kul) if not kay.get(m, {}).get("lisans")]
    return {"bos_kare": bos, "hyperframes_check": hf, "foto": len(kul)}, bulgu


def senkron(d, ik):
    ip = json.loads((ik / "ipucu.json").read_text(encoding="utf-8"))
    t0, sonuc, bulgu = 0.0, [], []
    med = statistics.median(d) or 0.1
    for sid, v in ip.items():
        if v.get("cue_t") is not None:
            t = t0 + v["cue_t"]
            lo, hi = max(0, int((t - 0.35) * FPS)), int((t + 0.35) * FPS) + 1
            tepe = max(d[lo:hi], default=0)
            ok = tepe > max(1.0, med * 1.5)
            sonuc.append({"sahne": sid, "kelime": v["cue_word"], "t": round(t, 2), "olay": round(tepe, 2), "ok": ok})
            if not ok:
                bulgu.append(("major", f"{sid}: no visual event at '{v['cue_word']}' ({t:.2f} s)", t))
        else:
            bulgu.append(("minor", f"{sid}: cue_word not found in the transcript", t0))
        t0 += v["sure"]
    return {"eslesen": sum(x["ok"] for x in sonuc), "toplam": len(sonuc), "ayrinti": sonuc}, bulgu


def lufs(video):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    p = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])
    return i, p


def ses(video, duzelt, hedef=-14.0):
    i, p = lufs(video)
    bulgu, cikti = [], None
    if abs(i - hedef) > 1:
        if duzelt:
            r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af",
                                f"loudnorm=I={hedef}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
            m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
            af = (f"loudnorm=I={hedef}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                  f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
            cikti = video.with_name(video.stem + "_lufs.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-c:v", "copy", "-af", af, "-ar", "48000",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(cikti)], check=True)
            i, p = lufs(cikti)
        if abs(i - hedef) > 1:
            bulgu.append(("major", f"sound {i:.1f} LUFS, target {hedef} +-1", None))
    return {"lufs": i, "tepe_dbfs": p, "duzeltilmis": str(cikti) if cikti else None}, bulgu


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["hepsi", "tempo", "kare", "senkron", "ses"])
    ap.add_argument("is_klasoru", type=Path)
    ap.add_argument("video", type=Path)
    ap.add_argument("--profil", choices=["dikey", "yatay"])
    ap.add_argument("--duzelt", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    ik = a.is_klasoru.resolve()
    ad = a.profil or json.loads((ik / "format_resolved.json").read_text(encoding="utf-8")).get("format", "dikey")
    prof = json.loads((Path(__file__).resolve().parent / "sablon" / "profiller" / f"{ad}.json").read_text(encoding="utf-8"))
    out, bulgular = {"video": str(a.video), "profil": ad}, []
    fr = d = None
    if a.komut in ("hepsi", "tempo", "kare", "senkron"):
        fr = kareler(a.video, ad == "dikey")
    if a.komut in ("hepsi", "tempo", "senkron"):
        out["tempo"], b, d = tempo(fr, prof); bulgular += [("tempo",) + x for x in b]
        out["tempo"]["tasinan_oran"], b = sureklilik(ik, prof); bulgular += [("tempo",) + x for x in b]
    if a.komut in ("hepsi", "kare"):
        out["kare"], b = kare(fr, ik / "video"); bulgular += [("kare",) + x for x in b]
    if a.komut in ("hepsi", "senkron"):
        out["senkron"], b = senkron(d, ik); bulgular += [("senkron",) + x for x in b]
    if a.komut in ("hepsi", "ses"):
        out["ses"], b = ses(a.video, a.duzelt); bulgular += [("ses",) + x for x in b]
    out["bulgular"] = [{"kapi": k, "onem": o, "not": n, "t": t} for k, o, n, t in bulgular]
    say = {o: sum(1 for x in out["bulgular"] if x["onem"] == o) for o in ("blocker", "major", "minor")}
    out["ozet"] = say
    (ik / "kapilar.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in ("tempo", "senkron", "ses"):
        if k in out: print(k, {x: y for x, y in out[k].items() if x != "ayrinti"})
    for x in out["bulgular"]:
        print(f"  [{x['onem']}] {x['kapi']}: {x['not']}")
    print("summary:", say, "->", "PASSED" if say["blocker"] == say["major"] == 0 else "FAILED")
    return 0 if say["blocker"] == say["major"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
