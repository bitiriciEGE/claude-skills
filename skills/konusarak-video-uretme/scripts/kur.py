"""Builds and updates the HyperFrames project: scene slots, narration, foley, captions.

Usage:
  python -B kur.py <job_folder> [--profil dikey|yatay] [--lang en]
  (dikey = vertical, yatay = horizontal; run indir.py once before the first use)
Reads:  storyboard_final.json (scenes, edit ms), transcript.json (words in edit time), ses_kurgu.wav,
        foley.json (optional: [{"t": s, "tur": "tik|kayma|muhur|pop|tus|hata|ding", "ses": 0.35}]),
        format_resolved.json (if --profil is missing), palet.json (optional: {"--zemin": "#..", "--vurgu": "#.."}).
Writes: <job>/video/ (copy of the template; existing scene files are not touched), video/index.html,
        video/compositions/altyazi.html (vertical), video/assets/{ses.wav, logolar.js, foley/*.wav}, ipucu.json.
Scene files (video/compositions/<id>.html) are written by the models from the pattern _ornek.html; missing ones are listed.
"""
import argparse, json, math, re, shutil, struct, sys, wave
import os
import textwrap
from pathlib import Path

from indir import DOSYALAR

SABLON = Path(__file__).resolve().parent / "sablon"
SR = 48000


def oku(p, v=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else v


# ---------- foley synthesis (no licence issue, deterministic) ----------
def _rng(seed):
    x = seed
    while True:
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF * 2 - 1


def _yaz(yol, ornek):
    tepe = max(1e-9, max(abs(v) for v in ornek))
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v / tepe * 0.9)) * 32767)) for v in ornek))


def foley_uret(klasor):
    klasor.mkdir(parents=True, exist_ok=True)
    def n(s): return int(SR * s)
    r = _rng(11)
    tarifler = {
        "tik": [(math.sin(2 * math.pi * 2400 * i / SR) * 0.6 + next(r) * 0.4) * math.exp(-i / (SR * 0.006)) for i in range(n(0.05))],
        "tus": [(next(r) * 0.7 + math.sin(2 * math.pi * 1800 * i / SR) * 0.3) * math.exp(-i / (SR * 0.004)) for i in range(n(0.04))],
        "pop": [math.sin(2 * math.pi * (500 + 9000 * i / SR) * i / SR) * math.exp(-i / (SR * 0.03)) for i in range(n(0.09))],
        "muhur": [(math.sin(2 * math.pi * 70 * i / SR) * 0.8 + next(r) * 0.35 * math.exp(-i / (SR * 0.01))) * math.exp(-i / (SR * 0.07)) for i in range(n(0.3))],
        "ding": [(math.sin(2 * math.pi * 1318.5 * i / SR) + 0.6 * math.sin(2 * math.pi * 1975.5 * i / SR)) * math.exp(-i / (SR * 0.25)) for i in range(n(0.9))],
        "hata": [(1 if math.sin(2 * math.pi * 150 * i / SR) > 0 else -1) * 0.5 * (1 - i / n(0.28)) for i in range(n(0.28))],
    }
    # kayma (slide): low-passed noise that rises, with an envelope
    y, out, L = 0.0, [], n(0.38)
    for i in range(L):
        a = 0.02 + 0.25 * (i / L)
        y += a * (next(r) - y)
        out.append(y * math.sin(math.pi * i / L) ** 2)
    tarifler["kayma"] = out
    for ad, ornek in tarifler.items():
        p = klasor / f"{ad}.wav"
        if not p.exists():
            _yaz(p, ornek)
    return sorted(tarifler)


