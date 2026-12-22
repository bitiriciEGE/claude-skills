"""Writes a finance workbook with three scenarios and live formulas. For any kind of business; no extra package needed.

Usage:  python finans.py --ornek finans_girdi.json      writes an empty input template
        python finans.py finans_girdi.json finans.xlsx  writes the workbook and <name>_ozet.md (summary) next to it

Several sources of income (e.g. device + subscription) go into the "akislar" (streams) list one by one; the "Total" sheet
adds up the cash. Shared costs and opening cash are entered in one stream only.
Input keys are Turkish; the labels below explain each of them.
"""
import json, math, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

SEN = ["kotu", "orta", "iyi"]
AD = {"kotu": "Bad", "orta": "Middle", "iyi": "Good"}
# key, label ({b} = name of 1 unit, {p} = currency), format (p money, y rate, s number), required?
GIRDI = [
    ("fiyat", "Net sales price ({p}/{b})", "p", 1),
    ("adet_ay", "New sales in the first month ({b})", "s", 1),
    ("artis_ay", "Monthly change in new sales ({b}, negative if falling)", "s", 0),
    ("tekrar_orani", "Share that pays again the next month (0 for one-off sales)", "y", 0),
    ("kapasite_ay", "Monthly capacity ({b}, 0 = no limit entered)", "s", 0),
    ("parca", "Direct cost: product, material, service; including waste ({p}/{b})", "p", 1),
    ("parti_adet", "Minimum purchase lot ({b}, 0 = bought as sold)", "s", 0),
    ("ambalaj", "Packaging ({p}/{b})", "p", 0),
    ("gonderim", "Delivery: shipping, travel ({p}/{b})", "p", 0),
    ("odeme_orani", "Payment/platform fee (rate)", "y", 0),
    ("odeme_matrahi", "Amount the fee is charged on ({p}/{b}, 0 = sales price)", "p", 0),
    ("iade_orani", "Returns, cancellations and warranty (share of the price)", "y", 0),
    ("diger_degisken", "Other variable cost ({p}/{b})", "p", 0),
    ("edinim", "Advertising and acquisition cost per new customer/sale ({p})", "p", 0),
    ("saat", "Your own work (hours/{b})", "s", 0),
    ("sabit_saat_ay", "Your own work independent of sales (hours/month)", "s", 0),
    ("saat_ucreti", "Your target hourly pay ({p})", "p", 1),
    ("sabit_ay", "Fixed cash costs: rent, tools, paid staff ({p}/month)", "p", 1),
    ("yatirim", "Start-up spending ({p})", "p", 1),
    ("baslangic_nakit", "Opening cash ({p})", "p", 1),
    ("on_odeme_orani", "Share collected before delivery/purchase (rate)", "y", 0),
    ("tahsilat_gecikme_ay", "Delay of the remaining payments (whole months)", "s", 0),
]
ORAN = [k for k, _, b, _ in GIRDI if b == "y"]
STIL = {"n": 0, "b": 1, "p": 2, "y": 3, "s": 4, "g": 5, "gy": 6, "gs": 7, "u": 8}
YOK = "not reachable"
DONMEZ = "not within 12 months"
SUT = ["yeni", "hacim", "alim", "stok", "dip", "kasa"]
SUT_AD = {"yeni": "new sales", "hacim": "total sales", "alim": "purchase", "stok": "stock", "dip": "low within month", "kasa": "cash at month end"}
BASLIK = 2  # on the Cash sheet month 1 = row 3


def harf(n):
    s = ""
    while n:
        n, k = divmod(n - 1, 26)
        s = chr(65 + k) + s
    return s


def hucre(ref, deger, stil="n", formul=None):
    s = STIL[stil]
    if formul:
        if isinstance(deger, str):
            return f'<c r="{ref}" s="{s}" t="str"><f>{escape(formul)}</f><v>{escape(deger)}</v></c>'
        return f'<c r="{ref}" s="{s}"><f>{escape(formul)}</f><v>{deger!r}</v></c>'
    if isinstance(deger, (int, float)):
        return f'<c r="{ref}" s="{s}"><v>{deger!r}</v></c>'
    return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(str(deger))}</t></is></c>'


