#!/usr/bin/env python3
"""VL_cekirdek: core engine for narrated Manim lesson videos.

Contents
  * Voice: Google Cloud Text-to-Speech, Gemini 2.5 Pro TTS (Charon), cached in ses_onbellek/.
    With Turkish narration: SOYLENIS dictionary for foreign terms, reading of numbers and units.
  * Cards: high-resolution PNG cards made from PDF pages, title and footer cropped
    (the cropping logic comes from folien_hazirla.py).
  * VLSahnesi: title, card, coloured boxes in the right column, full-width board, anlat() matches speech and animation.

Environment variables
  DERS_DIL     language code of the narration (default tr-TR). For any other language the Turkish number
               reading and pronunciation rules are skipped and the box labels are English.
  DERS_MOTOR   gemini | sessiz (silent)
  DERS_SES_TEMIZ   1 | 0                      (default 1: removes low-level noise in pauses)
  DERS_SESSIZ  1 -> silent (quick trial)
  DERS_SES_BICIM   wav | mp3                  (default wav: 24 kHz LINEAR16, lossless)
  DERS_SES_KAZANC  volumeGainDb               (default -2.0: headroom against clipping)
  DERS_GEMINI_MODEL gemini-2.5-pro-tts        DERS_GEMINI_SES Charon     DERS_GEMINI_HIZ 1.0
  DERS_GEMINI_STIL  style instruction (prompt) for Gemini; EMPTY by default (it could be read aloud)
  DERS_PROJE   Google Cloud project ID (x-goog-user-project); otherwise from the gcloud config
  DERS_TOPLA   <file.jsonl> -> collect the narration texts without producing speech
  DERS_SES_KLASOR  cache folder (default: ses_onbellek/ next to the script)
  DERS_TEMA    tahta (dark board, default) | acik (light)
  FOLIEN_TITEL_RGB  hex colour of the slide titles in your PDFs (default C50E1F); used for cropping

Command line
  python VL_cekirdek.py kartlar <output> V1A=<pdf>[:pages] S1=<script.pdf>:fig EK1=<notes.pdf>:full
  python VL_cekirdek.py uret <texts.jsonl> [--klasor ses_onbellek] [--is 8]   (standard library + gcloud only)
  python VL_cekirdek.py soylenis "text"        (show the pronunciation)
  python VL_cekirdek.py dene ["text"]          (one trial)
  python VL_cekirdek.py karsilastir [folder]   (speaks the same paragraph with several settings: A/B listening)
  python VL_cekirdek.py test                   (pronunciation tests)
"""
from __future__ import annotations

import base64
import inspect
import hashlib
import json
import math
import struct
import wave
import os
import re
import subprocess
import sys
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# ----------------------------------------------------------------------------------------------
# 1) Pronunciation dictionary (goes to the voice only, not to the screen)
# ----------------------------------------------------------------------------------------------
DIL = os.environ.get("DERS_DIL", "tr-TR")
TURKCE = DIL.lower().startswith("tr")
TITEL_RENK = int(os.environ.get("FOLIEN_TITEL_RGB", "C50E1F").lstrip("#"), 16)

SOYLENIS: dict[str, str] = {}
KISALTMA: dict[str, str] = {
    "IGBT": "i ge be te", "MOSFET": "mos fet", "GTO": "ge te o", "PFC": "pe ef se",
    "DC": "de se", "AC": "a se", "PV": "pe fau",
    "HF": "ha ef", "VL": "fe el", "UE": "u e",
}


def soylenis_ekle(d: dict[str, str]):
    SOYLENIS.update(d)


# --- reading of numbers and units in Turkish (SKILL.md, section 7.5) ---
_BIR = ["sıfır","bir","iki","üç","dört","beş","altı","yedi","sekiz","dokuz"]
_ON = ["","on","yirmi","otuz","kırk","elli","altmış","yetmiş","seksen","doksan"]