# ---------- captions ----------
def gruplar(words, prof):
    en_cok, bosluk = prof["altyazi"]["en_cok_kelime"], prof["altyazi"]["bosluk_ms"]
    out, cur = [], []
    for i, w in enumerate(words):
        # WhisperX may stretch the word before a pause: more than 0.9 s between two starts also counts as a pause
        uzun = w["start"] - cur[-1]["start"] > 0.9 * 1000 if cur else False
        if cur and (len(cur) >= en_cok or uzun or w["start"] - cur[-1]["end"] >= bosluk or re.search(r"[.!?…]$", cur[-1]["text"])):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out


def sade(s):
    return re.findall(r"\w+", s.replace("İ", "i").lower().replace("ı", "i"))


def yaziyla_ayni(grup, yazilar):
    """True if at least 60% of the words of the group are in the large text on screen at that moment."""
    orta = (grup[0]["start"] + grup[-1]["end"]) / 2
    kel = [k for w in grup for k in sade(w["text"])]
    return any(b <= orta < s and kel and sum(k in set(sade(m)) for k in kel) / len(kel) >= 0.6 for m, b, s in yazilar)


def zarf(wav, fps=30):
    """Level of the speech per frame (0..1) for the voice-trace design language."""
    import array, math
    with wave.open(str(wav)) as w:
        n, kanal, gen = w.getframerate() // fps, w.getnchannels(), w.getsampwidth()
        if gen != 2: raise SystemExit("ses_kurgu.wav must be 16 bit")
        d = array.array("h", w.readframes(w.getnframes()))[::kanal]
    z = [math.sqrt(sum(v * v for v in d[i:i + n:4]) / max(1, len(d[i:i + n:4]))) for i in range(0, len(d), n)]
    ust = sorted(z)[int(len(z) * 0.98)] or 1
    return [round(min(1, v / ust), 3) for v in z]


