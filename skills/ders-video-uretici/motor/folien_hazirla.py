#!/usr/bin/env python3
"""Makes vector slide cards from lecture PDFs (SVG + embedded photos as PNG + meta.json).
Usage: python folien_hazirla.py <output_folder> <key>=<pdf_path>[:pages] ...
  pages: 'all' (default) or 1,2,5-9
Crop figures from a script: <key>=<pdf>:fig  -> the figure above each 'Bild x.y' caption
Handwritten notes: <key>=<pdf>:full -> whole page
Environment: FOLIEN_TITEL_RGB  hex colour of the slide titles (default C50E1F)
             FOLIEN_FUSSZEILE  words that mark the footer, comma-separated (default Seite,Skript,Page)
"""
import json, os, re, sys
from pathlib import Path
import pymupdf as fitz

MARK = (1, 0, 1)  # magenta frame: marks the crop area for Manim
TITEL_RENK = int(os.environ.get("FOLIEN_TITEL_RGB", "C50E1F").lstrip("#"), 16)
FUSSZEILE = [w for w in os.environ.get("FOLIEN_FUSSZEILE", "Seite,Skript,Page").split(",") if w]

def baslik_altbilgi(pg):
    """Returns (crop_top, crop_bottom, title_text, title_boxes)."""
    W, H = pg.rect.width, pg.rect.height
    alt = H
    baslik, bkutu, diger = [], [], []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if not t:
                    continue
                r = fitz.Rect(s["bbox"])
                if s["color"] == TITEL_RENK and s["size"] >= 9 and r.y0 < 0.3 * H:
                    baslik.append((r.y0, r.x0, t)); bkutu.append(r)
                elif s["size"] <= 10.5 and r.y0 > 0.85 * H and any(w in t for w in FUSSZEILE):
                    alt = min(alt, r.y0)
                else:
                    diger.append(r)
    ust_b = max((r.y1 for r in bkutu), default=0.20 * H)
    bas_b = min((r.y0 for r in bkutu), default=0.0)
    # content without the logo (images in the top right corner) and the footer
    bbirlesik = fitz.Rect()
    for r in bkutu:
        bbirlesik |= r
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if bkutu and (r & (bbirlesik + (-3, -10, 3, 3))) == r and r.width < 40:
            bkutu.append(r)   # vector arrows in the title etc.
            continue
        if r.y1 < alt - 2 and r.width < 0.98 * W and r.height > 0.3:
            diger.append(r)
    for i in pg.get_image_info():
        r = fitz.Rect(i["bbox"])
        logo = r.x0 > 0.72 * W and r.y1 < 0.26 * H
        if not logo and r.y1 < alt - 2:
            diger.append(r)
    icerik_ust = min((r.y0 for r in diger if r.y1 < alt - 2), default=ust_b + 3)
    ust = max(0.0, min(ust_b + 3, icerik_ust - 4))
    baslik.sort()
    satirlar = {}
    for y0, x0, t in baslik:
        satirlar.setdefault(round(y0 / 6), []).append((x0, t))
    btxt = " ".join(" ".join(t for _, t in sorted(v)) for _, v in sorted(satirlar.items()))
    return ust, min(alt - 3, 0.93 * H), re.sub(r"\s+", " ", btxt).strip(), bkutu

def kart_yap(doc, pno, clip, cikti, ad, meta, baslik="", sil=()):
    src = doc[pno]
    tmp = fitz.open()
    tmp.insert_pdf(doc, from_page=pno, to_page=pno)
    pg = tmp[0]
    W, H = pg.rect.width, pg.rect.height
    for r in (fitz.Rect(0, 0, W, clip.y0), fitz.Rect(0, clip.y1, W, H),
              fitz.Rect(0, 0, clip.x0, H), fitz.Rect(clip.x1, 0, W, H)):
        if r.width > 0.5 and r.height > 0.5:
            pg.add_redact_annot(r, fill=False)
    for r in sil:   # title lines that reach into the crop area
        pg.add_redact_annot(fitz.Rect(r) + (-1, -1, 1, 1), fill=False)
    pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                        graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
    pg.draw_rect(clip, color=MARK, width=0.4)
    svg = pg.get_svg_image(text_as_path=True)
    svg = re.sub(r"<image[^>]*/>", "", svg, flags=re.S)
    svg = re.sub(r"<image.*?</image>", "", svg, flags=re.S)
    (cikti / f"{ad}.svg").write_text(svg, encoding="utf-8")
    imgs = []
    infos = [i for i in src.get_image_info(xrefs=True)
             if fitz.Rect(i["bbox"]).y0 >= clip.y0 - 2
             and not (fitz.Rect(i["bbox"]).x0 > 0.72 * src.rect.width and fitz.Rect(i["bbox"]).y1 < 0.26 * src.rect.height)]   # skip images that start in the title/logo area
    sadece_resim = None
    for k, info in enumerate(infos):
        bb = fitz.Rect(info["bbox"]) & clip
        if bb.is_empty or bb.width < 8 or bb.height < 8:
            continue
        if sadece_resim is None:   # copy without text and drawings: only the photos remain
            tm = fitz.open(); tm.insert_pdf(doc, from_page=pno, to_page=pno)
            sadece_resim = tm[0]
            sadece_resim.add_redact_annot(sadece_resim.rect, fill=False)
            sadece_resim.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                                          graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                                          text=fitz.PDF_REDACT_TEXT_REMOVE)
        olcek = min(250 / 72, 1800 / max(bb.width, bb.height))
        pix = sadece_resim.get_pixmap(clip=bb, matrix=fitz.Matrix(olcek, olcek), alpha=False)
        dosya = f"{ad}_r{k}.png"
        pix.save(str(cikti / dosya))
        imgs.append([round(bb.x0 - clip.x0, 2), round(bb.y0 - clip.y0, 2),
                     round(bb.x1 - clip.x0, 2), round(bb.y1 - clip.y0, 2), dosya])
    meta[ad] = {"w": round(clip.width, 2), "h": round(clip.height, 2), "imgs": imgs,
                "baslik": baslik}