def sayfa(satirlar, genislik):
    cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(genislik, 1))
    rows = "".join(f'<row r="{n}">{"".join(h)}</row>' for n, h in satirlar)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheetViews><sheetView workbookViewId="0"><pane xSplit="1" ySplit="2" topLeftCell="B3" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>{rows}</sheetData></worksheet>')


def hazirla(d):
    """Checks the input, sets empty optional fields to 0 and says so in the source column."""
    akislar = d.get("akislar")
    if not isinstance(akislar, list) or not akislar:
        sys.exit("Input error: the 'akislar' list is empty. Template: python finans.py --ornek finans_girdi.json")
    hata, cikti = [], []
    for i, a in enumerate(akislar, 1):
        ad, birim = str(a.get("ad") or f"Stream {i}"), str(a.get("birim") or "<")
        if birim.startswith("<"):
            hata.append(f"{ad}: write in 'birim' what 1 unit is (piece, customer-month, project, portion ...)")
        kaynak, sen = dict(a.get("kaynaklar") or {}), {}
        for s in SEN:
            v = dict((a.get("senaryolar") or {}).get(s) or {})
            for k, _, _, zorunlu in GIRDI:
                x = v.get(k)
                if x is None and not zorunlu:
                    v[k] = x = 0
                    kaynak[k] = "NOT ENTERED, counted as 0"
                if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                    hata.append(f"{ad}.{s}.{k}: must be a number (now {x!r})")
                    v[k] = 0
                elif x < 0 and k != "artis_ay":
                    hata.append(f"{ad}.{s}.{k}: must not be negative")
                elif k in ORAN and x > 1:
                    hata.append(f"{ad}.{s}.{k}: a rate must be between 0 and 1 (5% = 0.05)")
            if v["tekrar_orani"] >= 1:
                hata.append(f"{ad}.{s}.tekrar_orani: must be below 1, no customer stays forever")
            if v["tahsilat_gecikme_ay"] != int(v["tahsilat_gecikme_ay"]):
                hata.append(f"{ad}.{s}.tahsilat_gecikme_ay: must be a whole number")
            if v["saat_ucreti"] == 0 or (v["saat"] == 0 and v["sabit_saat_ay"] == 0):
                hata.append(f"{ad}.{s}: work is not free; enter saat_ucreti and saat or sabit_saat_ay")
            sen[s] = v
        cikti.append({"ad": ad, "birim": birim, "sen": sen, "kaynak": kaynak})
    if hata:
        sys.exit("Input error:\n- " + "\n- ".join(hata))
    return cikti


def yukari(x):
    return math.ceil(round(x, 6))