def altyazi_html(words, prof, vurgular, sure, sahne_baslari=None, ekran_yazilari=None, dil=None):
    W, H = prof["genislik"], prof["yukseklik"]
    alt = H - prof["altyazi"]["alt_kenar_y"]
    gs = gruplar(words, prof)
    kesimler = sahne_baslari or []
    satirlar, js = [], []
    for k, g in enumerate(gs):
        if yaziyla_ayni(g, ekran_yazilari or []):  # the same sentence is on screen as large text: no caption
            continue
        bas = max(0.1, g[0]["start"] / 1000 - 0.05)
        for kb in kesimler:  # the first group of a new scene must not open over the previous scene
            if 0 < kb - bas <= 0.35:
                bas = kb
        son_kelime = min(g[-1]["end"], g[-1]["start"] + 120 * len(g[-1]["text"]) + 250)  # trim a stretched word
        son = min(son_kelime / 1000 + 0.18, (gs[k + 1][0]["start"] / 1000 - 0.06) if k + 1 < len(gs) else sure)
        if dil:  # must not run into a scene with another background
            son = min([son] + [kb - 0.01 for kb in kesimler if bas + 0.1 < kb < son])
        parca = " ".join(f'<span class="vurgu">{w["text"]}</span>' if w["id"] in vurgular else w["text"] for w in g)
        sinif, yer = "altyazi-grup", f"bottom:{alt}px"
        if dil:  # voice trace: fixed from the top, left-aligned; white on photo scenes
            sinif += " altyazi-si" + (" koyu" if any(b <= bas + 0.06 < s_ for b, s_ in dil["koyu"]) else "")
            yer = f"top:{dil['y']}px"
        satirlar.append(f'<div class="{sinif}" id="ay-{k}" style="{yer}; left:{prof["altyazi"]["sol"]}px; right:{prof["altyazi"]["sag"]}px"><span class="ay-ic">{parca}</span></div>')
        js.append(f'tl.fromTo("#ay-{k}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.12,ease:"power3.out"}},{bas:.3f});'
                  f'tl.to("#ay-{k}",{{opacity:0,duration:0.1,ease:"power2.in"}},{max(bas + 0.15, son - 0.1):.3f});'
                  f'tl.set("#ay-{k}",{{opacity:0,visibility:"hidden"}},{son:.3f});')
    mw = prof["altyazi"]["max_genislik"]
    return f"""<template>
  <style>#root {{ position: absolute; inset: 0; }}</style>
  <div id="root" data-composition-id="altyazi" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
    {chr(10).join('    ' + s for s in satirlar).strip()}
  </div>
  <script>
    (function () {{
      const fit = window.__hyperframes && window.__hyperframes.fitTextFontSize;
      document.querySelectorAll('[data-composition-id="altyazi"] .altyazi-grup').forEach((g) => {{
        if (fit && !g.classList.contains("altyazi-si")) g.firstElementChild.style.fontSize = fit(g.textContent, {{ fontFamily: "Inter", fontWeight: 900, maxWidth: {mw}, base: {prof["altyazi"]["boyut"]}, minimum: 40 }}).fontSize + "px";
      }});
      const tl = gsap.timeline({{ paused: true }});
      {''.join(js)}
      window.__timelines["altyazi"] = tl;
    }})();
  </script>
</template>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("is_klasoru", type=Path)
    ap.add_argument("--profil", choices=["dikey", "yatay"])
    ap.add_argument("--foley-kazanc", type=float, default=0.3, help="factor for the volumes in foley.json (keeps the narration at -14 LUFS)")
    ap.add_argument("--son-tutma", type=float, default=1.5, help="seconds the last frame is held after the sound ends")
    ap.add_argument("--lang", default="en", help="language of the video: page language, number format and fixed labels (en, tr ...)")
    a = ap.parse_args()
    eksik_dosya = [ad for ad in DOSYALAR if not (SABLON / "assets" / ad).exists()]
    if eksik_dosya:
        raise SystemExit("missing files: " + ", ".join(eksik_dosya) + "\nrun once: python -B " + str(Path(__file__).with_name("indir.py")))
    sys.stdout.reconfigure(encoding="utf-8")
    ik = a.is_klasoru.resolve()
    profil_ad = a.profil or (oku(ik / "format_resolved.json", {}) or {}).get("format") or "dikey"
    prof = json.loads((SABLON / "profiller" / f"{profil_ad}.json").read_text(encoding="utf-8"))
    W, H = prof["genislik"], prof["yukseklik"]
    vd = ik / "video"
    # copy the template, do not overwrite scene files
    for src in SABLON.rglob("*"):
        if src.is_dir() or "profiller" in src.parts:
            continue
        dst = vd / src.relative_to(SABLON)
        if not dst.exists() or src.parent.name in ("assets",) and src.suffix in (".js", ".css"):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    from stil import derle
    derle(ik, vd / "assets")
    shutil.copy2(ik / "ses_kurgu.wav", vd / "assets" / "ses.wav")
    for img in (ik / "uretim" / "kareler").glob("*.*") if (ik / "uretim" / "kareler").exists() else []:
        shutil.copy2(img, vd / "assets" / f"kare_{img.name}")  # additional images used in scenes
    logos = {p.stem: p.read_text(encoding="utf-8").strip() for p in (vd / "assets" / "logolar").glob("*.svg")}
    (vd / "assets" / "logolar.js").write_text("window.LOGO=" + json.dumps(logos, ensure_ascii=False) + ";", encoding="utf-8")
    kaynak = {}  # source line shown with real photos (recorded by foto.py)
    for ad, v in (oku(ik / "gorsel_kaynak.json", {}) or {}).items():
        kaynak[ad] = ("Yapay zekâ görseli" if a.lang == "tr" else "AI-generated image") if v.get("tur") == "yapay" else f"{'Foto' if a.lang == 'tr' else 'Photo'}: {textwrap.shorten(v['yazar'], 44, placeholder='…')} · {v['lisans']}"
    (vd / "assets" / "kaynak.js").write_text("window.KAYNAK=" + json.dumps(kaynak, ensure_ascii=False) + ";", encoding="utf-8")
    turler = foley_uret(vd / "assets" / "foley")
    (vd / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2), encoding="utf-8")
    (vd / "meta.json").write_text(json.dumps({"id": ik.name, "name": ik.name}, ensure_ascii=False), encoding="utf-8")

    sb = oku(ik / "storyboard_final.json") or oku(ik / "storyboard_draft.json")
    words = oku(ik / "transcript.json")["words"]
    ses_sure = oku(ik / "cut_map.json")["edit_ms"] / 1000
    sure = ses_sure + a.son_tutma
    palet = oku(ik / "palet.json", {})
    dil = oku(ik / "dil.json", None)  # design language: {"dil":"ses-izi","cizim":"kablo" (default),"renk":"gece" (default) | yesil | mavi | kirmizi,"koyu":["ids of photo scenes"]}
    dil_bas = ""
    if dil:
        if dil.get("dil") != "ses-izi": raise SystemExit(f"unknown design language: {dil.get('dil')}")
        (vd / "assets" / "fonts").mkdir(exist_ok=True)
        yazi = Path(os.environ.get("SI_FONT") or Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/bahnschrift.ttf")
        if not yazi.is_file(): raise SystemExit(f"font not found: {yazi}. Set SI_FONT to the path of a .ttf font (e.g. Barlow or DIN).")
        shutil.copy2(yazi, vd / "assets/fonts/bahnschrift.ttf")
        (vd / "assets" / "zarf.js").write_text("window.ZARF=" + json.dumps(zarf(ik / "ses_kurgu.wav")) + ";", encoding="utf-8")
        cizim = dil.get("cizim", "kablo")
        if cizim not in ("kablo", "duz", "hat", "nakis"): raise SystemExit(f"unknown drawing style: {cizim}")
        renk = {"kablo": ("#c9cbc9", "#17191c"), "duz": ("#cfe0ea", "#16264d"), "hat": ("#d3dcb4", "#3a1030"), "nakis": ("#17605f", "#fbeee6")}[cizim]
        takim = dil.get("renk", "gece")
        if cizim == "kablo":
            kablo = {"gece": ("#1f4350", "#fdf3e6"), "yesil": ("#dcd5c8", "#1d1a16"), "mavi": ("#dfcfcd", "#211a2b"), "kirmizi": ("#c9cbc9", "#17191c")}
            if takim not in kablo: raise SystemExit(f"unknown cable colour: {takim}")
            renk = kablo[takim]
        tasi = "translate(420px,-250px)" if profil_ad == "yatay" else "translateY(-110px)"  # fits the 1080x1920 drawing area into the frame
        dil_bas = f'<style>:root{{--si-tasi:{tasi};--si-yazi:{renk[1]}}}</style>\n    <script>window.SI_CIZIM="{cizim}";window.SI_RENK="{takim}"</script>\n    ' + '<link rel="stylesheet" href="assets/sesizi.css" />\n    <script src="assets/zarf.js"></script>\n    <script src="assets/sesizi.js"></script>\n    <link rel="stylesheet" href="assets/mekanik.css" />\n    <script src="assets/mekanik.js"></script>'
        palet = {"--zemin": renk[0], **palet}
        dil = {"y": 1106, "koyu": [(sc["edit"]["start"] / 1000, sc["edit"]["end"] / 1000) for sc in sb["scenes"] if sc["id"] in dil.get("koyu", [])]}
    hostlar, eksik, ipucu, vurgular = [], [], {}, set()
    for n_, sc in enumerate(sb["scenes"]):
        s0, s1 = sc["edit"]["start"] / 1000, sc["edit"]["end"] / 1000
        if n_ == len(sb["scenes"]) - 1:
            s1 += a.son_tutma
        if not (vd / "compositions" / f"{sc['id']}.html").exists():
            eksik.append(sc["id"])
        hostlar.append(f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
                       f'data-start="{s0:.3f}" data-duration="{s1 - s0:.3f}" data-track-index="1" data-track-kind="graphics" '
                       f'data-width="{W}" data-height="{H}"></div>')
        # time of the cue word within the scene (for the author of the scene file)
        cw = (sc.get("cue_word") or "").lower()
        aday = [w for w in words if sc["edit"]["start"] <= w["start"] < sc["edit"]["end"] and cw and cw.split()[0] in w["text"].lower()]
        if aday:
            vurgular.add(aday[0]["id"])
        ipucu[sc["id"]] = {"sure": round(s1 - s0, 3), "cue_word": sc.get("cue_word"),
                           "cue_t": round(aday[0]["start"] / 1000 - s0, 3) if aday else None,
                           "kelimeler": [[w["text"], round(w["start"] / 1000 - s0, 3)] for w in words if s0 * 1000 <= w["start"] < s1 * 1000]}
    (ik / "ipucu.json").write_text(json.dumps(ipucu, ensure_ascii=False, indent=1), encoding="utf-8")
    foley = oku(ik / "foley.json", [])
    sesler = []
    for k, f in enumerate(foley):
        if f["tur"] not in turler:
            raise SystemExit(f"unknown foley: {f['tur']} ({turler})")
        with wave.open(str(vd / "assets" / "foley" / f"{f['tur']}.wav")) as w_:
            fd = w_.getnframes() / w_.getframerate()
        sesler.append(f'      <audio id="fx{k}" class="clip" src="assets/foley/{f["tur"]}.wav" data-start="{f["t"]:.3f}" data-duration="{fd:.3f}" '
                      f'data-track-index="{4 + k % 3}" data-volume="{f.get("ses", 0.35) * a.foley_kazanc:.3f}"></audio>')
    from kopru import ekle
    sesler.extend(ekle(ik, vd, sb["scenes"], oku(ik / "kopru.json", [])))
    alt_host = ""
    if prof["altyazi"].get("acik"):
        (vd / "compositions" / "altyazi.html").write_text(altyazi_html(words, prof, vurgular, sure, [sc["edit"]["start"] / 1000 for sc in sb["scenes"]],
            [(sc["ekran_yazisi"], sc["edit"]["start"], sc["edit"]["end"]) for sc in sb["scenes"] if sc.get("ekran_yazisi")], dil), encoding="utf-8")
        alt_host = (f'      <div id="altyazi" data-composition-id="altyazi" data-composition-src="compositions/altyazi.html" data-start="0" '
                    f'data-duration="{sure:.3f}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:40"></div>')
    degis = "".join(f"{k}: {v}; " for k, v in palet.items())
    index = f"""<!doctype html>
<html lang="{a.lang}" data-resolution="{prof['resolution']}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <link rel="stylesheet" href="assets/props.css" />
    <link rel="stylesheet" href="assets/stil.css" />
    <script src="assets/stil.js"></script>
    <style>
      :root {{ {degis}}}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: var(--zemin); }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
    <script src="assets/logolar.js"></script>
    <script src="assets/kaynak.js"></script>
    <script src="assets/matter.min.js"></script>
    {dil_bas}
    <script src="assets/props.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{sure:.3f}" data-width="{W}" data-height="{H}" data-fps="{prof['fps']}">
{chr(10).join(hostlar)}
{alt_host}
      <audio id="anlatim" class="clip" src="assets/ses.wav" data-start="0" data-duration="{ses_sure:.3f}" data-track-index="3" data-volume="1"></audio>
{chr(10).join(sesler)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    (vd / "index.html").write_text(index, encoding="utf-8")
    print(f"video/ ready · {profil_ad} {W}x{H} · {len(hostlar)} scenes · {len(sesler)} foley · duration {sure:.2f} s")
    if eksik:
        print("missing scene files (write them from the pattern compositions/_ornek.html):", ", ".join(eksik))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
