"""Team log: work/ekip/akis.jsonl -> canli.html (chat view that refreshes itself).
Usage: python ekip_akisi.py ekle <team_folder> <Claude|Gemini|ChatGPT|DeepSeek|User|System> "<short text>" [report_file]
       python ekip_akisi.py html <team_folder>"""
import html, json, sys, time
from pathlib import Path

RENK = {"Claude": "#D97757", "Gemini": "#4EA8FF", "ChatGPT": "#3DDC97", "DeepSeek": "#A78BFA", "User": "#FFE066", "System": "#9AA3AF"}

def yaz_html(k: Path):
    satirlar = []
    f = k / "akis.jsonl"
    if f.exists():
        for s in f.read_text(encoding="utf-8").splitlines():
            try:
                satirlar.append(json.loads(s))
            except json.JSONDecodeError:
                pass
    bitti = any(s.get("kim") == "System" and s.get("metin", "").startswith("DONE") for s in satirlar)
    parca = []
    for s in satirlar:
        kim = s.get("kim", "System"); r = RENK.get(kim, "#9AA3AF")
        yan = "sag" if kim in ("Gemini", "ChatGPT", "DeepSeek") else ("orta" if kim == "System" else "sol")
        link = f' · <a href="{html.escape(s["rapor"])}">report</a>' if s.get("rapor") else ""
        parca.append(f'<div class="b {yan}" style="border-color:{r}"><div class="u" style="color:{r}">{html.escape(kim)}'
                     f' <span>{html.escape(s.get("saat", ""))}{link}</span></div>{html.escape(s.get("metin", "")).replace(chr(10), "<br>")}</div>')
    yenile = "" if bitti else '<meta http-equiv="refresh" content="4">'
    sayfa = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">{yenile}<title>Team live</title><style>
body{{background:#14161B;color:#F2EFE6;font:15px/1.45 "Segoe UI",system-ui,sans-serif;margin:0;padding:14px}}
h1{{font-size:16px;color:#9AA3AF;margin:0 0 12px}} .b{{max-width:78%;margin:8px 0;padding:8px 12px;border-left:4px solid;
background:#1E2128;border-radius:8px}} .sag{{margin-left:auto;border-left:0;border-right:4px solid}} .orta{{margin:10px auto;
max-width:90%;text-align:center;background:none;border:0;color:#9AA3AF;font-size:13px}} .u{{font-weight:600;font-size:13px}}
.u span{{color:#6B7280;font-weight:400;margin-left:6px}} a{{color:#7FD6FF}}</style></head><body>
<h1>Team log · {html.escape(k.parent.parent.name)}{'' if bitti else ' · live'}</h1>{''.join(parca)}
<div id="son"></div><script>document.getElementById('son').scrollIntoView()</script></body></html>"""
    (k / "canli.html").write_text(sayfa, encoding="utf-8")

def main(a):
    if len(a) >= 2 and a[0] == "html":
        yaz_html(Path(a[1])); return
    if len(a) >= 4 and a[0] == "ekle":
        k = Path(a[1]); k.mkdir(parents=True, exist_ok=True)
        s = {"saat": time.strftime("%H:%M:%S"), "kim": a[2], "metin": a[3]}
        if len(a) > 4:
            s["rapor"] = a[4]
        with (k / "akis.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(s, ensure_ascii=False) + "\n")
        yaz_html(k); return
    print(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:])
