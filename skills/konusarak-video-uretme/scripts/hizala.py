"""Word times: audio/video -> word_timestamps.json (+ transcript.txt, akustik.json).

Runs locally with WhisperX; the raw recording is not sent anywhere.
Usage (with the Python of the WhisperX environment):
  <whisperx python> -B hizala.py <audio_or_video> <job_folder> [--dil en] [--model large-v3]
  --dil     language code of the speech (en, tr, de ...); detected automatically if left out
  --cihaz   device: auto, cuda or cpu

Output (into the job folder, never overwrites a file):
  word_timestamps.json  schema of pipeline.py: {"engine", "words":[{"span":{"start","end"},"text"}]}, ms, [start,end)
  transcript.txt        plain text, one line per segment, with [mm:ss,mmm]
  akustik.json          local measurement: pauses above 300 ms and speed per segment (wpm). This is not listening;
                        it does not replace prosody.json and is only for a provisional plan.
"""
import argparse
import json
import os
import sys
from pathlib import Path

AI_HUB = Path(os.environ.get("AI_HUB", Path.home() / "ai-hub"))
os.environ.setdefault("HF_HOME", str(AI_HUB / "caches" / "huggingface"))
os.environ.setdefault("TORCH_HOME", str(AI_HUB / "caches" / "torch"))


def ms(t):
    return int(round(float(t) * 1000))


def zaman(t_ms):
    m, s = divmod(t_ms, 60000)
    return f"{m:02d}:{s // 1000:02d},{s % 1000:03d}"


def kelimeler(segments):
    """WhisperX words -> sorted [start,end) list without overlaps.
    Words without a time (mostly digits) are added to the previous word, or to the next one if they come first."""
    out, bekleyen = [], []
    for seg in segments:
        for w in seg.get("words", []):
            text = str(w.get("word", "")).strip()
            if not text:
                continue
            if "start" not in w or "end" not in w:
                if out:
                    out[-1]["text"] += " " + text
                else:
                    bekleyen.append(text)
                continue
            start, end = ms(w["start"]), ms(w["end"])
            if bekleyen:
                text = " ".join(bekleyen + [text])
                bekleyen = []
            if out and start < out[-1]["span"]["end"]:
                start = out[-1]["span"]["end"]
            if end <= start:
                end = start + 1
            out.append({"span": {"start": max(0, start), "end": end}, "text": text})
    return out


def akustik(words, segments):
    duraklamalar = []
    for a, b in zip(words, words[1:]):
        bosluk = b["span"]["start"] - a["span"]["end"]
        if bosluk >= 300:
            duraklamalar.append({"start": a["span"]["end"], "end": b["span"]["start"], "ms": bosluk,
                                 "once": a["text"], "sonra": b["text"]})
    hiz = []
    for seg in segments:
        sure = float(seg["end"]) - float(seg["start"])
        n = len(str(seg.get("text", "")).split())
        if sure > 0:
            hiz.append({"start": ms(seg["start"]), "end": ms(seg["end"]), "wpm": round(n / sure * 60)})
    return {"kaynak": "local measurement (not listening)", "duraklamalar": duraklamalar, "segment_hizi": hiz}


def yaz(path, metin):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(metin)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kaynak", type=Path)
    p.add_argument("is_klasoru", type=Path)
    p.add_argument("--dil", help="language code of the speech; detected automatically if left out")
    p.add_argument("--model", default="large-v3")
    p.add_argument("--cihaz", default="auto", choices=["auto", "cuda", "cpu"])
    p.add_argument("--batch", type=int, default=8)
    a = p.parse_args()

    if not a.kaynak.is_file():
        sys.exit(f"Source not found: {a.kaynak}")
    a.is_klasoru.mkdir(parents=True, exist_ok=True)
    hedefler = [a.is_klasoru / n for n in ("word_timestamps.json", "transcript.txt", "akustik.json")]
    var = [h.name for h in hedefler if h.exists()]
    if var:
        sys.exit(f"Not overwritten; move them to _TO_DELETE/ first or use a new job folder: {', '.join(var)}")

    import torch
    import whisperx

    cihaz = a.cihaz if a.cihaz != "auto" else ("cuda" if torch.cuda.is_available() else "cpu")
    tur = "float16" if cihaz == "cuda" else "int8"
    print(f"device={cihaz} model={a.model} language={a.dil or 'auto'}", flush=True)

    ses = whisperx.load_audio(str(a.kaynak))
    model = whisperx.load_model(a.model, cihaz, compute_type=tur, language=a.dil)
    sonuc = model.transcribe(ses, batch_size=a.batch, language=a.dil)
    a.dil = a.dil or sonuc["language"]
    del model
    if cihaz == "cuda":
        torch.cuda.empty_cache()

    hiza_model, meta = whisperx.load_align_model(language_code=a.dil, device=cihaz)
    hizali = whisperx.align(sonuc["segments"], hiza_model, meta, ses, cihaz, return_char_alignments=False)
    segments = hizali["segments"]

    words = kelimeler(segments)
    if not words:
        sys.exit("No word with a time was found; check the source and the language.")
    engine = f"whisperx {getattr(whisperx, '__version__', '?')} / {a.model} / align:{meta.get('language', a.dil)} / {cihaz}"

    yaz(hedefler[0], json.dumps({"engine": engine, "words": words}, ensure_ascii=False, indent=1) + "\n")
    yaz(hedefler[1], "".join(f"[{zaman(ms(s['start']))}] {str(s.get('text', '')).strip()}\n" for s in segments))
    yaz(hedefler[2], json.dumps(akustik(words, segments), ensure_ascii=False, indent=1) + "\n")
    print(f"{len(words)} words, {len(segments)} segments, last word at {zaman(words[-1]['span']['end'])}")


if __name__ == "__main__":
    main()