def hesapla(v):
    r = {}
    r["kesinti"] = (v["odeme_matrahi"] or v["fiyat"]) * v["odeme_orani"]
    r["iade"] = v["fiyat"] * v["iade_orani"]
    r["degisken"] = v["parca"] + v["ambalaj"] + v["gonderim"] + v["diger_degisken"] + r["kesinti"] + r["iade"]
    r["edinim_pay"] = v["edinim"] * (1 - v["tekrar_orani"])
    r["nakit_katki"] = v["fiyat"] - r["degisken"] - r["edinim_pay"]
    r["emek"] = v["saat"] * v["saat_ucreti"]
    r["net_katki"] = r["nakit_katki"] - r["emek"]
    r["sabit_emek"] = v["sabit_saat_ay"] * v["saat_ucreti"]
    r["basabas"] = yukari((v["sabit_ay"] + r["sabit_emek"]) / r["net_katki"]) if r["net_katki"] > 0 else YOK
    kap = v["kapasite_ay"]
    r["kapasite"] = ("negative unit contribution" if r["basabas"] == YOK else "no capacity entered" if kap == 0
                     else "fits" if r["basabas"] <= kap else "DOES NOT FIT CAPACITY")
    ay_ = {k: [] for k in SUT}
    hacim, stok, kasa, g = 0, 0, v["baslangic_nakit"], int(v["tahsilat_gecikme_ay"])
    tahsil = v["fiyat"] - r["kesinti"] - r["iade"]
    for ay in range(1, 13):
        kalan = v["tekrar_orani"] * hacim
        yeni = max(0, v["adet_ay"] + (ay - 1) * v["artis_ay"])
        if kap > 0:
            yeni = min(yeni, max(0, kap - kalan))
        hacim = yeni + kalan
        parti = v["parti_adet"]
        alim = hacim if parti == 0 else yukari(max(0, hacim - stok) / parti) * parti
        stok = stok + alim - hacim
        cikan = (alim * v["parca"] + hacim * (v["ambalaj"] + v["gonderim"] + v["diger_degisken"]) + yeni * v["edinim"]
                 + v["sabit_ay"] + (v["yatirim"] if ay == 1 else 0))
        dip = kasa + v["on_odeme_orani"] * hacim * tahsil - cikan
        ay_["hacim"].append(hacim)
        kasa = dip + ((1 - v["on_odeme_orani"]) * ay_["hacim"][ay - g - 1] * tahsil if ay > g else 0)
        for k, x in (("yeni", yeni), ("alim", alim), ("stok", stok), ("dip", dip), ("kasa", kasa)):
            ay_[k].append(x)
    r["ay"] = ay_
    for k, i in (("ay1", 0), ("ay12", 11)):
        r[k] = ay_["hacim"][i] * (v["fiyat"] - r["degisken"] - r["emek"]) - ay_["yeni"][i] * v["edinim"] - v["sabit_ay"] - r["sabit_emek"]
    r["min_kasa"] = min(ay_["dip"])
    r["donus"] = next((i + 1 for i, x in enumerate(ay_["kasa"]) if x >= v["baslangic_nakit"] - 0.005), DONMEZ)
    return r


SONUC = [  # key, label, formula ([input], <result>, @column:month@ = Cash sheet), format
    ("kesinti", "Payment/platform fee ({p}/{b})", "IF([odeme_matrahi]=0,[fiyat],[odeme_matrahi])*[odeme_orani]", "p"),
    ("iade", "Returns, cancellations and warranty ({p}/{b})", "[fiyat]*[iade_orani]", "p"),
    ("degisken", "Total variable cost ({p}/{b})", "[parca]+[ambalaj]+[gonderim]+[diger_degisken]+<kesinti>+<iade>", "p"),
    ("edinim_pay", "Acquisition cost, spread over the customer's lifetime ({p}/{b})", "[edinim]*(1-[tekrar_orani])", "p"),
    ("nakit_katki", "Unit contribution without your own work ({p}/{b})", "[fiyat]-<degisken>-<edinim_pay>", "p"),
    ("emek", "Value of your own work ({p}/{b})", "[saat]*[saat_ucreti]", "p"),
    ("net_katki", "NET UNIT CONTRIBUTION, including work ({p}/{b})", "<nakit_katki>-<emek>", "p"),
    ("sabit_emek", "Value of work independent of sales ({p}/month)", "[sabit_saat_ay]*[saat_ucreti]", "p"),
    ("basabas", "Break-even ({b}/month, rounded up)", f'IF(<net_katki>>0,ROUNDUP(ROUND(([sabit_ay]+<sabit_emek>)/<net_katki>,6),0),"{YOK}")', "s"),
    ("kapasite", "Does break-even fit the capacity?", f'IF(<basabas>="{YOK}","negative unit contribution",IF([kapasite_ay]=0,"no capacity entered",IF(<basabas><=[kapasite_ay],"fits","DOES NOT FIT CAPACITY")))', "u"),
    ("ay1", "Result of month 1, including work ({p})", "@hacim:1@*([fiyat]-<degisken>-<emek>)-@yeni:1@*[edinim]-[sabit_ay]-<sabit_emek>", "p"),
    ("ay12", "Result of month 12, including work ({p})", "@hacim:12@*([fiyat]-<degisken>-<emek>)-@yeni:12@*[edinim]-[sabit_ay]-<sabit_emek>", "p"),
    ("min_kasa", "Lowest cash in 12 months ({p})", "MIN(@dip:1@:@dip:12@)", "p"),
    ("donus", "Month in which cash is back at the opening level", f'IFERROR(MATCH(TRUE,INDEX(@kasa:1@:@kasa:12@>=[baslangic_nakit]-0.005,0),0),"{DONMEZ}")', "s"),
]


