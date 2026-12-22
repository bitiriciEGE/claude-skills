"""Finds and downloads real photos for documentary scenes and records their source (Wikimedia Commons, no key needed).

Usage:
  python -B foto.py ara "EUV lithography machine" <job_folder> [--n 8]     list of candidates + uretim/foto_adaylari/<query>.jpg
  python -B foto.py al  "File:....jpg" <job_folder> --ad lithography --ne "what it shows"
  python -B foto.py atif <job_folder>                                       attribution text for the description
Writes: <job>/uretim/kareler/foto_<name>.jpg (kur.py turns it into video/assets/kare_foto_<name>.jpg), <job>/gorsel_kaynak.json
Licences: only public domain, CC0, CC BY. --sa also lists CC BY-SA (may affect the licence of the video; try the others first).
"""
import argparse, html, io, json, re, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
AJAN = {"User-Agent": "video-photo-tool/1.0 (python-urllib)"}


def cek(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AJAN), timeout=40) as r:
        return r.read()


def sorgu(**p):
    u = API + "?" + urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1920, **p})
    for bekle in (3, 8, 0):  # the Commons search often answers "too busy"
        r = json.loads(cek(u))
        if "error" not in r:
            return r.get("query", {}).get("pages", {})
        if bekle: time.sleep(bekle)
    raise SystemExit("Commons did not answer: " + r["error"].get("info", r["error"].get("code", "?")))


def duz(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def bilgi(pg):
    ii = pg["imageinfo"][0]; m = ii.get("extmetadata", {})
    al = lambda k: duz(m.get(k, {}).get("value"))
    return {"baslik": pg["title"], "sayfa": ii["descriptionurl"], "dosya": ii.get("thumburl") or ii["url"], "mime": ii["mime"],
            "boyut": [ii["width"], ii["height"]], "lisans": al("LicenseShortName"), "lisans_url": al("LicenseUrl"),
            "yazar": al("Artist")[:120] or "not stated", "tarih": al("DateTimeOriginal")[:40], "aciklama": al("ImageDescription")[:300]}


def uygun(b, sa=False):
    l = b["lisans"].lower()
    if "nc" in l.split("-") or "nd" in l.split("-") or not b["mime"].startswith("image/"):
        return False
    if "sa" in re.split(r"[-\s]", l):
        return sa
    return l.startswith(("cc0", "cc by", "public domain", "pdm")) or l in ("pd", "attribution")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["ara", "al", "atif"])
    ap.add_argument("hedef", help="query, File: title or (for atif) the job folder")
    ap.add_argument("is_klasoru", type=Path, nargs="?")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--ad"); ap.add_argument("--ne", default="")
    ap.add_argument("--sa", action="store_true")
    a = ap.parse_args(); sys.stdout.reconfigure(encoding="utf-8")
    ik = Path(a.hedef) if a.komut == "atif" else a.is_klasoru
    if ik is None: ap.error("the job folder is required")
    kayit = ik / "gorsel_kaynak.json"
    kay = json.loads(kayit.read_text(encoding="utf-8")) if kayit.exists() else {}
    if a.komut == "atif":
        for v in kay.values():
            if v.get("tur") == "foto":
                print(f"{v['ne'] or v['baslik']}: {v['yazar']}, {v['lisans']}, {v['sayfa']}" + (" (cropped)" if v.get("kirpildi") else ""))
        return 0
    if a.komut == "ara":
        from PIL import Image, ImageDraw
        pg = sorgu(generator="search", gsrsearch=a.hedef + " filetype:bitmap", gsrnamespace=6, gsrlimit=40)
        ad = [b for b in map(bilgi, sorted(pg.values(), key=lambda p: p.get("index", 0))) if uygun(b, a.sa) and min(b["boyut"]) >= 700][: a.n]
        if not ad:
            print("no candidate with a suitable licence: use a more general English query or try --sa"); return 1
        s = Image.new("RGB", (4 * 420, ((len(ad) + 3) // 4) * 330), "#222"); d = ImageDraw.Draw(s)
        for i, b in enumerate(ad):
            print(f"[{i + 1}] {b['baslik']} · {b['lisans']} · {b['yazar']} · {b['boyut'][0]}x{b['boyut'][1]}\n    {b['aciklama'][:160]}")
            try:
                im = Image.open(io.BytesIO(cek(b["dosya"]))).convert("RGB"); im.thumbnail((410, 300))
                s.paste(im, (i % 4 * 420 + 5, i // 4 * 330 + 25))
            except Exception as e:
                print("    no preview:", type(e).__name__)
            d.text((i % 4 * 420 + 8, i // 4 * 330 + 6), f"{i + 1}", fill="#fff")
        k = ik / "uretim" / "foto_adaylari"; k.mkdir(parents=True, exist_ok=True)
        p = k / (re.sub(r"\W+", "_", a.hedef.lower())[:50] + ".jpg"); s.save(p, quality=85); print("contact sheet:", p)
        return 0
    if not a.ad: ap.error("--ad is required")
    pg = [p for p in sorgu(titles=a.hedef).values() if "imageinfo" in p]
    if not pg: raise SystemExit("file not found: " + a.hedef)
    b = bilgi(pg[0])
    if not uygun(b, a.sa): raise SystemExit(f"licence not suitable: {b['lisans']}")
    from PIL import Image
    k = ik / "uretim" / "kareler"; k.mkdir(parents=True, exist_ok=True); p = k / f"foto_{a.ad}.jpg"
    Image.open(io.BytesIO(cek(b["dosya"]))).convert("RGB").save(p, quality=92)
    kay[p.name] = {"tur": "foto", "ne": a.ne, **{x: b[x] for x in ("baslik", "sayfa", "lisans", "lisans_url", "yazar", "tarih", "aciklama")}, "erisim": str(date.today())}
    kayit.write_text(json.dumps(kay, ensure_ascii=False, indent=1), encoding="utf-8")
    print("downloaded:", p, "·", b["lisans"], "·", b["yazar"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
