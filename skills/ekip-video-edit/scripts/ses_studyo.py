"""Brings a speech recording close to studio quality (free, only ffmpeg + numpy).

Chain (adapted to the measurement):
  declipping -> 80 Hz high-pass (24 dB/octave) -> noise reduction (only if the floor is high)
  -> EQ (less rumble and muddiness, body at 200 Hz, clarity at 3-5 kHz, air) -> de-esser -> compressor
  -> expander (lowers breaths and room tail between words by ~8 dB) -> [optional] two-pass loudnorm + true-peak limiter.
The duration does not change (no cuts); in konusarak-video-uretme this file is passed to ses_kes.py.

Usage:
  <whisperx python> -B ses_studyo.py <input> <output.wav> [--lufs -14] [--ornek 30]
  Without --lufs the level is not set (ses_kes.py does -14 LUFS later).
  --ornek N: A/B sample of N s, from second 5 (<output>_AB_ham.wav = raw, _AB_temiz.wav = clean).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ses_olc import oku, olc  # noqa: E402


def zincir(m, sr):
    f = []
    if m["kirpilan_ornek"] > 0:
        f.append("adeclip")
    f += ["highpass=f=80:p=2", "highpass=f=80:p=2"]
    if m["gurultu_tabani_db"] > -65:
        nf = max(-80, min(-25, m["gurultu_tabani_db"]))
        f.append(f"afftdn=nr=10:nf={nf:.0f}:tn=1")
    b = m["konusma_bant_payi_db"]
    # rumble and muddiness: cut if the low bands are too strong (4 dB at most)
    ugultu = max(0.0, min(4.0, b["60-200"] + 10))
    bogukluk = max(0.0, min(4.0, b["200-400"] + 9))
    netlik = max(0.0, min(4.0, -14.5 - b["3-5k"]))
    hava = max(0.0, min(3.0, -19 - b["9-12k"]))
    if ugultu:
        f.append(f"equalizer=f=140:t=o:w=1.2:g={-ugultu:.1f}")
    if bogukluk:
        f.append(f"equalizer=f=320:t=o:w=0.9:g={-bogukluk:.1f}")
        f.append("equalizer=f=200:t=o:w=0.6:g=0.8")  # warmth of the body
    if netlik:
        f.append(f"equalizer=f=4000:t=o:w=1.4:g={netlik:.1f}")
    if hava:
        f.append(f"highshelf=f=9500:g={hava:.1f}")
    f.append("deesser=i=0.7:m=0.6:f=0.6:s=o")
    f.append("acompressor=threshold=0.08:ratio=3:attack=8:release=140:knee=3:makeup=2")
    # expander AFTER the compressor: lowers breaths and room tail by ~8 dB, so that make-up gain does not raise them
    esik = 10 ** ((m["konusma_seviyesi_db"] - 18) / 20)
    f.append(f"agate=threshold={esik:.5f}:ratio=3:range=0.4:attack=4:release=200:knee=6")
    return f, {"ugultu_kesimi_db": ugultu, "bogukluk_kesimi_db": bogukluk, "netlik_artisi_db": netlik,
               "hava_artisi_db": hava}


def loudnorm(girdi, cikti, lufs):
    a = f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", girdi, "-af", a, "-f", "null", "-"],
                         capture_output=True, text=True, errors="ignore").stderr
    j = json.loads(re.findall(r"\{[^{}]*\}", err)[-1])
    a2 = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:"
          f"linear=true,alimiter=limit=0.84:attack=5:release=50:level=false:latency=1")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", girdi, "-af", a2, "-ar", "48000", cikti], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("girdi"); p.add_argument("cikti")
    p.add_argument("--lufs", type=float); p.add_argument("--ornek", type=float, default=0)
    a = p.parse_args()
    x, sr = oku(a.girdi)
    m = olc(x, sr)
    f, ayar = zincir(m, sr)
    ara = a.cikti if a.lufs is None else a.cikti + ".ara.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.girdi, "-af", ",".join(f), "-ac", "1", "-ar", "48000",
                    "-c:a", "pcm_s24le", ara], check=True)
    if a.lufs is not None:
        loudnorm(ara, a.cikti, a.lufs)
        Path(ara).unlink()
    y, _ = oku(a.cikti)
    rapor = {"girdi": a.girdi, "cikti": a.cikti, "zincir": f, "ayar": ayar, "once": m, "sonra": olc(y, sr)}
    Path(a.cikti).with_suffix(".studyo.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.ornek:
        s = Path(a.cikti)
        for kay, ad in ((a.girdi, "ham"), (a.cikti, "temiz")):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "5", "-t", str(a.ornek), "-i", kay,
                            "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000",
                            str(s.with_name(f"{s.stem}_AB_{ad}.wav"))], check=True)
    print(json.dumps({"ayar": ayar, "zincir": f, "sonra": {k: rapor["sonra"][k] for k in
                      ("gurultu_tabani_db", "konusma_seviyesi_db", "tepe_dbfs", "kirpilan_ornek")},
                      "bantlar_once": m["konusma_bant_payi_db"], "bantlar_sonra": rapor["sonra"]["konusma_bant_payi_db"]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