def uret(d, cikti):
    akislar, pb = hazirla(d), str(d.get("para_birimi") or "€")
    kol = dict(zip(SEN, "BCD"))
    satir = {k: i for i, (k, *_) in enumerate(GIRDI, 3)}
    ilk = max(satir.values()) + 3
    hs = {k: ilk + i for i, (k, *_) in enumerate(SONUC)}
    nk = {(s, k): harf(2 + si * len(SUT) + ki) for si, s in enumerate(SEN) for ki, k in enumerate(SUT)}
    sayfalar, tum, ozet = [], [], [f"# {d.get('fikir', 'Idea')}: finance summary", ""]
    g = lambda x: x if isinstance(x, str) else f"{x:.2f}"
    for i, a in enumerate(akislar, 1):
        S, R = a["sen"], {s: hesapla(a["sen"][s]) for s in SEN}
        tum.append(R)
        fin, nak = f"Finance {i}", f"Cash {i}"
        et_ = lambda e: e.replace("{b}", a["birim"]).replace("{p}", pb)
        f1 = [(1, [hucre("A1", f"{a['ad']} · 1 unit = {a['birim']} (yellow cells are input, the rest are formulas)", "b")]),
              (2, [hucre("A2", "Input", "b")] + [hucre(f"{kol[s]}2", AD[s], "b") for s in SEN] + [hucre("E2", "Source / assumption", "b")])]
        ozet += [f"## {a['ad']} (1 unit = {a['birim']})", "", "| Item | Bad | Middle | Good | Source |", "|---|---|---|---|---|"]
        for k, et, b, _ in GIRDI:
            n, kay = satir[k], a["kaynak"].get(k, "ASSUMPTION, no source")
            f1.append((n, [hucre(f"A{n}", et_(et))] + [hucre(f"{kol[s]}{n}", S[s][k], {"p": "g", "y": "gy", "s": "gs"}[b]) for s in SEN] + [hucre(f"E{n}", kay)]))
            ozet.append(f"| {et_(et)} | " + " | ".join(g(S[s][k]) for s in SEN) + f" | {kay} |")
        f1.append((ilk - 1, [hucre(f"A{ilk-1}", "Result", "b")]))
        for k, et, fm, b in SONUC:
            n, cells = hs[k], [hucre(f"A{hs[k]}", et_(et), "b" if k in ("net_katki", "min_kasa") else "n")]
            for s in SEN:
                t = fm
                for x, r_ in satir.items():
                    t = t.replace(f"[{x}]", f"{kol[s]}{r_}")
                for x, r_ in hs.items():
                    t = t.replace(f"<{x}>", f"{kol[s]}{r_}")
                for x in SUT:
                    for m in (1, 12):
                        t = t.replace(f"@{x}:{m}@", f"'{nak}'!{nk[s, x]}{BASLIK + m}")
                t = t.replace(f":'{nak}'!", ":")
                cells.append(hucre(f"{kol[s]}{n}", R[s][k], b, t))
            f1.append((n, cells))
            ozet.append(f"| **{et_(et)}** | " + " | ".join(g(R[s][k]) for s in SEN) + " | formula |")
        ozet.append("")
        f2 = [(1, [hucre("A1", "Low within month: all payments first, then income. Taxes and your own salary are not included.", "b")]),
              (2, [hucre("A2", "Month", "b")] + [hucre(f"{nk[s, k]}2", f"{AD[s]} {SUT_AD[k]}", "b") for s in SEN for k in SUT])]
        for ay in range(1, 13):
            n = ay + BASLIK
            cells = [hucre(f"A{n}", ay)]
            for s in SEN:
                F = lambda k: f"'{fin}'!${kol[s]}${satir[k]}"
                H = lambda k: f"'{fin}'!${kol[s]}${hs[k]}"
                C = lambda k: f"{nk[s, k]}{n}"
                once = lambda k, bas: bas if ay == 1 else f"{nk[s, k]}{n-1}"
                kalan = f"{F('tekrar_orani')}*{once('hacim', '0')}"
                yeni = f"MAX(0,{F('adet_ay')}+(A{n}-1)*{F('artis_ay')})"
                tahsil = f"({F('fiyat')}-{H('kesinti')}-{H('iade')})"
                fml = {
                    "yeni": f"IF({F('kapasite_ay')}>0,MIN({yeni},MAX(0,{F('kapasite_ay')}-{kalan})),{yeni})",
                    "hacim": f"{C('yeni')}+{kalan}",
                    "alim": f"IF({F('parti_adet')}=0,{C('hacim')},ROUNDUP(ROUND(MAX(0,{C('hacim')}-{once('stok', '0')})/MAX({F('parti_adet')},0.000001),6),0)*{F('parti_adet')})",
                    "stok": f"{once('stok', '0')}+{C('alim')}-{C('hacim')}",
                    "dip": (f"{once('kasa', F('baslangic_nakit'))}+{F('on_odeme_orani')}*{C('hacim')}*{tahsil}-{C('alim')}*{F('parca')}"
                            f"-{C('hacim')}*({F('ambalaj')}+{F('gonderim')}+{F('diger_degisken')})-{C('yeni')}*{F('edinim')}-{F('sabit_ay')}"
                            + (f"-{F('yatirim')}" if ay == 1 else "")),
                    "kasa": (f"{C('dip')}+IF(A{n}>{F('tahsilat_gecikme_ay')},(1-{F('on_odeme_orani')})*INDEX({nk[s, 'hacim']}$3:{nk[s, 'hacim']}$14,"
                             f"MAX(1,A{n}-{F('tahsilat_gecikme_ay')}))*{tahsil},0)"),
                }
                cells += [hucre(C(k), R[s]["ay"][k][ay - 1], "p" if k in ("dip", "kasa") else "s", fml[k]) for k in SUT]
            f2.append((n, cells))
        sayfalar += [(fin, sayfa(f1, [60, 18, 18, 18, 60])), (nak, sayfa(f2, [6] + [15] * 18))]
    # Total: cash of all streams
    T, top = {s: {k: [sum(R[s]["ay"][k][m] for R in tum) for m in range(12)] for k in ("dip", "kasa")} for s in SEN}, []
    top.append((1, [hucre("A1", f"{d.get('fikir', 'Idea')} · total cash ({pb})", "b")]))
    top.append((2, [hucre("A2", "Month", "b")] + [hucre(f"{harf(2 + i * 2 + j)}2", f"{AD[s]} {SUT_AD[k]}", "b") for i, s in enumerate(SEN) for j, k in enumerate(("dip", "kasa"))]))
    for ay in range(1, 13):
        n = ay + BASLIK
        top.append((n, [hucre(f"A{n}", ay)] + [hucre(f"{harf(2 + i * 2 + j)}{n}", T[s][k][ay - 1], "p", "+".join(f"'Cash {x}'!{nk[s, k]}{n}" for x in range(1, len(tum) + 1)))
                                               for i, s in enumerate(SEN) for j, k in enumerate(("dip", "kasa"))]))
    sonuc = {s: min(T[s]["dip"]) for s in SEN}
    top.append((16, [hucre("A16", "Lowest", "b")] + [hucre(f"{harf(2 + i * 2)}16", sonuc[s], "p", f"MIN({harf(2 + i * 2)}3:{harf(2 + i * 2)}14)") for i, s in enumerate(SEN)]))
    uy = lambda x: "CASH GOES NEGATIVE" if x < -0.005 else "ok"
    top.append((17, [hucre("A17", "Warning", "b")] + [hucre(f"{harf(2 + i * 2)}17", uy(sonuc[s]), "u", f'IF({harf(2 + i * 2)}16<-0.005,"CASH GOES NEGATIVE","ok")') for i, s in enumerate(SEN)]))
    sayfalar.insert(0, ("Total", sayfa(top, [12] + [24] * 6)))
    ozet += ["## Total cash", "", "| | Bad | Middle | Good |", "|---|---|---|---|",
             f"| Lowest cash ({pb}) | " + " | ".join(g(sonuc[s]) for s in SEN) + " |",
             f"| Cash after month 12 ({pb}) | " + " | ".join(g(T[s]["kasa"][11]) for s in SEN) + " |",
             "| Warning | " + " | ".join(uy(sonuc[s]) for s in SEN) + " |"]
    yaz(cikti, sayfalar, pb)
    Path(cikti).with_name(Path(cikti).stem + "_ozet.md").write_text("\n".join(ozet) + "\n", encoding="utf-8")
    return akislar, tum, sonuc


