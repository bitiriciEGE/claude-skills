"""Cuts silences and unwanted ranges; free, needs only ffmpeg.

Usage:
  python kes.py <video> <job_folder> [--esik -35] [--min-sessizlik 0.6] [--pay 0.12]
                [--cikar kesim.json] [--baslangic 0] [--bitis 0] [--sadece-liste]

Output (<job_folder>/):
  kesim_plani.json   kept ranges (source seconds) and summary
  kesim.edl          CMX3600 EDL: DaVinci Resolve (free) -> File > Import > Timeline
  <name>_kesik.mp4   the cut video (unless --sadece-liste is given)

--esik threshold in dB, --min-sessizlik shortest silence, --pay margin kept on both sides, --baslangic/--bitis start/end
--cikar file: [{"bas": 545.0, "son": 663.0, "neden": "off topic"}, ...]  (start, end, reason; source seconds)
"""
import argparse, json, re, subprocess, sys
from pathlib import Path


def sure(video):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(video)], capture_output=True, text=True)
    return float(o.stdout.strip())


def fps(video):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate", "-of", "default=nw=1:nk=1", str(video)],
                       capture_output=True, text=True).stdout.strip()
    if not o:
        return 30.0
    a, b = (o.split("/") + ["1"])[:2]
    return float(a) / float(b)


def sessizlikler(video, esik, min_s, bas, bit):
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if bas:
        cmd += ["-ss", str(bas)]
    if bit:
        cmd += ["-to", str(bit)]
    cmd += ["-i", str(video), "-vn", "-af", f"silencedetect=n={esik}dB:d={min_s}", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    out, s = [], None
    for line in err.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            s = float(m.group(1)) + bas
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and s is not None:
            out.append((max(s, bas), float(m.group(1)) + bas))
            s = None
    if s is not None:
        out.append((s, bit))
    return out


def cikar(araliklar, bloklar):
    for b0, b1 in bloklar:
        yeni = []
        for a0, a1 in araliklar:
            if b1 <= a0 or b0 >= a1:
                yeni.append((a0, a1))
                continue
            if a0 < b0:
                yeni.append((a0, b0))
            if b1 < a1:
                yeni.append((b1, a1))
        araliklar = yeni
    return araliklar


def tc(t, f):
    n = int(round(t * f)); fr = int(round(f))
    return f"{n // (3600*fr):02d}:{n // (60*fr) % 60:02d}:{n // fr % 60:02d}:{n % fr:02d}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"); p.add_argument("is_klasoru")
    p.add_argument("--esik", type=float, default=-35)
    p.add_argument("--min-sessizlik", type=float, default=0.6)
    p.add_argument("--pay", type=float, default=0.12)
    p.add_argument("--min-parca", type=float, default=0.35)
    p.add_argument("--cikar"); p.add_argument("--baslangic", type=float, default=0)
    p.add_argument("--bitis", type=float, default=0)
    p.add_argument("--sadece-liste", action="store_true")
    p.add_argument("--crf", type=int, default=20)
    a = p.parse_args()

    v, isk = Path(a.video), Path(a.is_klasoru); isk.mkdir(parents=True, exist_ok=True)
    T = sure(v); bas = a.baslangic; bit = a.bitis or T; f = fps(v)

    sess = sessizlikler(v, a.esik, a.min_sessizlik, bas, bit)
    # keep the margin ("pay") at both ends of a silence
    kes = [(s0 + a.pay, s1 - a.pay) for s0, s1 in sess if s1 - s0 > 2 * a.pay]
    if a.cikar:
        kes += [(b["bas"], b["son"]) for b in json.loads(Path(a.cikar).read_text(encoding="utf-8"))]
    tut = cikar([(bas, bit)], sorted(kes))
    tut = [(round(x, 3), round(y, 3)) for x, y in tut if y - x >= a.min_parca]

    toplam = sum(y - x for x, y in tut)
    plan = {"kaynak": str(v), "fps": f, "esik_db": a.esik, "min_sessizlik": a.min_sessizlik,
            "pay": a.pay, "kaynak_sure": round(bit - bas, 2), "yeni_sure": round(toplam, 2),
            "parca_sayisi": len(tut), "tut": tut}
    (isk / "kesim_plani.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")

    edl, kayit = ["TITLE: cut", "FCM: NON-DROP FRAME", ""], 0.0
    for i, (x, y) in enumerate(tut, 1):
        edl.append(f"{i:03d}  AX       AA/V  C        {tc(x, f)} {tc(y, f)} {tc(kayit, f)} {tc(kayit + y - x, f)}")
        edl.append(f"* FROM CLIP NAME: {v.name}"); kayit += y - x
    (isk / "kesim.edl").write_text("\n".join(edl) + "\n", encoding="utf-8")

    print(f"{bit - bas:.1f} s -> {toplam:.1f} s, {len(tut)} parts "
          f"({100 * (1 - toplam / (bit - bas)):.0f}% shorter)")
    if a.sadece_liste:
        return

    # trim+concat filter; a filter file for long lists
    lines = []
    for i, (x, y) in enumerate(tut):
        lines.append(f"[0:v]trim=start={x}:end={y},setpts=PTS-STARTPTS[v{i}];")
        lines.append(f"[0:a]atrim=start={x}:end={y},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.01,afade=t=out:st={max(0, y - x - 0.01):.3f}:d=0.01[a{i}];")
    lines.append("".join(f"[v{i}][a{i}]" for i in range(len(tut))) + f"concat=n={len(tut)}:v=1:a=1[v][a]")
    fs = isk / "kesim_filtre.txt"; fs.write_text("\n".join(lines), encoding="utf-8")
    cikti = isk / f"{v.stem}_kesik.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-stats", "-i", str(v),
                    "-/filter_complex", str(fs), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(cikti)], check=True)
    print(cikti)


if __name__ == "__main__":
    sys.exit(main())
