"""Audio cut: shortens long silences and marked slips of the tongue, brings the sound to -14 LUFS.

Usage:
  python -B ses_kes.py <recording.wav> <job_folder> [--uygula] [--hedef -14]     (--uygula: apply, --hedef: target LUFS)

Input (from the job folder): word_timestamps.json (required), prosody.json (optional: fixes, cut_candidates, keep_breaths).
Output (into the job folder):
  cut_map.json     kept: [{source:{start,end}, edit:{start,end}}], cuts: [{source, neden (reason)}]  (ms)
  transcript.json  words in edit time {words:[{id,text,start,end,source_start}]} (ms), with Gemini's corrections applied
  ses_kurgu.wav    with --uygula: cut, two-pass loudnorm, 48 kHz mono
Rules: only silences > 400 ms are shortened; 250 ms stay at the end of a sentence, 120 ms within one;
keep_breaths ranges are not touched (only to protect words, not to keep breaths); gaps between words are lowered by 24 dB;
never cuts inside a word. The source recording is not changed.
In review mode run first without --uygula, tie the map to the storyboard, and run again with --uygula after approval.
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

ESIK, CUMLE_SONU, CUMLE_ICI, BAS, SON = 400, 250, 120, 150, 300
SONU = re.compile(r"[.!?…:]$")
MARKA = {"chatgpt": "ChatGPT", "claude": "Claude", "gemini": "Gemini", "deepseek": "DeepSeek", "youtube": "YouTube",
         "instagram": "Instagram", "notion": "Notion", "github": "GitHub", "tiktok": "TikTok", "openai": "OpenAI"}


def oku(p, varsayilan=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else varsayilan


def cakisir(a, b):
    return a[0] < b[1] and b[0] < a[1]


def sessizlikler(wav, esik_db=-35, en_az=0.35):
    """Real silences (ms). WhisperX may add a pause to a neighbouring word; the sound itself confirms the cut."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"silencedetect=noise={esik_db}dB:d={en_az}", "-f", "null", "-"],
                       capture_output=True, text=True)
    bas = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    son = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [(int(max(0, a) * 1000), int(b * 1000)) for a, b in zip(bas, son)]


ENERJI = []  # energy of 10 ms frames (filled by main); moves the edges of forced cuts to the quietest moment