def yaz(cikti, sayfalar, pb):
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    xf = lambda num, font=0, fill=0: f'<xf numFmtId="{num}" fontId="{font}" fillId="{fill}" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"/>'
    bicim = escape(f'#,##0.00\\ "{pb.replace(chr(34), "")}"', {'"': "&quot;"})
    stil = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet {ns}>'
            f'<numFmts count="1"><numFmt numFmtId="164" formatCode="{bicim}"/></numFmts>'
            '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font>'
            '<font><b/><sz val="11"/><color rgb="FFC00000"/><name val="Calibri"/></font></fonts>'
            '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
            '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/></patternFill></fill></fills>'
            '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
            f'<cellXfs count="9">{xf(0)}{xf(0,1)}{xf(164)}{xf(10)}{xf(4)}{xf(164,0,2)}{xf(10,0,2)}{xf(4,0,2)}{xf(0,2)}</cellXfs></styleSheet>')
    P = "http://schemas.openxmlformats.org/package/2006/"
    O = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    M = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    B = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    no = range(1, len(sayfalar) + 1)
    with zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f'{B}<Types xmlns="{P}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{M}sheet.main+xml"/>'
                   + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{M}worksheet+xml"/>' for i in no) + f'<Override PartName="/xl/styles.xml" ContentType="{M}styles+xml"/></Types>')
        z.writestr("_rels/.rels", f'{B}<Relationships xmlns="{P}relationships"><Relationship Id="rId1" Type="{O}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", f'{B}<workbook {ns} xmlns:r="{O}"><sheets>' + "".join(f'<sheet name="{escape(ad)}" sheetId="{i}" r:id="rId{i}"/>' for i, (ad, _) in zip(no, sayfalar)) + '</sheets><calcPr calcId="0" fullCalcOnLoad="1"/></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", f'{B}<Relationships xmlns="{P}relationships">' + "".join(f'<Relationship Id="rId{i}" Type="{O}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in no) + f'<Relationship Id="rId{len(sayfalar)+1}" Type="{O}/styles" Target="styles.xml"/></Relationships>')
        z.writestr("xl/styles.xml", stil)
        for i, (_, x) in zip(no, sayfalar):
            z.writestr(f"xl/worksheets/sheet{i}.xml", x)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--ornek":
        if Path(a[1]).exists():
            sys.exit(f"{a[1]} already exists, not overwritten")
        akis = {"ad": "<source of income>", "birim": "<what is 1 unit: piece, customer-month, project, portion ...>",
                "senaryolar": {s: {k: None for k, *_ in GIRDI} for s in SEN},
                "kaynaklar": {k: "<URL and date, or ASSUMPTION: reason>" for k, *_ in GIRDI}}
        Path(a[1]).write_text(json.dumps({"fikir": "<name>", "para_birimi": "€", "akislar": [akis]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("template written:", a[1])
    elif len(a) == 2:
        akislar, tum, sonuc = uret(json.loads(Path(a[0]).read_text(encoding="utf-8")), a[1])
        for x, R in zip(akislar, tum):
            print(f"{x['ad']}: net unit contribution " + " / ".join(f"{R[s]['net_katki']:.2f}" for s in SEN) + " · break-even " + " / ".join(str(R[s]["basabas"]) for s in SEN))
        print("Total lowest cash: " + " / ".join(f"{sonuc[s]:.2f}" for s in SEN))
    else:
        sys.exit(__doc__)
