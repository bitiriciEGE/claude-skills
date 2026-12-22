// Library of mechanisms: small devices made of cable and wood. Each one shows a single physical event.
// Usage: MEK.kur(tl, "#box", "terazi", t, {sure, ...options}). #box is a positioned <div>; a 600x600 SVG is drawn into it.
// The scene root must be .si (or .mek-kok); the colour set comes from data-renk / window.SI_RENK. Everything is drawn from p (0..1), so seeking backwards works.
window.MEK = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const RENK = { yesil: ["ahsap-ceviz", "#2c170b", "#f6ead6"], mavi: ["ahsap-hus", "#8d6a3e", "#211a2b"], gece: ["ahsap-mese", "#553513", "#20140a"], kirmizi: ["ahsap", "#6b3714", "#17191c"] };
  const sin = Math.sin, cos = Math.cos, PI = Math.PI;
  const ara = (p, a, b) => Math.max(0, Math.min(1, (p - a) / (b - a)));
  const yum = (x) => 1 - (1 - x) ** 4;                       // starts fast, stops without a bounce
  const ic = (x) => x * x * (3 - 2 * x);
  const kac = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const f = (n) => n.toFixed(1);
  const KAT = ["kb-golge2", "kb-golge", "kb-kenar", "kb-govde", "kb-orta", "kb-isik"];
  const kab = (d) => KAT.map((c) => `<path class="${c}" d="${d}"/>`).join("");
  const kutu = (x, y, w, h, r = 10) => `M${x + r} ${y}h${w - 2 * r}q${r} 0 ${r} ${r}v${h - 2 * r}q0 ${r} ${-r} ${r}h${-(w - 2 * r)}q${-r} 0 ${-r} ${-r}v${-(h - 2 * r)}q0 ${-r} ${r} ${-r}z`;
  const daire = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;
  function cark(r, n, dis = 20) { let d = ""; for (let i = 0; i < n; i++) { const a = (2 * PI * i) / n, w = (2 * PI) / n;
    [[r, 0], [r + dis, 0.14], [r + dis, 0.36], [r, 0.5]].forEach(([q, k]) => { d += `${d ? "L" : "M"}${f(q * cos(a + w * k))} ${f(q * sin(a + w * k))}`; }); } return d + "z"; }

  function kur(tl, kap, ad, t, o = {}) {
    if (typeof kap === "string") kap = document.querySelector(kap);
    if (!kap) throw Error("container of the mechanism not found: " + ad);
    if (!M[ad]) throw Error("unknown mechanism: " + ad + " (" + Object.keys(M).join(", ") + ")");
    const kok = kap.closest(".si"), renk = kap.closest("[data-renk]")?.dataset.renk || window.SI_RENK || "gece"; if (!RENK[renk]) throw Error("unknown colour set: " + renk);
    if (kok) { kok.dataset.renk = renk; if (!kok.classList.contains("mek-kok")) kok.dataset.cizim ||= "kablo"; } // without SI.cizgi in the scene, background and cable colour come from here
    const R = RENK[renk], id = "mk" + (kap.id || ad);
    const svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", "0 0 600 600"); svg.classList.add("si-svg", "mek-svg"); kap.appendChild(svg);
    svg.innerHTML = `<defs><pattern id="${id}d" width="900" height="670" patternUnits="userSpaceOnUse"><image href="assets/doku/${R[0]}.jpg" width="900" height="670" preserveAspectRatio="none"/></pattern>
      <linearGradient id="${id}i" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient></defs><g></g>`;
    const g = svg.lastElementChild;
    // wooden part: thickness always to the bottom right, the light keeps its direction when the part turns
    const tah = (d, tr = "", der = 14) => { let s = '<g class="kablo-dolgu">'; for (let n = der; n > 0; n -= 2) s += `<g transform="translate(${n} ${n})"><path class="dl-yan" transform="${tr}" d="${d}" fill="${R[1]}" stroke="${R[1]}"/></g>`;
      return s + `<path class="dl-ic" transform="${tr}" d="${d}" fill="url(#${id}d)"/><path class="dl-isik" transform="${tr}" d="${d}" fill="url(#${id}i)"/></g>`; };
    const yazi = (x, y, s, b = 48, ek = "") => `<text x="${x}" y="${y}" font-size="${b}" text-anchor="middle" dominant-baseline="central" fill="${R[2]}" class="mek-yazi" ${ek}>${kac(s)}</text>`;
    // fit long labels on the plate: approximate width 0.56 x font size
    const levha = (x, y, s, w = 230, h = 78) => { const b = Math.min(50, (w - 24) / (0.56 * Math.max(1, String(s).length))); return tah(kutu(x - w / 2, y - h / 2, w, h), "", 10) + yazi(x, y + 2, s, b); };
    const ciz = M[ad](o, { tah, yazi, levha, id }), st = { p: 0 }, sure = o.sure || 1.1;
    const bas = () => { g.innerHTML = ciz(st.p); };
    bas(); tl.fromTo(st, { p: 0 }, { p: 1, duration: sure, ease: "none", onUpdate: bas }, t);
    return svg;
  }

  const M = {
    // NUMBER: number drums turn as the cable is pulled. {sayi:"48", birim:"hours"}
    tambur: (o, { tah, yazi, id }) => { const r = String(o.sayi), n = r.length, w = Math.min(130, 480 / n), x0 = 300 - (n * w) / 2; return (p) => {
      const c = yum(ara(p, 0, 0.85)); let s = kab(`M${f(x0 + n * w + 46)} 60V${f(200 + 150 * c)}`) + tah(daire(x0 + n * w + 46, 200 + 150 * c, 26), "", 8) + tah(kutu(x0 - 26, 170, n * w + 52, 220));
      [...r].forEach((h, i) => { const x = x0 + i * w; s += `<clipPath id="${id}t${i}"><rect x="${x + 5}" y="192" width="${w - 10}" height="176" rx="8"/></clipPath><rect x="${x + 5}" y="192" width="${w - 10}" height="176" rx="8" fill="#0d0a07" opacity=".82"/>`;
        if (/\d/.test(h)) { const hedef = +h + 10 * (i + 1), k = hedef * yum(ara(p, 0.05 * i, 0.7 + (0.3 * (i + 1)) / n)); s += `<g clip-path="url(#${id}t${i})">`; for (let j = Math.floor(k) - 1; j <= Math.ceil(k) + 1; j++) s += `<text x="${x + w / 2}" y="${f(280 + (j - k) * 150)}" font-size="${f(w * 1.12)}" text-anchor="middle" dominant-baseline="central" fill="#fff3df" class="mek-yazi">${((j % 10) + 10) % 10}</text>`; s += "</g>"; }
        else s += `<text x="${x + w / 2}" y="280" font-size="${f(w)}" text-anchor="middle" dominant-baseline="central" fill="#fff3df" class="mek-yazi">${kac(h)}</text>`; });
      return s + (o.birim ? tah(kutu(170, 420, 260, 78), "", 10) + yazi(300, 461, o.birim, Math.min(50, 420 / o.birim.length)) : ""); }; },
    // COMPARISON: the heavy side goes down. {sol, sag, agir:"sol"|"sag"|"esit"}
    terazi: (o, { tah, levha }) => (p) => { const y = { sol: -1, sag: 1, esit: 0 }[o.agir || "esit"], a = y * 13 * (1 - Math.exp(-6 * p) * cos(9 * p)) * ara(p, 0, 0.08), q = (a * PI) / 180, X = 215 * cos(q), Y = 215 * sin(q);
      const kefe = (yon, s) => { const x = 300 + yon * X, yy = 190 + yon * Y; return kab(`M${f(x)} ${f(yy)}V${f(yy + 120)}`) + levha(x, yy + 160, s, 190, 86); };
      return tah("M282 200h36l22 330h-80z") + tah(kutu(180, 520, 240, 34)) + kefe(-1, o.sol) + kefe(1, o.sag) + tah(kutu(-235, -17, 470, 34), `translate(300 190) rotate(${f(a)})`) + tah(daire(300, 190, 24), "", 8); },
    // AMOUNT: two spools wind up different lengths of cable. {sol, sag, oran:[1, 0.35]}; the ratio needs a source
    bobin: (o, { tah, levha }) => (p) => { const [a, b] = o.oran || [1, 0.4], e = Math.max(a, b), c = yum(p); return [[165, a / e, o.sol], [435, b / e, o.sag]].map(([x, k, s]) => { const n = Math.max(0.6, 5 * k * c); let h = tah(kutu(x - 26, 130, 52, 300), "", 8);
      for (let y = 185; y <= 375; y += 27) { const w = 26 + n * 15; h += kab(`M${f(x - w)} ${y}H${f(x + w)}`); } return h + tah(kutu(x - 115, 120, 230, 34)) + tah(kutu(x - 115, 400, 230, 34)) + levha(x, 500, s, 230, 74); }).join(""); },
    // MEASURE: the jaw slides to the value. {deger, enCok, yazi:"3 mm"}
    kaliper: (o, { tah, yazi, levha }) => (p) => { const x = 110 + 380 * Math.min(1, o.deger / o.enCok) * yum(p); let s = tah(kutu(50, 330, 500, 66)); for (let i = 0; i <= 10; i++) s += `<path d="M${110 + 38 * i} 334v${i % 5 ? 18 : 34}" stroke="#20140a" stroke-width="4" opacity=".7"/>`;
      return kab(`M110 280H${f(x)}`) + s + tah("M70 180h40v230h-40z") + tah("M0 180h40v230h-40z", `translate(${f(x)} 0)`) + levha(300, 490, o.yazi, 260); },
    // CAUSE AND EFFECT: turning one turns the other the opposite way. {sol, sag}
    disli: (o, { tah, levha }) => { const A = cark(112, 14), B = cark(112, 14); return (p) => { const a = 154 * ic(p); return kab(`M30 90H${f(60 + 60 * ic(p))}C190 90 180 130 180 170`) + tah(A, `translate(180 270) rotate(${f(a)})`) + tah(B, `translate(424 270) rotate(${f(-a + 13)})`) + tah(daire(180, 270, 26), "", 6) + tah(daire(424, 270, 26), "", 6) + levha(166, 470, o.sol) + levha(438, 470, o.sag); }; },
    // PUSH: the cam turns and pushes the slide sideways. {neden, sonuc}
    kam: (o, { tah, levha }) => (p) => { const a = 90 - 90 * ic(ara(p, 0, 0.8)), q = (a * PI) / 180, uz = Math.sqrt((150 * cos(q)) ** 2 + (74 * sin(q)) ** 2), x = 170 + uz; return tah(kutu(60, 372, 490, 30)) + tah("M-150 0a150 74 0 1 0 300 0a150 74 0 1 0 -300 0z", `translate(170 270) rotate(${f(a)})`) + tah(daire(170, 270, 22), "", 6) + tah(kutu(0, 215, 190, 120), `translate(${f(x + 8)} 0)`) + levha(170, 480, o.neden) + levha(Math.max(412, Math.min(460, x + 103)), 480, o.sonuc); },
    // LIMIT: the bead slides to the threshold, the latch drops and locks. {yazi}
    mandal: (o, { tah, levha }) => (p) => { const x = 90 + 300 * ic(ara(p, 0, 0.68)), m = yum(ara(p, 0.68, 0.8)); return kab("M20 300H580") + tah(kutu(x - 45, 255, 90, 90, 20)) + tah(kutu(430, 170 - 70 * (1 - m), 44, 190)) + tah(kutu(395, 150 - 70 * (1 - m), 114, 34)) + levha(300, 460, o.yazi, 340); },
    // LOAD: the beam bends, read against a straight line. {yazi, yuk:0..1}
    kiris: (o, { tah, levha }) => (p) => { const e = 150 * (o.yuk ?? 0.8) * (1 - Math.exp(-5 * p) * cos(8 * p)), y = 210; return `<path d="M60 ${y}H540" stroke="#fff3df" stroke-width="5" stroke-dasharray="16 14" opacity=".9"/>` + tah(kutu(40, y + 26, 46, 260)) + tah(kutu(514, y + 26, 46, 260)) + kab(`M300 ${f(y + e / 2 + 10)}V${f(y + e / 2 + 140)}`) + tah(`M50 ${y - 14}Q300 ${f(y - 14 + e)} 550 ${y - 14}v30Q300 ${f(y + 16 + e)} 50 ${y + 16}z`) + levha(300, y + e / 2 + 170, o.yazi, 270); },
    // LINK: the cable joins two parts, the part at the end lights up. {sol, sag}
    devre: (o, { tah, yazi }) => (p) => { const k = ic(ara(p, 0, 0.78)), ac = ara(p, 0.78, 0.9); let d = "M150 260"; const n = Math.round(60 * k); for (let i = 1; i <= n; i++) { const u = i / 60; d += `L${f(150 + 300 * u)} ${f(260 + 130 * sin(PI * u))}`; }
      const b = (s) => Math.min(46, 330 / Math.max(1, String(s).length)); return (n ? kab(d) : "") + tah(kutu(30, 190, 210, 130)) + yazi(135, 257, o.sol, b(o.sol)) + `<ellipse cx="465" cy="255" rx="160" ry="120" fill="var(--k2)" opacity="${f(0.42 * ac)}" style="filter:blur(34px)"/>` + tah(kutu(360, 190, 210, 130)) + yazi(465, 257, o.sag, b(o.sag)); },
    // SETTLING: a vibrating cable calms down between guides. {yazi}
    sonum: (o, { tah, levha }) => (p) => { let d = ""; for (let i = 0; i <= 70; i++) { const u = i / 70; d += `${i ? "L" : "M"}${f(30 + 540 * u)} ${f(270 + 110 * Math.exp(-4.2 * p) * sin(PI * u) * cos(p * 34 + u * 7) * (p < 1 ? 1 : 0))}`; } return kab(d) + tah(kutu(20, 200, 44, 140)) + tah(kutu(536, 200, 44, 140)) + levha(300, 460, o.yazi, 340); },
    // NAME: a single wooden plate hanging on a cable. {yazi}
    levha: (o, { levha }) => (p) => { const a = 9 * Math.exp(-4 * p) * cos(10 * p) * (p < 1 ? 1 : 0); return `<g transform="rotate(${f(a)} 300 0)">${kab("M300 0V250")}${levha(300, 300, o.yazi, 460, 130)}</g>`; },
  };
  return { kur, adlar: Object.keys(M) };
})();