def enerji_oku(wav):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    import array
    a = array.array("h", raw[: len(raw) // 2 * 2])
    return [sum(x * x for x in a[i:i + 80]) / 80 for i in range(0, len(a) - 80, 80)]


def sessize_cek(ms, pay=80):
    if not ENERJI:
        return ms
    i0, i1 = max(0, (ms - pay) // 10), min(len(ENERJI) - 1, (ms + pay) // 10)
    return min(range(i0, i1 + 1), key=lambda i: ENERJI[i]) * 10 + 5


def hizala_sessizlige(words, sil):
    """Moves word borders that reach into a silence to its edge (prevents cuts inside words)."""
    n = 0
    for s0, s1 in sil:
        for w in words:
            ws, we = w["span"]["start"], w["span"]["end"]
            if ws < s1 and s0 < we and (min(we, s1) - max(ws, s0)) > 150:
                if s0 - ws < 90 and s1 < we:      # the word really starts after the silence
                    w["span"]["start"] = s1 - 150; n += 1  # soft consonants start below the threshold: 150 ms margin
                elif s0 > ws:                      # the word ends before the silence
                    w["span"]["end"] = max(ws + 80, s0 + 150); n += 1
    return n


def plan(words, toplam, pros):
    breaths = [(b["start"], b["end"]) for b in pros.get("keep_breaths", [])]
    adaylar = [(c["start"], c["end"]) for c in pros.get("cut_candidates", []) if not c.get("zorla")]
    # zorla (forced): when WhisperX folds a slip into one long word, word borders do not help.
    # The range Gemini heard is cut directly; its edges move to the quietest 10 ms within +-80 ms.
    zorla = [(c["start"], c["end"]) for c in pros.get("cut_candidates", []) if c.get("zorla")]
    kes = []  # (start, end, reason) source ms
    # silence at start and end
    if words[0]["span"]["start"] > BAS:
        kes.append((0, words[0]["span"]["start"] - BAS, "silence at start"))
    if toplam - words[-1]["span"]["end"] > SON:
        kes.append((words[-1]["span"]["end"] + SON, toplam, "silence at end"))
    for a, b in zip(words, words[1:]):
        g0, g1 = a["span"]["end"], b["span"]["start"]
        bosluk = g1 - g0
        if bosluk <= ESIK or any(cakisir((g0, g1), br) for br in breaths):
            continue
        # end of sentence: punctuation or a pause of 700 ms+ (WhisperX may leave out punctuation)
        birak = CUMLE_SONU if (SONU.search(a["text"]) or bosluk >= 700) else CUMLE_ICI
        kes.append((g0 + birak // 2, g1 - (birak - birak // 2), f"silence {bosluk} ms"))
    # slip/repetition marked by Gemini: snap to word borders, never cut inside a word
    for c0, c1 in adaylar:
        ic = [w for w in words if w["span"]["start"] >= c0 - 60 and w["span"]["end"] <= c1 + 60]
        if not ic:
            continue
        once = [w for w in words if w["span"]["end"] <= ic[0]["span"]["start"]]
        s0 = once[-1]["span"]["end"] + CUMLE_ICI // 2 if once else 0
        sonra = [w for w in words if w["span"]["start"] >= ic[-1]["span"]["end"]]
        s1 = sonra[0]["span"]["start"] - CUMLE_ICI // 2 if sonra else toplam
        if s1 > s0:
            kes.append((s0, s1, "slip/repetition: " + " ".join(w["text"] for w in ic)))
    for c0, c1 in zorla:
        kes.append((sessize_cek(c0), sessize_cek(c1), "slip (forced, Gemini)"))
    # merge
    kes.sort()
    birlesik = []
    for k in kes:
        if birlesik and k[0] <= birlesik[-1][1]:
            p = birlesik[-1]
            birlesik[-1] = (p[0], max(p[1], k[1]), p[2] + " + " + k[2])
        else:
            birlesik.append(k)
    # remaining parts
    kept, t, e = [], 0, 0
    for s0, s1, _ in birlesik:
        if s0 > t:
            kept.append({"source": {"start": t, "end": s0}, "edit": {"start": e, "end": e + s0 - t}})
            e += s0 - t
        t = max(t, s1)
    if toplam > t:
        kept.append({"source": {"start": t, "end": toplam}, "edit": {"start": e, "end": e + toplam - t}})
    cuts = [{"source": {"start": a, "end": b}, "neden": n} for a, b, n in birlesik]
    return kept, cuts


def kurguya(t, kept):
    for k in kept:
        if k["source"]["start"] <= t <= k["source"]["end"]:
            return k["edit"]["start"] + t - k["source"]["start"]
    return None


def sure_ms(wav):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                         capture_output=True, text=True, check=True).stdout
    return int(round(float(out.strip()) * 1000))


NEFES_DB, NEFES_PAY, NEFES_MIN = -24, 40, 120  # breaths between words are lowered


def nefes_ifadesi(a_ms, b_ms, words):
    """Volume expression that lowers gaps between words (breaths, mouth noise) by NEFES_DB with 30 ms ramps."""
    ic = [w["span"] for w in words if w["span"]["end"] > a_ms and w["span"]["start"] < b_ms]
    sinir = [a_ms] + [x for s in ic for x in (s["start"], s["end"])] + [b_ms]
    terimler, g = [], 1 - 10 ** (NEFES_DB / 20)
    for s0, s1 in zip(sinir[0::2], sinir[1::2]):
        x0 = (s0 + (NEFES_PAY if s0 != a_ms else 0) - a_ms) / 1000
        x1 = (s1 - (NEFES_PAY if s1 != b_ms else 0) - a_ms) / 1000
        if (x1 - x0) * 1000 >= NEFES_MIN:
            terimler.append(f"(1-{g:.3f}*clip(min((t-{x0:.3f})/0.03,({x1:.3f}-t)/0.03),0,1))")
    return "*".join(terimler)


def uygula(wav, kept, cikti, hedef, words=()):
    with tempfile.TemporaryDirectory(dir=cikti.parent) as td:
        parcalar = []
        for i, k in enumerate(kept):
            a, b = k["source"]["start"] / 1000, k["source"]["end"] / 1000
            p = Path(td) / f"p{i:04d}.wav"
            d = b - a
            fade = min(0.025, d / 4)  # 25 ms: joins must not be audible
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", str(wav),
                            "-af", (f"volume='{ne}':eval=frame," if (ne := nefes_ifadesi(k["source"]["start"], k["source"]["end"], words)) else "")
                            + f"afade=t=in:d={fade:.3f},afade=t=out:st={max(0, d - fade):.3f}:d={fade:.3f}",
                            "-ar", "48000", "-ac", "1", str(p)], check=True)
            parcalar.append(p)
        liste = Path(td) / "liste.txt"
        liste.write_text("".join(f"file '{p.as_posix()}'\n" for p in parcalar), encoding="utf-8")
        ham = Path(td) / "ham.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(liste), str(ham)], check=True)
        # two-pass loudnorm
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ham), "-af",
                            f"loudnorm=I={hedef}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
        af = (f"loudnorm=I={hedef}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ham), "-af", af, "-ar", "48000", "-ac", "1", str(cikti)], check=True)
    lufs = olc(cikti)
    if abs(lufs - hedef) > 0.3:  # loudnorm may fall back to dynamic mode at the TP limit: close the rest with gain + limiter
        ara = cikti.with_suffix(".ara.wav")
        cikti.replace(ara)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ara), "-af",
                        f"volume={hedef - lufs:.2f}dB,alimiter=limit=0.84:attack=2:release=50:level=false",
                        "-ar", "48000", "-ac", "1", str(cikti)], check=True)
        ara.unlink()
        lufs = olc(cikti)
    return lufs