def sayfalar(spec, n):
    if spec in ("", "all"):
        return list(range(1, n + 1))
    out = []
    for p in spec.split(","):
        if "-" in p:
            a, b = p.split("-"); out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(p))
    return out

def skript_sekilleri(doc, key, cikti, meta):
    for pno, pg in enumerate(doc):
        W, H = pg.rect.width, pg.rect.height
        satirlar = []
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t:
                    satirlar.append((fitz.Rect(l["bbox"]), t))
        cizim = [fitz.Rect(d["rect"]) for d in pg.get_drawings()] + \
                [fitz.Rect(i["bbox"]) for i in pg.get_image_info()]
        cizim = [r for r in cizim if 0.08 * H < r.y0 and r.y1 < 0.93 * H and r.width < 0.95 * W]
        for r, t in satirlar:
            m = re.match(r"Bild (\d+)\.(\d+)", t)
            if not m:
                continue
            cap = r
            ust_sinir = 0.09 * H
            for r2, t2 in satirlar:   # last line of body text above the figure
                if r2.y1 < cap.y0 - 4 and r2.width > 0.6 * W and not any(
                        c.intersects(r2) for c in cizim) and not re.match(r"Bild ", t2):
                    ust_sinir = max(ust_sinir, r2.y1)
            parca = [c for c in cizim if c.y0 >= ust_sinir - 1 and c.y1 <= cap.y0 + 2]
            if not parca:
                continue
            bb = fitz.Rect()
            for c in parca:
                bb |= c
            for r2, t2 in satirlar:   # labels inside the figure
                if r2.y0 >= ust_sinir - 1 and r2.y1 <= cap.y0 - 1:
                    bb |= r2
            bb = fitz.Rect(max(bb.x0 - 4, 0), bb.y0 - 4, min(bb.x1 + 4, W), cap.y0 - 1)
            ad = f"{key}_bild{m.group(1)}_{m.group(2)}"
            if ad in meta:
                ad += f"_s{pno+1}"
            kart_yap(doc, pno, bb, cikti, ad, meta, baslik=t)
            meta[ad]["sayfa"] = pno + 1

def main():
    cikti = Path(sys.argv[1]); cikti.mkdir(parents=True, exist_ok=True)
    mp = cikti / "meta.json"
    meta = json.loads(mp.read_text()) if mp.exists() else {}
    for arg in sys.argv[2:]:
        key, rest = arg.split("=", 1)
        yol, _, spec = rest.rpartition(":") if re.search(r":(all|fig|full|[\d,\-]+)$", rest) else (rest, "", "all")
        doc = fitz.open(yol)
        if spec == "fig":
            skript_sekilleri(doc, key, cikti, meta)
        elif spec == "full":   # handwritten notes: no title or footer, whole page (empty margins are cropped)
            for p in range(1, len(doc) + 1):
                pg = doc[p - 1]
                bb = fitz.Rect()
                for d in pg.get_drawings():
                    bb |= d["rect"]
                for i in pg.get_image_info():
                    bb |= fitz.Rect(i["bbox"])
                for b in pg.get_text("blocks"):
                    bb |= fitz.Rect(b[:4])
                clip = (bb + (-8, -8, 8, 8)) & pg.rect
                kart_yap(doc, p - 1, clip, cikti, f"{key}_{p:03d}", meta, baslik="notes")
        else:
            for p in sayfalar(spec, len(doc)):
                pg = doc[p - 1]
                ust, alt, bt, bk = baslik_altbilgi(pg)
                clip = fitz.Rect(0, ust, pg.rect.width, alt)
                kart_yap(doc, p - 1, clip, cikti, f"{key}_{p:03d}", meta, baslik=bt,
                         sil=[r for r in bk if r.y1 > ust])
        print(key, "done", flush=True)
    mp.write_text(json.dumps(meta, ensure_ascii=False, indent=0), encoding="utf-8")

if __name__ == "__main__":
    main()
