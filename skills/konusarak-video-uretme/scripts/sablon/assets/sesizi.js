// Voice-trace design language: the waveform of the speaker is a single line and everything drawn is bent from it. window.ZARF (30 fps, 0..1) comes from kur.py.
window.SI = (() => {
  const NS = "http://www.w3.org/2000/svg", N = 520, bellek = {};
  const ses = (T) => { const Z = window.ZARF || [], f = Math.max(0, T) * 30, a = Math.floor(f), k = f - a; return (Z[a] || 0) * (1 - k) + (Z[a + 1] || 0) * k; };
  const yum = (x) => (x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x));
  const ornekle = (d, gecici) => { if (bellek[d]) return bellek[d]; const p = document.createElementNS(NS, "path"); p.setAttribute("d", d);
    const L = p.getTotalLength(), o = []; for (let i = 0; i <= N; i++) { const c = p.getPointAtLength((L * i) / N); o.push([c.x, c.y]); } if (!gecici) bellek[d] = o; return o; };
  const dalga = (T, y, g) => { const o = []; for (let i = 0; i <= N; i++) { const x = 60 + (960 * i) / N; o.push([x, y + ses(T - ((N - i) / N) * 1.5) * g * Math.sin(i * 0.5)]); } return o; };
  const el = (kok, d, a) => { const e = document.createElementNS(NS, d); for (const k in a) e.setAttribute(k, a[k]); kok.appendChild(e); return e; };
  const kutu = (x, y, w, h) => `M${x} ${y}h${w}v${h}h${-w}z`;
  // shapes drawn in one stroke (1080x1920; drawing area y 380-1180, ground line 1180)
  const kule = (n) => { let d = `M60 1180 H370 V1140`; for (let i = 0; i < n; i++) { d += ` a170 44 0 1 1 340 0 a170 44 0 1 1 -340 0 l0 -46`; } return d; };
  const kopru = () => { let d = "M60 960 H250 V560 V960 V560"; const c = (x) => 560 + 290 * (1 - ((x - 540) / 290) ** 2); let x = 250;
    for (let h = 308; h <= 772; h += 58) { for (; x <= h; x += 14.5) d += ` L${x} ${c(x)}`; d += ` L${h} ${c(h)} V960 V${c(h)}`; } return d + ` L830 560 V960 V560 V960 H1020`; };
  const jeton = (y) => `M370 ${y} v-44 a170 44 0 0 1 340 0 v44 a170 44 0 0 1 -340 0z M710 ${y - 44} a170 44 0 0 1 -340 0`; // single token, fill + outline
  const S = {
    vinc: (y = 840, tugla = 1) => `M60 1180 H260 V560 H350 V1180 H260 L350 1070 L260 960 L350 850 L260 740 L350 630 L260 560 H130 V630 H190 V560 H260 V470 H350 V560 L305 470 L880 560 H740 V${y}` +
      (tugla ? ` H590 V${y + 150} H890 V${y} H740` : ` h26 v34 h-34`),
    kule, kopru: kopru(),
    basamak: "M60 1180 H130 V520 H340 V1180 H410 V640 H620 V1180 H690 V1020 H900 V1180 H1020",
    araba: "M60 1180 H330 a90 90 0 1 1 0 -180 a90 90 0 1 1 0 180 V1090 L710 1000 L930 930 L710 1000 L690 1180 L650 1012 L380 1000 L230 740 H820 L710 1000 L690 1180 H1020",
    kavanoz: (k) => `M60 1180 H320 V600 C320 530 390 540 390 480 V430 H360 V${430 - 60 * k} H720 V430 H390 H690 V480 C690 540 760 530 760 600 V1180 H320 H1020`,
    istem: "M60 1180 H120 V470 H930 V1080 H120 V1180 H1020",
    kitap: "M60 1180 H540 V640 C460 560 300 560 170 620 V1080 C300 1020 460 1020 540 1100 C620 1020 780 1020 910 1080 V620 C780 560 620 560 540 640 V1180 H1020",
  };
  // Drawing styles: same points, different pen. Chosen by data-cizim on .si or window.SI_CIZIM.
  const yolu = (p) => "M" + p.map((c) => c[0].toFixed(1) + " " + c[1].toFixed(1)).join("L");
  const UC = [11 * Math.cos(-0.7), 11 * Math.sin(-0.7)]; // fixed-angle nib of the calligraphy pen
  const kesik = (p) => { let d = ""; for (let i = 1; i < p.length; i++) { const a = p[i - 1], b = p[i], f = (c, k) => (c[0] + k * UC[0]).toFixed(1) + " " + (c[1] + k * UC[1]).toFixed(1); const y = (b[0] - a[0]) * UC[1] - (b[1] - a[1]) * UC[0] >= 0 ? 1 : -1; /* same winding: a line that turns back must not leave holes */ d += `M${f(a, y)}L${f(b, y)}L${f(b, -y)}L${f(a, -y)}Z`; } return d; };
  // colour sets for cable: wood texture, colour of the side. Cable, background and text colours are in sesizi.css (data-renk).
  const RENK = { yesil: ["ahsap-ceviz", "#2c170b"], mavi: ["ahsap-hus", "#8d6a3e"], gece: ["ahsap-mese", "#553513"], kirmizi: ["ahsap", "#6b3714"] };
  const DERIN = 18; // thickness of wooden parts (px); light from the top left, side to the bottom right
  const KALEM = {
    duz: { kat: ["si-cizgi"], d: yolu, titre: 5 },
    kablo: { kat: ["kb-golge2", "kb-golge", "kb-kenar", "kb-govde", "kb-orta", "kb-yansi", "kb-isik"], d: yolu, titre: 3 },
    hat: { kat: ["ht-uc"], d: kesik, titre: 2 },
    nakis: { kat: ["nk-golge", "nk-ip", "nk-bukum", "nk-isik"], d: yolu, titre: 0 },
  };
  const tanimla = (svg, ad, renk) => { const d = el(svg, "defs", {}), id = svg.id;
    if (ad === "kablo") { const t = el(d, "pattern", { id: id + "-dl", width: 1080, height: 805, patternUnits: "userSpaceOnUse" }); el(t, "image", { href: `assets/doku/${RENK[renk][0]}.jpg`, width: 1080, height: 805, preserveAspectRatio: "none" });
      [["-yuz", 0, 1, [[0, "#fff", 0.34], [0.45, "#fff", 0], [1, "#000", 0.3]]], ["-sil", 1, 0, [[0, "#000", 0.28], [0.3, "#fff", 0.32], [0.55, "#fff", 0], [1, "#000", 0.55]]]].forEach(([ek, x2, y2, du]) => {
        const q = el(d, "linearGradient", { id: id + ek, x1: 0, y1: 0, x2: x2 || 0.6, y2 }); du.forEach((k) => el(q, "stop", { offset: k[0], "stop-color": k[1], "stop-opacity": k[2] })); }); }
    if (ad === "hat") { const t = el(d, "pattern", { id: id + "-dl", width: 17, height: 17, patternUnits: "userSpaceOnUse", patternTransform: "rotate(38)" }); el(t, "rect", { width: 17, height: 9.5, class: "ht-tara" }); }
    if (ad === "nakis") { const t = el(d, "pattern", { id: id + "-dl", width: 9, height: 74, patternUnits: "userSpaceOnUse", patternTransform: "rotate(62)" });
      [[0, 0], [4.5, 37]].forEach((k) => { el(t, "rect", { x: k[0], y: 0, width: 4.5, height: 74, class: "nk-d1" }); el(t, "rect", { x: k[0] + 1, y: 0, width: 1.4, height: 74, class: "nk-d2" }); el(t, "rect", { x: k[0], y: k[1], width: 4.5, height: 2.5, class: "nk-d3" }); }); }
    return `url(#${id}-dl)`; };
  /* cizgi(tl, svg, T0, sure, olaylar, dolgular, o)
     olaylar (events): [{t, d, s}] s = SVG path or "dalga" (wave); first event at t:0. dolgular (fills): [{t, son, s, kontur}], filled from the bottom. o: {y, g} place and height of the wave */
  function cizgi(tl, svg, T0, sure, olaylar, dolgular = [], o = {}) {
    if (typeof svg === "string") svg = document.querySelector(svg);
    svg.setAttribute("viewBox", "0 0 1080 1920"); svg.classList.add("si-svg");
    const kap = svg.closest(".si"), ad = kap?.dataset.cizim || window.SI_CIZIM || "kablo", kal = KALEM[ad];
    if (!kal) throw Error("unknown drawing style: " + ad);
    if (kap) kap.dataset.cizim = ad; // background and text colour follow the style
    const renk = kap?.dataset.renk || window.SI_RENK || "gece"; if (!RENK[renk]) throw Error("unknown cable colour: " + renk);
    if (kap) kap.dataset.renk = renk;
    const dl = ad === "duz" ? null : tanimla(svg, ad, renk);
    const D = dolgular.map((x) => { let p;
      if (!dl) p = el(svg, "path", { d: x.s, class: "si-dolgu" + (x.kontur ? " si-kontur" : "") });
      else { p = el(svg, "g", { class: ad + "-dolgu" }); if (ad === "hat") el(p, "path", { d: x.s, class: "ht-zemin" });
        const sil = x.s.includes("a170 44"); // tokens are cylinders already: round light instead of thickness
        if (ad === "kablo" && !sil) for (let n = x.derin ?? DERIN; n > 0; n -= 2) el(p, "path", { d: x.s, fill: RENK[renk][1], stroke: RENK[renk][1], transform: `translate(${n} ${n})`, class: "dl-yan" });
        el(p, "path", { d: x.s, fill: dl, class: "dl-ic" });
        if (ad === "kablo") el(p, "path", { d: sil ? x.s.split(/(?=M)/)[0] : x.s, fill: `url(#${svg.id}${sil ? "-sil" : "-yuz"})`, class: "dl-isik" });
        if (sil && ad === "kablo") { const [, , y] = x.s.match(/M(\d+) (-?\d+)/); el(p, "ellipse", { cx: 540, cy: y - 44, rx: 168, ry: 43, class: "dl-ust" }); }
        if (x.kontur) { if (ad === "hat") x.s.split(/(?=M)/).forEach((a) => el(p, "path", { d: kesik(ornekle(a)), class: "ht-uc" })); else el(p, "path", { d: x.s, class: "dl-kenar" }); } }
      p.style.opacity = 0; return p; });
    const P = kal.kat.map((c) => el(svg, "path", { class: c })), yaz = (d) => P.forEach((q) => q.setAttribute("d", d)), st = { t: 0 }, sek = (s, T) => (s === "dalga" ? dalga(T, o.y || 820, o.g || 300) : ornekle(s));
    const ciz = () => { const t = st.t, T = T0 + t; let i = 0; while (i + 1 < olaylar.length && t >= olaylar[i + 1].t) i++;
      const e = olaylar[i];
      if (e.f) { const k = yum((t - e.t) / (e.d || 0.45)); yaz(ad === "duz" ? e.f(k) : kal.d(ornekle(e.f(k), 1))); return; } // movement of the same object, without distortion
      let p = sek(e.s, T); if (i > 0) { const k = yum((t - e.t) / (e.d || 0.45)); if (k < 1) { const o0 = olaylar[i - 1], a = sek(o0.f ? o0.f(1) : o0.s, T); p = p.map((c, j) => [a[j][0] + (c[0] - a[j][0]) * k, a[j][1] + (c[1] - a[j][1]) * k]); } }
      if (e.s !== "dalga") { const g = ses(T) * kal.titre; p = p.map((c, j) => [c[0], c[1] + g * Math.sin(j * 0.13 + T * 9)]); }
      yaz(kal.d(p)); };
    ciz(); tl.fromTo(st, { t: 0 }, { t: sure, duration: sure, ease: "none", onUpdate: ciz }, 0);
    dolgular.forEach((x, i) => { if (x.t <= 0) D[i].style.opacity = 1; // ready with the scene (the first frame is the cover)
      else tl.fromTo(D[i], { opacity: 1, clipPath: "inset(100% -30% -30% -30%)" }, { clipPath: "inset(-30% -30% -30% -30%)", duration: x.d || 0.3, ease: "power2.out", immediateRender: false }, x.t);
      if (x.son) tl.set(D[i], { opacity: 0 }, x.son); });
    return D;
  }
  // live voice line across a photo
  function iz(tl, svg, T0, sure, y = 1050) { if (typeof svg === "string") svg = document.querySelector(svg); svg.classList.add("si-foto-iz"); cizgi(tl, svg, T0, sure, [{ t: 0, s: "dalga" }], [], { y, g: 46 }); }
  // a photo enters as a slice on the word, then opens. yon: "sag" right | "orta" middle | "alt" from the caption band; kal: how long the slice waits
  function dilim(tl, s, t, yon = "sag", kal = 0.3) {
    const a = { sag: ["inset(0% 0% 0% 100%)", "inset(0% 0% 0% 60%)"], orta: ["inset(48% 0% 48% 0%)", "inset(36% 0% 36% 0%)"], alt: ["inset(56% 0% 34% 0%)", "inset(52% 0% 28% 0%)"] }[yon];
    tl.fromTo(s, { visibility: "hidden", clipPath: a[0] }, { visibility: "visible", clipPath: a[1], duration: 0.2, ease: "power3.out" }, t);
    tl.to(s, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.32, ease: "power4.inOut" }, t + 0.2 + kal);
  }
  const goster = (tl, s, t, son) => { tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: 0.12, ease: "none" }, t); if (son) tl.to(s, { opacity: 0, duration: 0.12, ease: "none" }, son); };
  return { ses, yum, cizgi, iz, dilim, goster, S, kutu, jeton };
})();
