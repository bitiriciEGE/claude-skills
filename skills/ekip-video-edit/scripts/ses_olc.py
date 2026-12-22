"""Measures a speech recording: noise floor, speech level, clipping, energy per band.
Usage: <whisperx python> -B ses_olc.py <wav> [--json output.json]
"""
import argparse, json, subprocess, sys
import numpy as np


def oku(yol, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32), sr


def olc(x, sr):
    n = int(0.05 * sr)
    k = len(x) // n
    fr = x[: k * n].reshape(k, n)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    taban = float(np.percentile(rms, 5))
    konusma = float(np.percentile(rms, 90))
    sessiz = fr[rms < taban + 6].ravel()
    konus = fr[rms > konusma - 10].ravel()

    def bant(sig, lo, hi):
        if len(sig) < sr:
            return None
        seg = sig[: sr * 60] if len(sig) > sr * 60 else sig
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        f = np.fft.rfftfreq(len(seg), 1 / sr)
        tot = S[(f > 60) & (f < 12000)].sum()
        return float(10 * np.log10(S[(f >= lo) & (f < hi)].sum() / tot + 1e-12))

    bantlar = {b: bant(konus, *r) for b, r in {
        "60-200": (60, 200), "200-400": (200, 400), "400-1k": (400, 1000), "1-3k": (1000, 3000),
        "3-5k": (3000, 5000), "5-9k": (5000, 9000), "9-12k": (9000, 12000)}.items()}
    gurultu_bant = {b: bant(sessiz, *r) for b, r in {"60-200": (60, 200), "200-1k": (200, 1000),
                                                     "1-5k": (1000, 5000), "5-12k": (5000, 12000)}.items()}
    return {
        "sure_sn": round(len(x) / sr, 1),
        "gurultu_tabani_db": round(taban, 1),
        "konusma_seviyesi_db": round(konusma, 1),
        "snr_db": round(konusma - taban, 1),
        "tepe_dbfs": round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 2),
        "kirpilan_ornek": int((np.abs(x) > 0.999).sum()),
        "konusma_bant_payi_db": bantlar,
        "gurultu_bant_payi_db": gurultu_bant,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("wav"); p.add_argument("--json")
    a = p.parse_args()
    x, sr = oku(a.wav)
    r = olc(x, sr)
    s = json.dumps(r, ensure_ascii=False, indent=1)
    print(s)
    if a.json:
        open(a.json, "w", encoding="utf-8").write(s)