def tam_oku(n: int) -> str:
    if n < 0: return "eksi " + tam_oku(-n)
    if n < 10: return _BIR[n]
    parca = []
    for deger, ad in ((10**12,"trilyon"),(10**9,"milyar"),(10**6,"milyon"),(1000,"bin")):
        if n >= deger:
            q, n = divmod(n, deger)
            parca.append(ad if (deger == 1000 and q == 1) else tam_oku(q) + " " + ad)
    if n >= 100:
        q, n = divmod(n, 100)
        parca.append("yüz" if q == 1 else _BIR[q] + " yüz")
    if n >= 10:
        parca.append(_ON[n // 10]); n %= 10
    if n: parca.append(_BIR[n])
    return " ".join(parca)


def kesir_oku(s: str) -> str:
    bas = len(s) - len(s.lstrip("0"))
    kalan = s.lstrip("0")
    return " ".join(["sıfır"] * bas + ([tam_oku(int(kalan))] if kalan else []))


BIRIM = {
    "kΩ":"kiloohm","MΩ":"megaohm","mΩ":"miliohm","Ω":"ohm","kV":"kilovolt","mV":"milivolt","µV":"mikrovolt","V":"volt",
    "kA":"kiloamper","mA":"miliamper","µA":"mikroamper","nA":"nanoamper","A":"amper",
    "MW":"megavat","kW":"kilovat","mW":"milivat","W":"vat","GHz":"gigahertz","MHz":"megahertz","kHz":"kilohertz","Hz":"hertz",
    "mF":"milifarad","µF":"mikrofarad","nF":"nanofarad","pF":"pikofarad","F":"farad",
    "mH":"milihenri","µH":"mikrohenri","nH":"nanohenri","H":"henri",
    "ms":"milisaniye","µs":"mikrosaniye","ns":"nanosaniye","ps":"pikosaniye","s":"saniye",
    "meV":"milielektronvolt","eV":"elektronvolt","K":"kelvin",
    "km":"kilometre","cm":"santimetre","mm":"milimetre","µm":"mikrometre","nm":"nanometre","m":"metre",
    "cm³":"santimetre küp","cm^-3":"bölü santimetre küp","cm⁻³":"bölü santimetre küp","dB":"desibel","rad":"radyan","S":"siemens","mS":"milisiemens",
    "J":"jul",
    # fields and circuits
    "°C":"santigrat derece","°":"derece","rad/s":"radyan bölü saniye","V/m":"volt bölü metre","kV/m":"kilovolt bölü metre",
    "A/m":"amper bölü metre","Ω·m":"ohm metre","Ωm":"ohm metre","mT":"militesla","µT":"mikrotesla","Wb":"veber","mWb":"miliveber",
    "mC":"milikulon","µC":"mikrokulon","nC":"nanokulon","kWh":"kilovatsaat","Wh":"vatsaat","kVA":"kilovolt amper","VA":"volt amper",
    "MHz":"megahertz","mHz":"milihertz",
}
_UST = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def _sayi(m):
    isaret, tam, ayr, kes = m.group("i") or "", m.group("t"), m.group("a"), m.group("k")
    tam = tam.replace(" ","").replace(" ","")
    if ayr == "." and kes and len(kes) == 3 and len(tam) <= 3 and not tam.startswith("0") and not m.group("devam"):
        # "1.250" is ambiguous: in Turkish it counts as thousands. Write decimals with a comma (tr_sayi).
        tam, kes = tam + kes, None
    if "." in tam: tam = tam.replace(".", "")
    s = tam_oku(int(tam))
    if kes: s += " virgül " + kesir_oku(kes)
    return ("eksi " if isaret in "-−–" and isaret else "") + s


SAYI = re.compile(r"(?P<i>(?<![\w)])[-−])?(?P<t>[1-9]\d{0,2}(?:\.\d{3})+(?!\d)|\d+)(?:(?P<a>[,.])(?P<k>\d+)(?P<devam>[.,]\d)?)?")


def sayilari_oku(t: str) -> str:
    t = re.sub(r"(\d)\s*[·×x*]\s*10\s*\^?\s*\{?([-−]?\d+)\}?", lambda m: m.group(1)+" çarpı on üzeri "+m.group(2), t)
    t = re.sub(r"\b10\s*\^\s*\{?([-−]?\d+)\}?", r"on üzeri \1", t)
    t = re.sub(r"10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "on üzeri " + m.group(1).translate(_UST), t)
    t = re.sub(r"%\s*(\d[\d.,]*)", r"yüzde \1", t)
    t = re.sub(r"(\d[\d.,]*)\s*%", r"yüzde \1", t)
    t = re.sub(r"(\d)\s+[-−]\s+(\d)", r"\1 eksi \2", t)      # "5 - 3": with spaces = minus
    t = re.sub(r"(\d)\s*[–—]\s*(\d)", r"\1 ile \2", t)        # "5–10": dash = range
    t = re.sub(r"(\d)-(\d)", r"\1 ile \2", t)                   # "5-10": hyphen without spaces = range
    t = re.sub(r"(\d)\s*/\s*(\d)", r"\1 bölü \2", t)
    t = t.replace("μ", "µ")
    t = re.sub(r"(?<![\w])([A-Za-z])(\d+)(?!\d)", r"\1 \2", t)   # R1 -> "R bir"
    birimler = "|".join(sorted(map(re.escape, BIRIM), key=len, reverse=True))
    t = re.sub(r"(\d)\s*(" + birimler + r")(?![\wäöü])", lambda m: m.group(1) + " " + BIRIM[m.group(2)], t)
    t = SAYI.sub(_sayi, t)
    t = re.sub(r"üzeri [-−]\s*", "üzeri eksi ", t)
    return t


def tr_sayi(x: float, basamak: int = 2, sifir_kirp: bool = True) -> str:
    """Number for the narration: decimal comma, no thousands separator. tr_sayi(0.005, 3) -> '0,005'."""
    s = f"{x:.{basamak}f}"
    if sifir_kirp and "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",").replace("-", "−")


BELIRSIZ = re.compile(r"(?<![\d.,])[1-9]\d{0,2}\.\d{3}(?![\d.,])")


def okunus_uyarilari(metin: str) -> list[str]:
    """Returns ambiguous spellings (is '1.250' thousands or decimal?)."""
    return [m.group(0) for m in BELIRSIZ.finditer(re.sub(r"\$[^$]*\$", "", metin))]


def okunus(metin: str) -> str:
    """Turns on-screen text into the text to be spoken."""
    t = metin
    t = re.sub(r"<[^>]+>", "", t)                      # <sub> etc.
    t = t.replace("$", "")
    if not TURKCE:
        for k in sorted(SOYLENIS, key=len, reverse=True):
            t = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", lambda m: SOYLENIS[k], t)
        return re.sub(r"\s+", " ", t).strip()
    t = sayilari_oku(t)
    # longer expressions first
    for k in sorted(SOYLENIS, key=len, reverse=True):
        t = re.sub(r"(?<![\wäöüÄÖÜß])" + re.escape(k) + r"(?![\wäöüÄÖÜß])", SOYLENIS[k], t)
    for k, v in KISALTMA.items():
        t = re.sub(r"(?<![\w])" + re.escape(k) + r"(?![\w])", v, t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


# ----------------------------------------------------------------------------------------------
# 2) Speech
# ----------------------------------------------------------------------------------------------
def _motor():
    if os.environ.get("DERS_SESSIZ") == "1":
        return "sessiz"
    m = os.environ.get("DERS_MOTOR", "gemini")
    if m != "gemini":
        if m not in _UYARILDI:
            print(f"WARNING: DERS_MOTOR={m} is not supported; using Gemini TTS.", file=sys.stderr)
            _UYARILDI.add(m)
        m = "gemini"
    return m


_UYARILDI: set = set()


def _ses_ayar(motor=None):
    return _bicim_ekle({"motor": "gemini",
                        "model": os.environ.get("DERS_GEMINI_MODEL", "gemini-2.5-pro-tts"),
                        "ses": os.environ.get("DERS_GEMINI_SES", "Charon"),
                        "stil": os.environ.get("DERS_GEMINI_STIL", ""),   # empty, so that no instruction is read aloud
                        "hiz": float(os.environ.get("DERS_GEMINI_HIZ", "1.0"))})


def _bicim_ekle(ayar: dict) -> dict:
    """wav (default): lossless 24 kHz + headroom. mp3: compressed."""
    if os.environ.get("DERS_SES_BICIM", "wav").lower() == "wav":
        ayar["bicim"] = "wav"
        ayar["kazanc"] = float(os.environ.get("DERS_SES_KAZANC", "-2.0"))
        if os.environ.get("DERS_SES_TEMIZ", "1") != "0":
            ayar["temiz"] = True
    return ayar


def ses_uzanti(ayar: dict) -> str:
    return ".wav" if ayar.get("bicim") == "wav" else ".mp3"


def ses_anahtar(metin_okunus: str, ayar: dict) -> str:
    h = hashlib.sha1((json.dumps(ayar, sort_keys=True) + "|" + metin_okunus).encode("utf-8")).hexdigest()
    return h[:20]


_TOKEN = {"t": None}
_TOKEN_KILIT = threading.Lock()


def _gcloud(*args) -> str:
    exe = "gcloud.cmd" if os.name == "nt" else "gcloud"
    return subprocess.run([exe, *args], capture_output=True, text=True, check=True).stdout.strip()


def _token():
    with _TOKEN_KILIT:
        if _TOKEN["t"] is None:
            _TOKEN["t"] = _gcloud("auth", "application-default", "print-access-token")
        return _TOKEN["t"]


def _proje():
    p = os.environ.get("DERS_PROJE")
    if p:
        return p
    try:
        return _gcloud("config", "get-value", "project") or None
    except Exception:
        return None


def sessizlik_temizle(yol, esik_db=-50.0, min_sure=0.06, rampa=0.012, pencere=0.005):
    """Fades low-level quantisation noise between words to complete silence."""
    with wave.open(str(yol), "rb") as w:
        p = w.getparams(); n = w.getnframes(); sr = w.getframerate()
        if p.sampwidth != 2 or p.nchannels != 1:
            return False
        x = list(struct.unpack("<%dh" % n, w.readframes(n)))
    win = max(1, int(sr * pencere)); esik = 32768 * 10 ** (esik_db / 20)
    nw = (n + win - 1) // win
    sessiz = []
    for k in range(nw):
        seg = x[k * win:(k + 1) * win]
        rms = math.sqrt(sum(v * v for v in seg) / len(seg)) if seg else 0
        sessiz.append(rms < esik)
    # keep short silent parts (closures of consonants)
    min_w = int(min_sure / pencere); k = 0
    while k < nw:
        if sessiz[k]:
            j = k
            while j < nw and sessiz[j]: j += 1
            if j - k < min_w:
                for t in range(k, j): sessiz[t] = False
            k = j
        else:
            k += 1
    # gain per sample: silence=0, speech=1, with a ramp
    g = [0.0 if s else 1.0 for s in sessiz]
    r = max(1, int(rampa / pencere))
    yumus = g[:]
    for k in range(nw):          # open early before speech, close slowly after it
        if g[k] == 0.0:
            d = min([abs(k - t) for t in range(max(0, k - r), min(nw, k + r + 1)) if g[t] == 1.0] or [r + 1])
            yumus[k] = max(0.0, 1.0 - d / (r + 1))
    y = []
    for i, v in enumerate(x):
        k = i // win
        a = yumus[k]; b = yumus[min(k + 1, nw - 1)]
        f = (i % win) / win
        y.append(int(round(v * (a + (b - a) * f))))
    with wave.open(str(yol), "wb") as w:
        w.setparams(p); w.writeframes(struct.pack("<%dh" % n, *y))
    return True


def sentezle(metin_okunus: str, ayar: dict, hedef: Path):
    """Google Cloud TTS v1 text:synthesize -> WAV (LINEAR16, 24 kHz) or MP3."""
    if ayar.get("bicim") == "wav":
        ses_cfg = {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000,
                   "speakingRate": ayar["hiz"], "volumeGainDb": ayar.get("kazanc", 0.0)}
    else:
        ses_cfg = {"audioEncoding": "MP3", "speakingRate": ayar["hiz"]}
    metin_okunus = re.sub(r"\s*\[pause[^\]]*\]\s*", " ", metin_okunus).strip()   # Gemini does not know this markup
    girdi = {"text": metin_okunus}
    if (ayar.get("stil") or "").strip():   # empty style -> no prompt is sent
        girdi["prompt"] = ayar["stil"]
    govde = {"input": girdi,
             "voice": {"languageCode": DIL, "name": ayar["ses"], "modelName": ayar.get("model", "gemini-2.5-pro-tts")},
             "audioConfig": ses_cfg}
    basliklar = {"Authorization": "Bearer " + _token(), "Content-Type": "application/json; charset=utf-8"}
    pr = _proje()
    if pr:
        basliklar["x-goog-user-project"] = pr
    istek = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize",
                                   data=json.dumps(govde).encode("utf-8"), headers=basliklar)
    import time
    for deneme in range(8):
        try:
            with urllib.request.urlopen(istek, timeout=300) as r:
                veri = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if e.code in (429, 500, 502, 503, 504) and deneme < 7:
                time.sleep(min(90, 5 * 2 ** deneme)); continue
            raise RuntimeError(f"TTS error {e.code}: {msg[:400]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if deneme < 7:
                time.sleep(min(90, 5 * 2 ** deneme)); continue
            raise RuntimeError(f"TTS network error: {e}")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    import uuid
    tmp = hedef.with_name(f"{hedef.stem}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")   # no collision between parallel processes
    tmp.write_bytes(base64.b64decode(veri["audioContent"]))
    if ayar.get("temiz"):
        sessizlik_temizle(tmp)   # remove noise in pauses
    tmp.replace(hedef)


_SURE: dict[str, float] = {}


def sure_olc(yol: Path) -> float:
    k = str(yol)
    if k in _SURE:
        return _SURE[k]
    if k.endswith(".wav"):
        import wave
        with wave.open(k, "rb") as w:
            _SURE[k] = w.getnframes() / w.getframerate()
        return _SURE[k]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(yol)], capture_output=True, text=True).stdout
    _SURE[k] = float(out.strip())
    return _SURE[k]


def tahmini_sure(metin_okunus: str) -> float:
    return max(1.2, len(metin_okunus) / 14.5 + 0.4)


# ----------------------------------------------------------------------------------------------
# 3) Cards (PNG): cropping logic of folien_hazirla.py + raster output
# ----------------------------------------------------------------------------------------------
def _kart_raster(doc, pno, clip, cikti, ad, meta, baslik="", sil=()):
    import pymupdf as fitz
    tmp = fitz.open()
    tmp.insert_pdf(doc, from_page=pno, to_page=pno)
    pg = tmp[0]
    W, H = pg.rect.width, pg.rect.height
    for b in pg.get_text("dict")["blocks"]:   # remove only the coloured title text
        for l in b.get("lines", []):
            for sp in l["spans"]:
                r = fitz.Rect(sp["bbox"])
                if sp["text"].strip() and sp["color"] == TITEL_RENK and sp["size"] >= 9 and r.y0 < 0.3 * H and (r & clip):
                    pg.add_redact_annot(r + (-1, -1, 1, 1), fill=(1, 1, 1))
    if str(baslik).startswith("Bild"):   # script: remove lines of body text that reach into the figure
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                r = fitz.Rect(l["bbox"])
                ciz_ust = min([fitz.Rect(d["rect"]).y0 for d in pg.get_drawings() if fitz.Rect(d["rect"]).intersects(clip)
                               and fitz.Rect(d["rect"]).width < 0.95 * W] +
                              [fitz.Rect(i["bbox"]).y0 for i in pg.get_image_info() if fitz.Rect(i["bbox"]).intersects(clip)]
                              + [clip.y1])
                if (r & clip) and ((r.width > 0.45 * W and r.y1 < clip.y0 + 0.6 * clip.height) or r.y1 < ciz_ust - 1):
                    pg.add_redact_annot(r + (-1, -1, 1, 1), fill=(1, 1, 1))
    else:   # slides: logos in the footer
        clip = fitz.Rect(clip.x0, clip.y0, clip.x1, min(clip.y1, clip.y1 - 6))
    for i in pg.get_image_info():   # logo in the top right corner
        r = fitz.Rect(i["bbox"])
        if r.x0 > 0.72 * W and r.y1 < 0.26 * H and (r & clip):
            pg.add_redact_annot(r, fill=(1, 1, 1))
    pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE,
                        graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
    olcek = min(3.2, 2600 / max(clip.width, clip.height))
    pix = pg.get_pixmap(clip=clip, matrix=fitz.Matrix(olcek, olcek), alpha=False)
    from PIL import Image, ImageOps
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    bb = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb:
        p = 14
        im = im.crop((max(bb[0] - p, 0), max(bb[1] - p, 0), min(bb[2] + p, im.width), min(bb[3] + p, im.height)))
    im.save(str(cikti / f"{ad}.png"))
    meta[ad] = {"w": round(clip.width, 2), "h": round(clip.height, 2), "baslik": baslik, "sayfa": pno + 1}


def kartlar(cikti: str, *specs: str):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import folien_hazirla as fh
    fh.kart_yap = _kart_raster
    sys.argv = ["folien_hazirla", cikti, *specs]
    fh.main()


# ----------------------------------------------------------------------------------------------
# 4) Manim scene base
# ----------------------------------------------------------------------------------------------
try:
    from manim import *  # noqa
    import numpy as np
    _MANIM = True
except Exception:  # the command line (uret) also works without manim
    _MANIM = False

TEMALAR = {
    "tahta": dict(ZEMIN="#14161B", MUREKKEP="#F2EFE6", GRI="#9AA3AF", ACIK_GRI="#2B3039",
                  MAVI="#4EA8FF", ACIK_MAVI="#7FD6FF", YESIL="#3DDC97", TURUNCU="#FFB347",
                  MOR="#C792EA", SARI="#FFE066", PEMBE="#FF7AA8", VURGU_KIRMIZI="#E5484D"),
    "acik": dict(ZEMIN="#F6F5F1", MUREKKEP="#1E2328", GRI="#6B7280", ACIK_GRI="#D9D9D4",
                 MAVI="#1F5FA8", ACIK_MAVI="#3FA7D6", YESIL="#2E8B57", TURUNCU="#D9771E",
                 MOR="#7B4FA0", SARI="#C9A227", PEMBE="#C2185B", VURGU_KIRMIZI="#C50E1F"),
}
DERS_TEMA = os.environ.get("DERS_TEMA", "tahta")
globals().update(TEMALAR[DERS_TEMA])
KOYU = DERS_TEMA == "tahta"
FONT = "Inter"
ANIM_SINIR = 2.2

KUTU_TUR = {
    # type: (colour, label)
    "konu": (MAVI, "KONU"), "formel": (VURGU_KIRMIZI, "FORMÜL"), "cozum": (YESIL, "ÇÖZÜM"),
    "ornek": (MOR, "ÖRNEK"), "kontrol": ("#4FD1C5" if KOYU else "#138A8A", "KONTROL"), "dikkat": (TURUNCU, "DİKKAT"),
    "terim": (MOR if KOYU else "#4B6A88", "TERİM"), "soru": (SARI if KOYU else "#4338CA", "SORU"),
    "ozet": (MUREKKEP, "ÖZET"), "hata": (PEMBE if KOYU else "#B91C1C", "SIK HATA"),
    "sinav": ("#F5C451" if KOYU else "#A16207", "SINAVDA"), "sezgi": ("#F6AD55" if KOYU else "#B7791F", "SEZGİ"),
    "turetme": ("#4FD1C5" if KOYU else "#0F766E", "TÜRETME"), "not": (GRI, "NOT"),
}

if not TURKCE:
    _EN = {"konu": "TOPIC", "formel": "FORMULA", "cozum": "SOLUTION", "ornek": "EXAMPLE", "kontrol": "CHECK",
           "dikkat": "WARNING", "terim": "TERM", "soru": "QUESTION", "ozet": "SUMMARY", "hata": "COMMON MISTAKE",
           "sinav": "EXAM", "sezgi": "INTUITION", "turetme": "DERIVATION", "not": "NOTE"}
    KUTU_TUR = {k: (renk, _EN[k]) for k, (renk, _) in KUTU_TUR.items()}

SOL_X = (-6.9, 1.15)      # left area (card / drawing)
SAG_X = (1.45, 6.95)      # right column (boxes)
UST_Y = 2.85              # upper limit of the content (below the title)
ALT_Y = -3.75


class Hemen:
    """Container for animations played at once at the start of the narration."""
    def __init__(self, *animler):
        self.animler = [a for a in animler if a is not None]


def _kacir(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") \
        .replace("&lt;sub&gt;", "<sub>").replace("&lt;/sub&gt;", "</sub>") \
        .replace("&lt;sup&gt;", "<sup>").replace("&lt;/sup&gt;", "</sup>") \
        .replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>") \
        .replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>")


if _MANIM:
    config.background_color = ZEMIN
    config.frame_rate = 30
    Tex.set_default(color=MUREKKEP)
    MathTex.set_default(color=MUREKKEP)

    def yazi(s: str, boy=24, renk=MUREKKEP, kalin=False, genislik=None, satir_arasi=None):
        """Pango text. boy ~ point size; 24 reads well at 1080p."""
        s = _kacir(s)
        if kalin:
            s = f"<b>{s}</b>"
        m = MarkupText(s, font=FONT, color=renk, font_size=boy)
        if genislik and m.width > genislik and "<" in s and not kalin:
            # wrap tagged text: close open tags at the end of a line and open them again on the next
            kel = s.split(" ")
            satirlar, cur, acik = [], [], []

            def kapat(t, ac):
                return "".join(f"<{x}>" for x in ac[0]) + t + "".join(f"</{x}>" for x in reversed(ac[1]))
            bas_acik = []
            for k in kel:
                aday = " ".join(cur + [k])
                yeni_acik = list(bas_acik)
                for tg in re.findall(r"<(/?)(\w+)>", aday):
                    if tg[0]:
                        if tg[1] in yeni_acik:
                            yeni_acik.remove(tg[1])
                    else:
                        yeni_acik.append(tg[1])
                metin = kapat(aday, (bas_acik, yeni_acik))
                if cur and MarkupText(metin, font=FONT, font_size=boy).width > genislik:
                    onceki = " ".join(cur)
                    o_acik = list(bas_acik)
                    for tg in re.findall(r"<(/?)(\w+)>", onceki):
                        if tg[0]:
                            if tg[1] in o_acik:
                                o_acik.remove(tg[1])
                        else:
                            o_acik.append(tg[1])
                    satirlar.append(kapat(onceki, (bas_acik, o_acik)))
                    bas_acik = o_acik
                    cur = [k]
                else:
                    cur.append(k)
            son_acik = list(bas_acik)
            for tg in re.findall(r"<(/?)(\w+)>", " ".join(cur)):
                if tg[0]:
                    if tg[1] in son_acik:
                        son_acik.remove(tg[1])
                else:
                    son_acik.append(tg[1])
            satirlar.append(kapat(" ".join(cur), (bas_acik, son_acik)))
            g = VGroup(*[MarkupText(x, font=FONT, color=renk, font_size=boy) for x in satirlar])
            g.arrange(DOWN, aligned_edge=LEFT, buff=satir_arasi or 0.12)
            if g.width > genislik:
                g.scale_to_fit_width(genislik)
            return g
        if genislik and m.width > genislik:
            # wrap words: break lines by hand
            kelimeler = re.sub(r"<[^>]+>", "", s).split(" ") if "<" not in s else None
            if kelimeler:
                satirlar, cur = [], ""
                for k in kelimeler:
                    aday = (cur + " " + k).strip()
                    if MarkupText(aday, font=FONT, font_size=boy).width > genislik and cur:
                        satirlar.append(cur); cur = k
                    else:
                        cur = aday
                satirlar.append(cur)
                g = VGroup(*[MarkupText((f"<b>{x}</b>" if kalin else x), font=FONT,
                                        color=renk, font_size=boy) for x in satirlar])
                g.arrange(DOWN, aligned_edge=LEFT, buff=satir_arasi or 0.12)
                return g
            m.scale_to_fit_width(genislik)
        return m

    def formul(tex: str, boy=34, renk=MUREKKEP):
        return MathTex(tex, font_size=boy, color=renk)

    def satir(icerik, boy=24, renk=MUREKKEP, genislik=None, fboy=None):
        """'text $tex$ text' -> side by side; only $...$ -> formula; a Mobject is returned as it is."""
        if isinstance(icerik, Mobject):
            return icerik
        s = icerik.strip()
        parca = re.split(r"(\$[^$]+\$)", s)
        parca = [p for p in parca if p.strip()]
        if len(parca) == 1 and parca[0].startswith("$"):
            m = formul(parca[0][1:-1], boy=fboy or boy * 1.45, renk=renk)
        elif all(not p.startswith("$") for p in parca):
            return yazi(s, boy=boy, renk=renk, genislik=genislik)
        else:
            jetonlar = []
            for p in parca:
                if p.startswith("$"):
                    jetonlar.append(formul(p[1:-1], boy=fboy or boy * 1.3, renk=renk))
                else:
                    for w in p.split():
                        jetonlar.append(MarkupText(_kacir(w), font=FONT, color=renk, font_size=boy))
            bosluk = 0.11
            sinir = genislik or 1e9
            satirlar, cur, cw = [], [], 0.0
            for j in jetonlar:
                if cur and cw + bosluk + j.width > sinir:
                    satirlar.append(cur); cur, cw = [], 0.0
                cur.append(j); cw += (bosluk if len(cur) > 1 else 0) + j.width
            if cur:
                satirlar.append(cur)
            gruplar = []
            for row in satirlar:
                g = VGroup(*row).arrange(RIGHT, buff=bosluk)
                gruplar.append(g)
            m = VGroup(*gruplar).arrange(DOWN, aligned_edge=LEFT, buff=0.12) if len(gruplar) > 1 else gruplar[0]
        if genislik and m.width > genislik:
            m.scale_to_fit_width(genislik)
        return m

    def kutu_yap(tur: str, *satirlar, baslik: str | None = None, genislik=5.85, boy=22):
        renk, etiket = KUTU_TUR.get(tur, (GRI, tur.upper()))
        ic_gen = genislik - 0.5
        icerik = VGroup(*[satir(s, boy=boy, genislik=ic_gen) for s in satirlar])
        icerik.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        for m in icerik:
            if isinstance(m, MathTex):
                m.set_x(0)
        ust = VGroup()
        et = MarkupText(f"<b>{etiket}</b>", font=FONT, font_size=14, color=renk)
        ust.add(et)
        if baslik:
            bt = yazi(baslik, boy=boy, renk=MUREKKEP, kalin=True, genislik=ic_gen - et.width - 0.3)
            ust.add(bt)
            ust.arrange(RIGHT, buff=0.22, aligned_edge=DOWN)
        govde = VGroup(ust, icerik).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        # centre the formulas
        for m in icerik:
            if isinstance(m, MathTex):
                m.set_x(govde.get_x())
        h = govde.height + 0.38
        cer = RoundedRectangle(corner_radius=0.1, width=genislik, height=h,
                               stroke_color=renk, stroke_width=(0.8 if KOYU else 1.6), stroke_opacity=(0.5 if KOYU else 1),
                               fill_color=(renk if KOYU else WHITE), fill_opacity=(0.10 if KOYU else 1))
        serit = Rectangle(width=0.09, height=h - 0.12, stroke_width=0, fill_color=renk, fill_opacity=1)
        serit.move_to(cer.get_left() + RIGHT * 0.1)
        govde.move_to(cer).align_to(cer, LEFT).shift(RIGHT * 0.3)
        return VGroup(cer, serit, govde)

    class VLSahnesi(Scene):
        VL_ETIKET = ""          # label in the top right corner, e.g. "Ch. 1 · Part 2"
        KART_KLASOR = None      # folder with the slide cards (Path)
        SES_KLASOR = None

        # ----------------------------------------------------- set-up
        def setup(self):
            self._baslik = None
            self._sag = []          # boxes in the right column
            self._sag_y = UST_Y
            self._tahta = []
            self._tahta_y = UST_Y
            self._kart = None
            self._topla = os.environ.get("DERS_TOPLA")
            self._ses_ayar = _ses_ayar()
            self._ses_klasor = Path(os.environ.get("DERS_SES_KLASOR") or self.SES_KLASOR or
                                    Path(sys.argv[0]).resolve().parent / "ses_onbellek")
            self._sure_cache = {}
            if self.VL_ETIKET:
                e = MarkupText(self.VL_ETIKET, font=FONT, font_size=16, color=GRI)
                e.to_corner(UR, buff=0.3)
                self.add(e)
            cizgi = Line(LEFT * 7.11, RIGHT * 7.11, stroke_width=1, color=ACIK_GRI).set_y(3.05)
            self.add(cizgi)

        # ----------------------------------------------------- speech
        def _ses(self, metin: str):
            ok = okunus(metin)
            if self._topla:
                with open(self._topla, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"metin": metin, "okunus": ok, "anahtar": ses_anahtar(ok, self._ses_ayar),
                                        "ayar": self._ses_ayar}, ensure_ascii=False) + "\n")
            if _motor() == "sessiz" or self._topla:
                return None, tahmini_sure(ok)
            yol = self._ses_klasor / (ses_anahtar(ok, self._ses_ayar) + ses_uzanti(self._ses_ayar))
            if not yol.exists():
                sentezle(ok, self._ses_ayar, yol)
            return yol, sure_olc(yol)

        def anlat(self, metin: str, *adimlar, son_bekle=0.25):
            yol, sure = self._ses(metin)
            if yol is not None:
                self.add_sound(str(yol))
            hemen, normal = [], []
            for a in adimlar:
                if isinstance(a, str) and a == "TEMIZ":
                    a = self.sag_temizle()
                if a is None:
                    continue
                if isinstance(a, Hemen):
                    hemen.extend(a.animler)
                elif isinstance(a, (list, tuple)) and len(a) == 2 and isinstance(a[1], (int, float)):
                    normal.append(a)
                else:
                    normal.append((a, None))
            kalan = sure + son_bekle
            if hemen:
                rt = min(0.6, max(0.2, kalan * 0.15))
                self.play(*hemen, run_time=rt)
                kalan -= rt
            if normal:
                agir = [w if w is not None else 1.0 for _, w in normal]
                top = sum(agir)
                for (anim, w), a in zip(normal, agir):
                    dilim = kalan * a / top
                    if inspect.isfunction(anim) or inspect.ismethod(anim):
                        anim = anim()
                    if anim is None:
                        self.wait(max(dilim, 1 / 30))
                        continue
                    rt = dilim if w is not None else min(ANIM_SINIR, dilim)
                    rt = max(rt, 1 / 15)
                    if isinstance(anim, (list, tuple)):
                        self.play(*anim, run_time=rt)
                    else:
                        self.play(anim, run_time=rt)
                    if dilim - rt > 1 / 30:
                        self.wait(dilim - rt)
            else:
                if kalan > 1 / 30:
                    self.wait(kalan)

        # ----------------------------------------------------- title
        def baslik(self, de: str, tr: str = ""):
            """Top strip: [number badge] title / subtitle + coloured line."""
            vurgu = SARI if KOYU else VURGU_KIRMIZI
            m = re.match(r"^(\d+(?:\.\d+)*)\s+(.*)$", de)
            num, ad = (m.group(1), m.group(2)) if m else (None, de)
            b1 = MarkupText(f"<b>{_kacir(ad)}</b>", font=FONT, font_size=30, color=MUREKKEP)
            satir1 = VGroup(b1)
            if num:
                nt = MarkupText(f"<b>{num}</b>", font=FONT, font_size=22, color=ZEMIN)
                rz = RoundedRectangle(corner_radius=0.08, width=nt.width + 0.28, height=nt.height + 0.2,
                                      stroke_width=0, fill_color=vurgu, fill_opacity=1)
                nt.move_to(rz)
                satir1 = VGroup(VGroup(rz, nt), b1).arrange(RIGHT, buff=0.2)
            bas = VGroup(satir1)
            if tr:
                b2 = MarkupText(_kacir(tr), font=FONT, font_size=18, color=GRI)
                bas.add(b2)
            bas.arrange(DOWN, aligned_edge=LEFT, buff=0.07)
            if bas.width > 12.4:
                bas.scale_to_fit_width(12.4)
            bas.to_edge(LEFT, buff=0.35)
            bas.align_to([0, 3.13, 0], DOWN)
            cz = Line([bas.get_left()[0], 3.05, 0], [bas.get_right()[0] + 0.3, 3.05, 0], color=vurgu, stroke_width=3.5)
            g = VGroup(bas, cz)
            eski = self._baslik
            self._baslik = g
            gel = [FadeIn(bas, shift=RIGHT * 0.35), Create(cz)]
            if eski is None:
                return Hemen(*gel)
            return Hemen(FadeOut(eski, shift=LEFT * 0.2), *gel)

        # ----------------------------------------------------- cards
        def kart_mob(self, ad: str, genislik=None, yukseklik=None, kirp=None):
            """kirp=(left, top, right, bottom): share to crop, e.g. (0, 0.2, 0, 0)."""
            yol = Path(self.KART_KLASOR) / f"{ad}.png"
            if kirp:
                from PIL import Image
                pim = Image.open(yol).convert("RGB")
                w, h = pim.size
                pim = pim.crop((int(kirp[0] * w), int(kirp[1] * h), int(w - kirp[2] * w), int(h - kirp[3] * h)))
                im = ImageMobject(np.array(pim))
            else:
                im = ImageMobject(str(yol))
            im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
            gen = genislik or (SOL_X[1] - SOL_X[0])
            yuk = yukseklik or (UST_Y - ALT_Y - 0.1)
            im.scale_to_fit_width(gen)
            if im.height > yuk:
                im.scale_to_fit_height(yuk)
            cer = SurroundingRectangle(im, buff=0.06, stroke_color=ACIK_GRI, stroke_width=1.2,
                                       fill_color=WHITE, fill_opacity=1, corner_radius=(0.12 if KOYU else 0.04))
            return Group(cer, im)

        def kart_goster(self, ad: str, konum="sol", genislik=None, yukseklik=None, kirp=None):
            if ":" in ad and kirp is None:      # "S1_bild1_9:0,0.2,0,0"
                ad, k = ad.split(":", 1)
                kirp = tuple(float(x) for x in k.split(","))
            if konum == "tam":
                g = self.kart_mob(ad, genislik or 12.6, yukseklik or (UST_Y - ALT_Y - 0.1), kirp)
                g.move_to([0, (UST_Y + ALT_Y) / 2, 0])
            elif konum == "orta":
                g = self.kart_mob(ad, genislik or 9.5, yukseklik or (UST_Y - ALT_Y - 0.1), kirp)
                g.move_to([0, (UST_Y + ALT_Y) / 2, 0])
            else:
                g = self.kart_mob(ad, genislik, yukseklik, kirp)
                g.move_to([SOL_X[0] + g.width / 2, (UST_Y + ALT_Y) / 2 + 0.15, 0])
                if g.get_top()[1] > UST_Y:
                    g.align_to([0, UST_Y, 0], UP)
            eski = self._kart
            self._kart = g
            if eski is None:
                return Hemen(FadeIn(g))
            return Hemen(FadeOut(eski), FadeIn(g))

        def kart_kaldir(self):
            eski = self._kart
            self._kart = None
            return Hemen(FadeOut(eski)) if eski is not None else None

        # ----------------------------------------------------- boxes in the right column
        def kutu(self, tur, *satirlar, baslik=None, genislik=None, boy=22, x=None):
            gen = genislik or (SAG_X[1] - SAG_X[0])
            k = kutu_yap(tur, *satirlar, baslik=baslik, genislik=gen, boy=boy)
            cikis = []
            if self._sag_y - k.height < ALT_Y:
                cikis = [FadeOut(VGroup(*self._sag))] if self._sag else []
                self._sag = []
                self._sag_y = UST_Y
            if x is None:
                x = (SAG_X[0] + gen / 2) if gen <= (SAG_X[1] - SAG_X[0]) + 0.01 else 0
            k.move_to([x, self._sag_y - k.height / 2, 0])
            self._sag_y -= k.height + 0.16
            self._sag.append(k)
            if cikis:
                return Succession(cikis[0], FadeIn(k, shift=UP * 0.12), lag_ratio=1)
            return FadeIn(k, shift=UP * 0.12)

        def sag_temizle(self):
            eski = self._sag
            self._sag = []
            self._sag_y = UST_Y
            return Hemen(FadeOut(VGroup(*eski))) if eski else None

        # ----------------------------------------------------- full-width board (derivation)
        def tahta(self, icerik, boy=34, x=None, hiza="orta", renk=MUREKKEP, aralik=0.28):
            """Writes one line on the board (Write). icerik: '$tex$' / 'text $x$' / Mobject."""
            m = satir(icerik, boy=boy * 0.7 if not str(icerik).startswith("$") else boy * 0.7,
                      renk=renk, fboy=boy) if not isinstance(icerik, Mobject) else icerik
            if m.width > 13:
                m.scale_to_fit_width(13)
            if self._tahta_y - m.height < ALT_Y:
                return None
            m.move_to([0 if x is None else x, self._tahta_y - m.height / 2, 0])
            if hiza == "sol":
                m.set_x(-6.4 + m.width / 2)
            self._tahta_y -= m.height + aralik
            self._tahta.append(m)
            return Write(m) if isinstance(m, (MathTex, Tex)) else FadeIn(m, shift=RIGHT * 0.1)

        def tahta_temizle(self):
            eski = self._tahta
            self._tahta = []
            self._tahta_y = UST_Y
            return Hemen(FadeOut(VGroup(*eski))) if eski else None

        def tahta_y(self, y):
            self._tahta_y = y

        # ----------------------------------------------------- clear everything
        def temizle(self):
            mobs = [m for m in self.mobjects if m not in self._sabitler()]
            self._sag, self._sag_y = [], UST_Y
            self._tahta, self._tahta_y = [], UST_Y
            self._kart = None
            self.clear_updaters_all(mobs)
            return Hemen(*[FadeOut(m) for m in mobs]) if mobs else None

        def clear_updaters_all(self, mobs):
            for m in mobs:
                try:
                    m.clear_updaters()
                except Exception:
                    pass

        def _sabitler(self):
            s = [m for m in self.mobjects if isinstance(m, Line) and abs(m.get_y() - 3.05) < 1e-3 and m.width > 14]
            s += [m for m in self.mobjects if isinstance(m, MarkupText) and m.get_y() > 3.4 and m.get_x() > 5]
            if self._baslik is not None:
                s.append(self._baslik)
            return s

        # ----------------------------------------------------- unit: title + card + steps
        def birim(self, kart, de, tr, *adimlar, konum="sol"):
            """New subtopic: clear, title + card, then the steps.
            step: "narration" | ("narration", ("box type", line..., {"baslik": ..}), ...)
                  "F:<card>" changes the card, "TEMIZ" clears the right column, an Animation is allowed too."""
            ilk = [self.temizle(), self.baslik(de, tr)]
            if kart:
                ilk.append(self.kart_goster(kart, konum=konum))
            ilk = [x for x in ilk if x is not None]
            for i, ad in enumerate(adimlar):
                if isinstance(ad, str):
                    ad = (ad,)
                metin, *parcalar = ad
                animler = []
                if i == 0:
                    hep = []
                    for h in ilk:
                        hep.extend(h.animler)
                    animler.append(Hemen(*hep))
                for p in parcalar:
                    if isinstance(p, str) and p.startswith("F:"):
                        animler.append(self.kart_goster(p[2:], konum=konum))
                    elif p == "TEMIZ":
                        animler.append(self.sag_temizle())
                    elif isinstance(p, tuple) and p and isinstance(p[0], str) and p[0] in KUTU_TUR:
                        opts = p[-1] if isinstance(p[-1], dict) else {}
                        sat = p[1:-1] if opts else p[1:]
                        animler.append(self.kutu(p[0], *sat, **opts))
                    else:
                        animler.append(p)
                self.anlat(metin, *animler)
            if not adimlar:
                hep = []
                for h in ilk:
                    hep.extend(h.animler)
                self.play(*hep, run_time=0.6)

    # ------------------------------------------------------------------ helpers for drawing circuits
    D_RENK = MUREKKEP

    def tel(*noktalar, renk=D_RENK, kalinlik=3):
        return VMobject(stroke_color=renk, stroke_width=kalinlik).set_points_as_corners(
            [np.array([p[0], p[1], 0]) for p in noktalar])

    def dugum(p, renk=D_RENK):
        return Dot([p[0], p[1], 0], radius=0.06, color=renk)

    def kaynak(p, etiket=None, yon=DOWN, r=0.28, renk=D_RENK, etiket_sol=True):
        c = Circle(radius=r, stroke_color=renk, stroke_width=3).move_to([p[0], p[1], 0])
        cz = Line(c.get_top(), c.get_bottom(), stroke_color=renk, stroke_width=3)
        g = VGroup(c, cz)
        if etiket:
            ox = -1 if etiket_sol else 1
            ok = Arrow([p[0] + ox * 0.5, p[1] + 0.35, 0], [p[0] + ox * 0.5, p[1] - 0.35, 0], buff=0,
                       stroke_width=3, color=renk, max_tip_length_to_length_ratio=0.3)
            t = MathTex(etiket, font_size=30, color=renk).next_to(ok, LEFT if etiket_sol else RIGHT, buff=0.08)
            g.add(ok, t)
        return g

    def bobin(a, b, n=4, renk=D_RENK, etiket=None, yukari=True):
        a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        r = L / (2 * n)
        arcs = VGroup()
        for i in range(n):
            mrk = a + d * (r * (2 * i + 1))
            arc = Arc(radius=r, start_angle=PI, angle=-PI, stroke_color=renk, stroke_width=3).move_arc_center_to(mrk)
            arcs.add(arc)
        ang = np.arctan2(d[1], d[0])
        arcs.rotate(ang, about_point=a)
        g = VGroup(arcs)
        if etiket:
            g.add(MathTex(etiket, font_size=30, color=renk).next_to(arcs, UP if yukari else DOWN, buff=0.12))
        return g

    def diyot(p, yon=UP, renk=D_RENK, etiket=None, boy=0.42, etiket_yon=RIGHT):
        """yon: forward direction (anode -> cathode)."""
        s = boy / 2
        tri = Polygon([-s, s * 0.95, 0], [-s, -s * 0.95, 0], [s, 0, 0], stroke_color=renk, stroke_width=3)
        bar = Line([s, -s * 0.95, 0], [s, s * 0.95, 0], stroke_color=renk, stroke_width=3)
        g = VGroup(tri, bar)
        g.rotate(np.arctan2(yon[1], yon[0]), about_point=ORIGIN).move_to([p[0], p[1], 0])
        if etiket:
            g.add(MathTex(etiket, font_size=30, color=renk).next_to(g, etiket_yon, buff=0.12))
        return g

    def anahtar(a, b, acik=True, renk=D_RENK, etiket=None, etiket_yon=UP):
        """Switch between a and b; when open, the blade points up."""
        a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
        d = b - a
        n = np.array([-d[1], d[0], 0]) / np.linalg.norm(d)
        uc = b + (n * 0.35 * np.linalg.norm(d) - d * 0.05 if acik else 0)
        bicak = Line(a, uc, stroke_color=renk, stroke_width=3)
        g = VGroup(bicak, Dot(a, radius=0.05, color=renk), Dot(b, radius=0.05, color=renk))
        if etiket:
            g.add(MathTex(etiket, font_size=30, color=renk).next_to(VGroup(Line(a, b)), etiket_yon, buff=0.3))
        return g

    def direnc(a, b, renk=D_RENK, etiket=None, gen=0.28):
        a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
        d = b - a
        L = np.linalg.norm(d)
        r = Rectangle(width=L, height=gen, stroke_color=renk, stroke_width=3)
        r.rotate(np.arctan2(d[1], d[0])).move_to((a + b) / 2)
        g = VGroup(r)
        if etiket:
            g.add(MathTex(etiket, font_size=30, color=renk).next_to(r, RIGHT, buff=0.12))
        return g

    def kondansator(a, b, renk=D_RENK, etiket=None, gen=0.42):
        """Two plates in the middle of the vertical or horizontal line a-b."""
        a, b = np.array([a[0], a[1], 0.0]), np.array([b[0], b[1], 0.0])
        m = (a + b) / 2
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0], 0])
        p1 = Line(m - d * 0.07 - n * gen / 2, m - d * 0.07 + n * gen / 2, stroke_color=renk, stroke_width=4)
        p2 = Line(m + d * 0.07 - n * gen / 2, m + d * 0.07 + n * gen / 2, stroke_color=renk, stroke_width=4)
        t1 = Line(a, m - d * 0.07, stroke_color=renk, stroke_width=3)
        t2 = Line(m + d * 0.07, b, stroke_color=renk, stroke_width=3)
        g = VGroup(t1, p1, p2, t2)
        if etiket:
            g.add(MathTex(etiket, font_size=30, color=renk).next_to(VGroup(p1, p2), LEFT, buff=0.12))
        return g

    def akim_noktalari(yol: VMobject, n=8, renk=ACIK_MAVI, hiz=0.25, r=0.06):
        """Dots that flow along the path (updater). hiz: rounds per second."""
        g = VGroup(*[Dot(radius=r, color=renk) for _ in range(n)])
        t = ValueTracker(0)

        def guncelle(grp, dt):
            t.increment_value(dt * hiz)
            for i, d in enumerate(grp):
                d.move_to(yol.point_from_proportion((t.get_value() + i / n) % 1))
        g.add_updater(guncelle)
        guncelle(g, 0)
        return g

    def isaretle(mob, renk=VURGU_KIRMIZI, buff=0.08):
        return SurroundingRectangle(mob, color=renk, buff=buff, stroke_width=3, corner_radius=0.05)

    # ----------------------------------------------------- helpers for graphs
    def eksen(xr, yr, w, h, xl="t", yl="x(t)", konum=ORIGIN, renk=None, ucu=True):
        ax = Axes(x_range=xr, y_range=yr, x_length=w, y_length=h,
                  axis_config=dict(color=GRI, stroke_width=2, include_tip=ucu, tip_length=0.16)).move_to(konum)
        lx = MathTex(xl, font_size=30, color=GRI).next_to(ax.x_axis.get_end(), DOWN, buff=0.12)
        ly = MathTex(yl, font_size=30, color=renk or GRI).next_to(ax.y_axis.get_end(), RIGHT, buff=0.12)
        return ax, VGroup(lx, ly)

    def xisaret(ax, x, et, renk=GRI, boy=26):
        t = Line(ax.c2p(x, 0) + DOWN * 0.08, ax.c2p(x, 0) + UP * 0.08, color=renk, stroke_width=2)
        return VGroup(t, MathTex(et, font_size=boy, color=renk).next_to(t, DOWN, buff=0.08))

    def yisaret(ax, y, et, renk=GRI, boy=26):
        t = Line(ax.c2p(0, y) + LEFT * 0.08, ax.c2p(0, y) + RIGHT * 0.08, color=renk, stroke_width=2)
        return VGroup(t, MathTex(et, font_size=boy, color=renk).next_to(t, LEFT, buff=0.1))

    def bos(ax, x, y, renk):
        return Circle(radius=0.075, color=renk, stroke_width=2.5).move_to(ax.c2p(x, y)).set_fill(ZEMIN, 1)

    def dolu(ax, x, y, renk):
        return Dot(ax.c2p(x, y), radius=0.08, color=renk)

    def darbe(ax, t0, w, renk=SARI, kalin=5):
        """Dirac impulse: arrow with weight w at t0 (down if w<0)."""
        if abs(w) < 1e-3:
            w = 1e-3
        a, b = ax.c2p(t0, 0), ax.c2p(t0, w)
        uz = np.linalg.norm(b - a)
        return Arrow(a, b, buff=0, color=renk, stroke_width=kalin, tip_length=min(0.22, 0.6 * uz),
                     max_stroke_width_to_length_ratio=100, max_tip_length_to_length_ratio=0.6)

    def cizgi(ax, xs, ys, renk=MAVI, kalin=4):
        return ax.plot_line_graph(list(xs), list(ys), add_vertex_dots=False, line_color=renk, stroke_width=kalin)

    def kutu_at(tur, *satirlar, konum=(3.6, 0, 0), baslik=None, genislik=5.6, boy=22):
        k = kutu_yap(tur, *satirlar, baslik=baslik, genislik=genislik, boy=boy)
        k.move_to(np.array(konum, dtype=float))
        if k.get_top()[1] > 2.85:
            k.shift(DOWN * (k.get_top()[1] - 2.85))
        if k.get_bottom()[1] < -3.75:
            k.shift(UP * (-3.75 - k.get_bottom()[1]))
        return k

    def _kt(self, pos, tur, *sat, baslik=None, genislik=6.0, x=None, yerine=False, boy=22):
        """Places a box at the given centre and fits it on the screen; yerine=True replaces the previous kt box."""
        k = kutu_yap(tur, *sat, baslik=baslik, genislik=genislik, boy=boy)
        px = max(-6.95 + k.width / 2, min(6.95 - k.width / 2, pos[0]))
        py = max(-3.95 + k.height / 2, pos[1])
        k.move_to([px, py, 0])
        eski = getattr(self, "_son_kt", None) if yerine else None
        self._son_kt = k
        if eski is not None:
            return Succession(FadeOut(eski, run_time=0.3), FadeIn(k, shift=UP * 0.1), lag_ratio=1)
        return FadeIn(k, shift=UP * 0.1)

    if not hasattr(VLSahnesi, "kt"):
        VLSahnesi.kt = _kt