def olc(wav):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kayit", type=Path)
    ap.add_argument("is_klasoru", type=Path)
    ap.add_argument("--uygula", action="store_true")
    ap.add_argument("--hedef", type=float, default=-14.0)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    words = oku(a.is_klasoru / "word_timestamps.json")["words"]
    pros = oku(a.is_klasoru / "prosody.json", {})
    toplam = sure_ms(a.kayit)
    duz = hizala_sessizlige(words, sessizlikler(a.kayit))
    if any(c.get("zorla") for c in pros.get("cut_candidates", [])):
        ENERJI[:] = enerji_oku(a.kayit)
    kept, cuts = plan(words, toplam, pros)
    # Gemini's "at" is approximate: use the nearest word (+-2 s) that matches the asr text.
    # If asr has several words, heard replaces the first one and the others are dropped.
    norm = lambda t: re.sub(r"[^\wçğıöşü']", "", t.lower())
    duzelt, atla = {}, set()
    for f in pros.get("fixes", []):
        parca = f["asr"].split()
        adaylar = [(abs(w["span"]["start"] - f["at"]), i) for i, w in enumerate(words)
                   if abs(w["span"]["start"] - f["at"]) <= 2000 and norm(w["text"]) == norm(parca[0])]
        if not adaylar:
            print("correction without a match:", f); continue
        i = min(adaylar)[1]
        duzelt[words[i]["span"]["start"]] = f["heard"]
        atla.update(words[k]["span"]["start"] for k in range(i + 1, min(len(words), i + len(parca))))
    out_words = []
    for i, w in enumerate(words):
        s, e = kurguya(w["span"]["start"], kept), kurguya(w["span"]["end"], kept)
        if s is None or e is None:
            continue  # word of a slip that was cut
        if w["span"]["start"] in atla:
            continue
        metin = duzelt.get(w["span"]["start"], w["text"])
        metin = MARKA.get(metin.lower().strip(".,!?"), None) and metin.lower().replace(metin.lower().strip(".,!?"), MARKA[metin.lower().strip(".,!?")]) or metin
        if metin == "":
            continue  # Gemini did not hear it: added by the ASR
        out_words.append({"id": f"w{i}", "text": metin, "start": s, "end": e, "source_start": w["span"]["start"]})
    kurgu = kept[-1]["edit"]["end"]
    (a.is_klasoru / "cut_map.json").write_text(json.dumps(
        {"source": a.kayit.name, "source_ms": toplam, "edit_ms": kurgu, "kept": kept, "cuts": cuts},
        ensure_ascii=False, indent=1), encoding="utf-8")
    (a.is_klasoru / "transcript.json").write_text(json.dumps({"words": out_words}, ensure_ascii=False, indent=1),
                                                    encoding="utf-8")
    print(f"word borders corrected by silence: {duz}")
    print(f"source {toplam} ms -> edit {kurgu} ms · {len(cuts)} cuts · {toplam - kurgu} ms removed · {len(out_words)} words")
    if a.uygula:
        lufs = uygula(a.kayit, kept, a.is_klasoru / "ses_kurgu.wav", a.hedef, words)
        print(f"ses_kurgu.wav written · {lufs:.1f} LUFS")
        if abs(lufs - a.hedef) > 1:
            print("WARNING: LUFS is more than 1 away from the target"); return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