# ----------------------------------------------------------------------------------------------
# 5) Command line
# ----------------------------------------------------------------------------------------------
def _uret(jsonl: str, klasor: str, isler: int):
    kl = Path(klasor)
    kl.mkdir(parents=True, exist_ok=True)
    isler_l, gor = [], set()
    for sat in open(jsonl, encoding="utf-8"):
        if not sat.strip():
            continue
        d = json.loads(sat)
        if d["anahtar"] in gor:
            continue
        gor.add(d["anahtar"])
        hedef = kl / (d["anahtar"] + ses_uzanti(d["ayar"]))
        if not hedef.exists():
            isler_l.append((d["okunus"], d["ayar"], hedef))
    toplam_kar = sum(len(x[0]) for x in isler_l)
    print(f"{len(gor)} texts, {len(isler_l)} new recordings, {toplam_kar} characters", flush=True)
    hatalar = []

    def is_(x):
        try:
            sentezle(*x)
            return None
        except Exception as e:
            return f"{x[2].name}: {e}"
    with ThreadPoolExecutor(isler) as ex:
        for i, h in enumerate(ex.map(is_, isler_l)):
            if h:
                hatalar.append(h); print("ERROR", h, flush=True)
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{len(isler_l)}", flush=True)
    print("done, errors:", len(hatalar))
    return 1 if hatalar else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(0)
    if a[0] == "kartlar":
        kartlar(a[1], *a[2:])
    elif a[0] == "uret":
        kl = a[a.index("--klasor") + 1] if "--klasor" in a else str(Path(a[1]).resolve().parent / "ses_onbellek")
        n = int(a[a.index("--is") + 1]) if "--is" in a else 8
        sys.exit(_uret(a[1], kl, n))
    elif a[0] == "soylenis":
        print(okunus(" ".join(a[1:])))
    elif a[0] == "test":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import test_okunus
        sys.exit(test_okunus.main())
    elif a[0] == "karsilastir":
        # Speaks the same paragraph with several settings, for an A/B comparison by ear.
        kl = Path(a[1] if len(a) > 1 else "ses_karsilastirma")
        kl.mkdir(parents=True, exist_ok=True)
        par = ("Şimdi şu düğüme bakalım. Kaç akım giriyor, kaç akım çıkıyor? [pause short] "
               "Bir saniye, bu akımın yönünü bilmiyoruz, değil mi? Sorun değil: bir yön seçeriz, "
               "sonuç eksi çıkarsa yön tersmiş deriz. Direnç 4,7 kΩ, akım 1,12 mA. "
               "Buna Almancada Knotenregel diyoruz.")
        if not TURKCE:
            par = ("Let us look at this node. How many currents flow in, how many flow out? "
                   "We do not know the direction of this current, do we? No problem: we choose one, "
                   "and if the result is negative, it flows the other way. "
                   "In German this is called the Knotenregel.")
        else:
            soylenis_ekle({"Knotenregel": "Knooten reegel"})
        G = {"DERS_MOTOR": "gemini", "DERS_SES_BICIM": "wav", "DERS_GEMINI_MODEL": "gemini-2.5-pro-tts",
             "DERS_GEMINI_SES": "Charon"}
        denemeler = [
            ("A_Charon_1.00_temiz", {**G, "DERS_GEMINI_HIZ": "1.0", "DERS_SES_TEMIZ": "1"}, False),
            ("B_Charon_0.95_temiz", {**G, "DERS_GEMINI_HIZ": "0.95", "DERS_SES_TEMIZ": "1"}, False),
            ("C_Charon_1.05_temiz", {**G, "DERS_GEMINI_HIZ": "1.05", "DERS_SES_TEMIZ": "1"}, False),
            ("D_Charon_1.00_ham", {**G, "DERS_GEMINI_HIZ": "1.0", "DERS_SES_TEMIZ": "0"}, False),
            ("E_Charon_1.00_parcali", {**G, "DERS_GEMINI_HIZ": "1.0", "DERS_SES_TEMIZ": "1"}, True),
        ]
        for ad, env, parcali in denemeler:
            os.environ.update(env)
            ay = _ses_ayar()
            metin = par.replace("[pause short] ", "")
            try:
                if parcali:   # one request per sentence, to hear the effect of short pieces
                    import wave
                    cumleler = [c for c in re.split(r"(?<=[.?!])\s+", metin) if c.strip()]
                    parcalar = []
                    for i, c in enumerate(cumleler):
                        h = kl / f"_{ad}_{i}.wav"
                        sentezle(okunus(c), ay, h)
                        parcalar.append(h)
                    with wave.open(str(kl / f"{ad}.wav"), "wb") as out:
                        for i, h in enumerate(parcalar):
                            with wave.open(str(h), "rb") as w:
                                if i == 0:
                                    out.setparams(w.getparams())
                                out.writeframes(w.readframes(w.getnframes()))
                                out.writeframes(b"\x00\x00" * int(0.25 * w.getframerate()))
                else:
                    sentezle(okunus(metin), ay, kl / (ad + ses_uzanti(ay)))
                print("written:", ad)
            except Exception as e:
                print("ERROR", ad, e)
        print("folder:", kl.resolve())
    elif a[0] == "dene":
        m = " ".join(a[1:]) or ("Hello! Today we will talk about the buck converter." if not TURKCE else "Merhaba! Bugün Tiefsetzsteller, yani düşürücü dönüştürücü konusunu konuşacağız.")
        ay = _ses_ayar()
        h = Path("deneme" + ses_uzanti(ay))
        sentezle(okunus(m), ay, h)
        print("written:", h.resolve())
