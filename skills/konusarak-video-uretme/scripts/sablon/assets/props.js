/* Library of props and movements (konusarak-video-uretme). Synchronous, no network requests, seeded randomness.
 * Usage (script inside the <template> of a scene):
 *   P.kur(document.querySelector('[data-composition-id="s03"]'));   // fills the [data-prop] placeholders
 *   const tl = gsap.timeline({ paused: true });
 *   A.gir(tl, "#s03-pencere", 0.2, { yon: "alt" });  A.laptopAc(tl, "#s03-laptop", 0.1); ...
 *   window.__timelines["s03"] = tl;
 * For a new prop add P.yap[<name>] and, if needed, A.<action>; add a line to references/library.md.
 */
(function () {
  const q = (s, r) => (typeof s === "string" ? (r || document).querySelector(s) : s);
  const DIL = document.documentElement.lang || "en", TR = DIL === "tr"; // set by kur.py --lang
  const LOGO = () => window.LOGO || {};
  const RENK = { claude: "#D97757", chatgpt: "#10A37F", openai: "#10A37F", gemini: "#4C8DF6", googlegemini: "#4C8DF6",
    deepseek: "#4D6BFE", instagram: "#E4405F", tiktok: "#111111", anthropic: "#191919", notion: "#111111", github: "#181717", youtube: "#FF0000", perplexity: "#1FB8CD", x: "#000000" };
  const AD = { claude: "Claude", chatgpt: "ChatGPT", openai: "ChatGPT", gemini: "Gemini", googlegemini: "Gemini",
    deepseek: "DeepSeek", notion: "Notion", github: "GitHub", perplexity: "Perplexity", genel: TR ? "Uygulama" : "App" };
  const LOGODOSYA = { chatgpt: "openai", gemini: "googlegemini" };

  function logo(ad, boyut, renk) {
    const svg = LOGO()[LOGODOSYA[ad] || ad];
    if (!svg) return `<span class="logo-yok" style="width:${boyut}px;height:${boyut}px"></span>`;
    const r = renk || RENK[ad] || "#111111"; // currentColor may be invisible on white
    return svg.replace("<svg", `<svg width="${boyut}" height="${boyut}" fill="${r}" style="color:${r};display:block"`);
  }

  // SVG path at the real size of the box (no stretching, so pathLength stays correct). Give the box width/height in CSS.
  function yol(el, f, kalin) {
    const w = el.offsetWidth || 200, h = el.offsetHeight || 100, r = (v) => v.toFixed(1);
    return `<svg viewBox="0 0 ${w} ${h}" class="el" data-layout-ignore><path pathLength="100" d="${f((v) => r(v * w / 100), (v) => r(v * h / 100))}"
      fill="none" stroke="${el.dataset.renk || "var(--vurgu)"}" stroke-width="${el.dataset.kalin || kalin}" stroke-linecap="round"/></svg>`;
  }

  const yap = {
    logo: (el) => logo(el.dataset.logo, +(el.dataset.boyut || 64), el.dataset.renk),
    pencere: (el) => {
      const u = el.dataset.uygulama || "genel";
      return `<div class="pn"><div class="pn-ust"><i></i><i></i><i></i>
        <span class="pn-ad">${u === "genel" ? "" : logo(u, 30)}<b>${el.dataset.baslik || AD[u] || ""}</b></span></div>
        <div class="pn-govde">${el.innerHTML}</div>${el.dataset.etiket === "yok" ? "" : `<span class="skec" data-layout-ignore>${TR ? "ÖRNEK" : "EXAMPLE"}</span>`}</div>`;
    },
    anahtar: (el) => `<div class="an ${el.dataset.durum === "acik" ? "acik" : ""}"><div class="an-yuvar"></div></div>
      ${el.dataset.ad ? `<span class="an-ad">${el.dataset.ad}</span>` : ""}`,
    dosya: (el) => {
      const tur = (el.dataset.ad || "").split(".").pop();
      const renk = { pdf: "#E5484D", md: "#6E56CF", py: "#3B82F6", json: "#F5A524", mp4: "#12A594", txt: "#8B8D98" }[tur] || "#8B8D98";
      return `<svg viewBox="0 0 80 100" class="ds" data-layout-ignore><path d="M6 4h48l20 20v72H6z" fill="#fff" stroke="#1d1d1f" stroke-width="3"/>
        <path d="M54 4v20h20" fill="#eee" stroke="#1d1d1f" stroke-width="3"/><rect x="14" y="62" width="52" height="20" rx="4" fill="${renk}"/>
        <text x="40" y="77" text-anchor="middle" font-size="13" font-weight="700" fill="#fff" font-family="Inter">${tur.toUpperCase()}</text></svg>
        <span class="ds-ad">${el.dataset.ad || ""}</span>`;
    },
    klasor: (el) => `<svg viewBox="0 0 120 90" class="kl"><path d="M4 14h40l10 10h62v62H4z" fill="#F5C451" stroke="#1d1d1f" stroke-width="3"/>
      <path class="kl-kapak" d="M4 32h112v54H4z" fill="#FFD66B" stroke="#1d1d1f" stroke-width="3"/></svg><span class="ds-ad">${el.dataset.ad || ""}</span>`,
    imlec: () => `<svg viewBox="0 0 32 40" class="im"><path d="M3 2v30l8-7 5 12 6-3-5-11h11z" fill="#111" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/></svg>`,
    sayac: (el) => `<span class="sy">${el.dataset.bas || "0"}</span>${el.dataset.birim ? `<small>${el.dataset.birim}</small>` : ""}`,
    saat: () => `<svg viewBox="0 0 100 100" class="st"><circle cx="50" cy="50" r="44" fill="#fff" stroke="#1d1d1f" stroke-width="5"/>
      <circle class="st-dolu" cx="50" cy="50" r="22" fill="none" stroke="var(--vurgu)" stroke-width="44" pathLength="100"
      stroke-dasharray="0 100" transform="rotate(-90 50 50)"/><line class="st-ibre" x1="50" y1="50" x2="50" y2="14" stroke="#1d1d1f" stroke-width="5" stroke-linecap="round"/></svg>`,
    damga: (el) => `<div class="dm">${el.dataset.metin || (TR ? "TAMAM" : "DONE")}</div>`,
    ibre: (el) => `<svg viewBox="0 0 200 120" class="ib"><path d="M20 100a80 80 0 0 1 160 0" fill="none" stroke="#e6e6e6" stroke-width="18"/>
      <path d="M20 100a80 80 0 0 1 160 0" fill="none" stroke="url(#ibg)" stroke-width="18" pathLength="100" class="ib-yay" stroke-dasharray="0 100"/>
      <defs><linearGradient id="ibg"><stop offset="0" stop-color="var(--kotu)"/><stop offset="1" stop-color="var(--iyi)"/></linearGradient></defs>
      <line class="ib-ibre" x1="100" y1="100" x2="100" y2="34" stroke="#1d1d1f" stroke-width="6" stroke-linecap="round" style="transform-origin:100px 100px;transform-box:view-box"/>
      <circle cx="100" cy="100" r="9" fill="#1d1d1f"/></svg><span class="ib-ad">${el.dataset.ad || (TR ? "ZAYIF" : "WEAK")}</span>`,
    telefon: (el) => `<div class="tf"><div class="tf-ekran">${el.innerHTML}</div><div class="tf-centik"></div></div>`,
    laptop: (el) => `<div class="lp"><div class="lp-kapak"><div class="lp-ekran">${el.innerHTML}</div></div><div class="lp-govde"></div></div>`,
    kilit: () => `<svg viewBox="0 0 80 100" class="kt"><path class="kt-halka" d="M20 46V30a20 20 0 0 1 40 0v16" fill="none" stroke="#1d1d1f" stroke-width="8"/>
      <rect x="8" y="44" width="64" height="50" rx="8" fill="var(--vurgu)" stroke="#1d1d1f" stroke-width="4"/></svg>`,
    // team map (backbone of horizontal videos): 4 model nodes + arrows between them. data-dugum="chatgpt,claude,gemini,deepseek"
    ekip: (el) => {
      const d = (el.dataset.dugum || "chatgpt,claude,gemini,deepseek").split(",");
      const yer = { chatgpt: [22, 26], claude: [78, 26], gemini: [22, 76], deepseek: [78, 76] };
      const ok = (a, b) => { const [x1, y1] = yer[a], [x2, y2] = yer[b];
        return `<line class="ek-ok" data-ok="${a}-${b}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" pathLength="100"/>`; };
      const oklar = [["claude","gemini"],["chatgpt","gemini"],["claude","chatgpt"],["claude","deepseek"],["chatgpt","deepseek"],["gemini","deepseek"]]
        .filter(([a, b]) => d.includes(a) && d.includes(b)).map(([a, b]) => ok(a, b)).join("");
      return `<svg class="ek-cizgi" viewBox="0 0 100 100" preserveAspectRatio="none">${oklar}</svg>` + d.map((u) =>
        `<div class="ek-dugum" data-dugum="${u}" style="left:${yer[u][0]}%;top:${yer[u][1]}%"><div class="ek-daire">${logo(u, 84)}</div><b>${AD[u]}</b><span class="ek-rol"></span></div>`).join("");
    },
    // waveform: data-zarf="0.1,0.4,..." (0..1), ideally the envelope of the real recording.
    dalga: (el) => {
      const z = (el.dataset.zarf || "").split(",").filter(Boolean).map(Number);
      const n = z.length || 80, r = rng(+(el.dataset.tohum || 3));
      const v = z.length ? z : Array.from({ length: n }, () => 0.15 + r() * 0.85);
      return `<div class="dl">${v.map((a) => `<i style="height:${Math.max(4, a * 100)}%"></i>`).join("")}</div>`;
    },
    // helmet: holds a logo (plain if data-logo is empty)
    baret: (el) => `<svg viewBox="0 0 120 80" class="br"><path d="M10 62a50 46 0 0 1 100 0z" fill="${el.dataset.renk || "#FFC83D"}" stroke="#1d1d1f" stroke-width="4"/>
      <rect x="2" y="60" width="116" height="14" rx="7" fill="${el.dataset.renk || "#FFC83D"}" stroke="#1d1d1f" stroke-width="4"/><path d="M60 16v40" stroke="#1d1d1f" stroke-width="4" opacity=".35"/></svg>
      <div class="br-logo">${el.dataset.logo ? logo(el.dataset.logo, 46) : ""}</div>${el.dataset.ad ? `<span class="br-ad">${el.dataset.ad}</span>` : ""}`,
    // hand-drawn ellipse around its box; A.elips draws it and fades it out when the point is resolved
    elips: (el) => yol(el, (x, y) => `M${x(18)} ${y(14)}C${x(42)} ${y(0)} ${x(84)} ${y(4)} ${x(95)} ${y(34)}C${x(104)} ${y(62)} ${x(80)} ${y(90)} ${x(49)} ${y(93)}C${x(20)} ${y(96)} ${x(2)} ${y(78)} ${x(3)} ${y(50)}C${x(4)} ${y(24)} ${x(26)} ${y(7)} ${x(59)} ${y(8)}`, 9),
    // link A->B: curves from the top left to the bottom right of the box (data-yon="yatay|dikey"); drawn by A.bag
    bag: (el) => yol(el, (x, y) => el.dataset.yon === "dikey" ? `M${x(50)} ${y(0)}L${x(50)} ${y(100)}` : `M${x(0)} ${y(0)}C${x(50)} ${y(0)} ${x(50)} ${y(100)} ${x(100)} ${y(100)}`, 7),
    // send button: arrow -> green tick (when A.komut clicks it)
    gonder: () => `<div class="gd"><svg viewBox="0 0 40 40" class="gd-ok"><path d="M20 32V9M10 19 20 9l10 10" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>
      <svg viewBox="0 0 40 40" class="gd-tik"><path d="M9 21l8 8 15-17" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`,
    // documentary photo: data-src="assets/kare_foto_<name>.jpg", data-konum (object-position), data-kaynak="yok" = no source line (only for a small repeat).
    // The source line comes from gorsel_kaynak.json (kur.py -> window.KAYNAK). May contain isaret.
    foto: (el) => { const ad = (el.dataset.src || "").split("/").pop().replace(/^kare_/, ""), k = (window.KAYNAK || {})[ad];
      return `<div class="ft"><img src="${el.dataset.src}" alt="" style="object-position:${el.dataset.konum || "50% 50%"}"/>${el.innerHTML}</div>${
        el.dataset.kaynak === "yok" ? "" : `<span class="ft-kaynak">${k || (TR ? "KAYNAK EKSİK" : "SOURCE MISSING")}</span>`}`; },
    // dot + line + short name on a photo (left/top = the place shown, data-yon="sag|sol")
    isaret: (el) => `<div class="is ${el.dataset.yon === "sol" ? "is-sol" : ""}"><i class="is-nokta"></i><i class="is-cizgi"></i><b class="is-ad">${el.dataset.ad || ""}</b></div>`,
    jeton: () => `<svg viewBox="0 0 60 60" class="jt"><circle cx="30" cy="30" r="26" fill="#F5C451" stroke="#1d1d1f" stroke-width="4"/><circle cx="30" cy="30" r="16" fill="none" stroke="#1d1d1f" stroke-width="3" opacity=".4"/></svg>`,
    izgara: (el) => {
      const n = +(el.dataset.n || 100), s = +(el.dataset.sutun || 10);
      return `<div class="iz" style="grid-template-columns:repeat(${s},1fr)">${'<i></i>'.repeat(n)}</div>`;
    },
  };

  const P = {
    yap,
    kur(root) {
      root = q(root);
      let el; // from outside in: a container prop (laptop/phone/window) rewrites its content, then the inner prop is built
      while ((el = root.querySelector("[data-prop]:not([data-kuruldu])"))) {
        const f = yap[el.dataset.prop];
        if (!f) throw new Error("unknown prop: " + el.dataset.prop);
        el.innerHTML = f(el);
        el.classList.add("prop-" + el.dataset.prop);
        el.dataset.kuruldu = "1";
        if (el.dataset.prop === "anahtar" && el.dataset.durum === "acik") gsap.set(el.querySelector(".an-yuvar"), { x: 56 });
      }
    },
    logo,
  };

  // --- seeded random (mulberry32) ---
  function rng(seed) {
    let a = seed >>> 0;
    return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }

  // box of the element inside its container, without transforms or preview scale
  function konum(el, kap) {
    el = q(el); kap = q(kap); let x = 0, y = 0;
    if (!(el instanceof HTMLElement)) { // SVG has no offset size: read the box at load time
      const a = el.getBoundingClientRect(), b = kap.getBoundingClientRect(), z = kap.offsetWidth / b.width || 1;
      x = (a.left - b.left) * z; y = (a.top - b.top) * z;
      return { x, y, w: a.width * z, h: a.height * z, cx: x + a.width * z / 2, cy: y + a.height * z / 2 };
    }
    for (let e = el; e && e !== kap; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; }
    return { x, y, w: el.offsetWidth, h: el.offsetHeight, cx: x + el.offsetWidth / 2, cy: y + el.offsetHeight / 2 };
  }

  const YON = { alt: { y: 80 }, ust: { y: -80 }, sol: { x: -120 }, sag: { x: 120 }, olcek: { scale: 0.6 }, yerinde: {} };
  const A = {
    rng, konum,
    // --- continuity: the object is carried into the next state/scene (fixed camera) ---
    iris(tl, el, t, o = {}) { // a window opens out of the clicked icon; o.ikon = source element, o.kapan = shrinks back into it
      el = q(el); const kap = q(o.kap || el.closest(".dunya")), k = konum(el, kap), i = konum(o.ikon, kap);
      const x = i.cx - k.x, y = i.cy - k.y, R = Math.ceil(Math.hypot(Math.max(x, k.w - x), Math.max(y, k.h - y))) + 90; // +90: do not cut off the shadow
      const c = (r) => `circle(${r}px at ${x}px ${y}px)`, d = o.d || 0.55;
      if (o.kapan) { tl.fromTo(el, { clipPath: c(R) }, { clipPath: c(0), duration: d * 0.8, ease: "power3.inOut" }, t); return t + d * 0.8; }
      gsap.set(el, { clipPath: c(0) });
      tl.fromTo(el, { clipPath: c(0) }, { clipPath: c(R), duration: d, ease: "power2.inOut" }, t); return t + d;
    },
    tasi(tl, el, t, hedef, o = {}) { // moves an element to the place and size of the target (icon -> title, document -> window)
      el = q(el); const kap = q(o.kap || el.closest(".dunya")), a = konum(el, kap), b = konum(hedef, kap), d = o.d || 0.55;
      tl.to(el, { x: b.cx - a.cx, y: b.cy - a.cy, scale: o.olcek || b.w / a.w, rotation: 0, duration: d, ease: o.ease || "power3.inOut" }, t); return t + d;
    },
    // --- command -> click -> live result (on the same card) ---
    git(tl, imlec, t, hedef, o = {}) { // the cursor moves to the centre of the target
      imlec = q(imlec); const kap = q(o.kap || imlec.closest(".dunya")), a = konum(imlec, kap), b = konum(hedef, kap), d = o.d || 0.5;
      tl.to(imlec, { x: b.cx - a.x - 6 + (o.dx || 0), y: b.cy - a.y - 4 + (o.dy || 0), duration: d, ease: "power2.inOut" }, t); return t + d;
    },
    komut(tl, o) { // {t, metin, giris, gonder, imlec, sonuc, hiz, tikT}: typed, clicked, result opens. tikT = time of the cue word
      const tY = A.yaz(tl, o.giris, o.t, o.metin, { hiz: o.hiz || 24 }), tT = Math.max(o.tikT || 0, tY + 0.1);
      const g = q(o.gonder).querySelector(".gd");
      A.git(tl, o.imlec, Math.max(o.t, tT - 0.5), o.gonder, { d: Math.min(0.5, tT - o.t) });
      A.tik(tl, o.imlec, o.gonder, tT);
      tl.to(g, { backgroundColor: "var(--iyi)", duration: 0.15 }, tT + 0.1);
      tl.to(g.querySelector(".gd-ok"), { opacity: 0, y: -20, duration: 0.12 }, tT + 0.1);
      tl.fromTo(g.querySelector(".gd-tik"), { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2)" }, tT + 0.18);
      if (o.sonuc) A.gir(tl, o.sonuc, tT + 0.2, { yon: "alt", d: 0.45 });
      return tT;
    },
    // --- hand-drawn emphasis and link ---
    elips(tl, el, t, o = {}) { // drawn within 0.5 s on the cue word; o.son = when it fades out
      A.ciz(tl, q(el).querySelector("path"), t, { d: o.d || 0.42, ease: "power1.inOut" });
      if (o.son) tl.to(q(el), { opacity: 0, duration: 0.25, ease: "power2.in" }, o.son);
    },
    fotoAc(tl, el, t, o = {}) { // the photo arrives as if dropped on a table; no zoom inside the picture
      tl.fromTo(q(el), { y: 60, rotation: o.don === undefined ? -2.5 : o.don, scale: 1.06, opacity: 0 }, { y: 0, rotation: o.son || 0, scale: 1, opacity: 1, duration: o.d || 0.6, ease: "expo.out" }, t);
    },
    isaret(tl, el, t, o = {}) { // shows the name of a part on the word that names it; o.son = fades out
      el = q(el); const sol = !!el.querySelector(".is-sol");
      tl.fromTo(el.querySelector(".is-nokta"), { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(2.5)" }, t);
      tl.fromTo(el.querySelector(".is-cizgi"), { scaleX: 0 }, { scaleX: 1, transformOrigin: sol ? "100% 50%" : "0% 50%", duration: 0.25, ease: "power2.out" }, t + 0.12);
      tl.fromTo(el.querySelector(".is-ad"), { opacity: 0, x: sol ? 14 : -14 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }, t + 0.28);
      if (o.son) tl.to(el, { opacity: 0, duration: 0.2 }, o.son);
    },
    bag(tl, el, t, o = {}) { A.elips(tl, el, t, { d: 0.45, ...o }); },
    // --- physics (Matter.js): calculated once at load, frames are read by time -> every render is the same ---
    fizik(tl, kap, t, ogeler, o = {}) {
      /* ogeler: selector or array; direct children of kap, with fixed width/height in CSS, placed near their FINAL positions.
       * o: d (s), dusus (px, starting height), aralik (s, released one after another) or birak [s, ...], don (rad), sek 0..1 (bounce), yercekimi (gravity, 3; d must be long enough to settle), tohum (seed), daire (circle; data-daire="1" for one element),
       *    zemin (floor y px; default bottom of kap), engel [selector] (fixed obstacles), ac (s: the floor opens), kalan [selector] (stays fixed in the air),
       *    ilkYerinde (true: starts in place, does not fall; for pouring out or taking over) */
      const M = window.Matter; if (!M) throw new Error("matter.min.js not loaded (run indir.py, then kur.py)");
      kap = q(kap); const els = typeof ogeler === "string" ? [...kap.querySelectorAll(ogeler)] : ogeler.map((e) => q(e));
      const W = kap.offsetWidth, H = kap.offsetHeight, HZ = 120, N = Math.round((o.d || 2) * 60), r = rng(o.tohum || 5);
      const kalan = (o.kalan || []).map((e) => q(e)), sabit = (x, y, w, h) => M.Bodies.rectangle(x, y, w, h, { isStatic: true, friction: 0.6 });
      const mot = M.Engine.create({ positionIterations: 10, velocityIterations: 8 }); mot.gravity.y = o.yercekimi || 3;
      const zy = o.zemin || H, zemin = sabit(W / 2, zy + 60, W * 3, 120);
      M.Composite.add(mot.world, [zemin, sabit(-60, H / 2, 120, H * 6), sabit(W + 60, H / 2, 120, H * 6)]);
      (o.engel || []).forEach((e) => { const k = konum(e, kap); M.Composite.add(mot.world, sabit(k.cx, k.cy, k.w, k.h)); });
      const c = els.map((el, i) => {
        const k = konum(el, kap), bas = o.bas && o.bas[i]; // o.bas = final positions of the previous scene [{x,y,a}]
        const x = k.cx + (bas ? bas.x : 0), y = k.cy + (bas ? bas.y : o.ilkYerinde ? 0 : -(o.dusus || H + 200));
        const op = { restitution: o.sek === undefined ? 0.25 : o.sek, friction: 0.5, frictionAir: 0.008, density: 0.002,
          angle: bas ? bas.a : o.ilkYerinde ? 0 : (r() - 0.5) * (o.don === undefined ? 0.5 : o.don) };
        const g = o.daire || el.dataset.daire ? M.Bodies.circle(x, y, k.w / 2, op) : M.Bodies.rectangle(x, y, k.w, k.h, { ...op, chamfer: { radius: Math.min(10, k.h / 4) } });
        return { el, k, g, bas: Math.round((o.birak ? o.birak[i] : (o.aralik || 0) * i) * HZ), iz: [] };
      });
      for (let f = 0; f <= N; f++) {
        c.forEach((b) => b.iz.push([b.g.position.x - b.k.cx, b.g.position.y - b.k.cy, b.g.angle]));
        for (let s = 0; s < HZ / 60; s++) {
          const adim = f * (HZ / 60) + s;
          c.forEach((b) => { if (b.bas === adim) M.Composite.add(mot.world, b.g); });
          if (o.ac !== undefined && adim === Math.round(o.ac * HZ)) {
            M.Composite.remove(mot.world, zemin);
            c.forEach((b) => { if (kalan.includes(b.el)) M.Body.setStatic(b.g, true); else M.Sleeping.set(b.g, false); });
          }
          M.Engine.update(mot, 1000 / HZ);
        }
      }
      const son = c.map((b) => { const z = b.iz[N]; return { x: z[0], y: z[1], a: z[2] }; }); // value of o.bas for the next scene
      if (!tl) return son; // tl = null: only calculate the final positions, draw nothing
      const ciz = (v) => { const i = Math.min(N, Math.max(0, Math.floor(v))), j = Math.min(N, i + 1), p = v - i;
        c.forEach((b) => { const a = b.iz[i], z = b.iz[j];
          b.el.style.transform = `translate(${(a[0] + (z[0] - a[0]) * p).toFixed(2)}px,${(a[1] + (z[1] - a[1]) * p).toFixed(2)}px) rotate(${(a[2] + (z[2] - a[2]) * p).toFixed(4)}rad)`; }); };
      const st = { f: 0 }; ciz(0);
      tl.fromTo(st, { f: 0 }, { f: N, duration: N / 60, ease: "none", onUpdate: () => ciz(st.f) }, t);
      return son;
    },
    // entry: long-tailed ease, slight blur; the exit takes ~50% of the entry
    gir(tl, el, t, o = {}) {
      const d = o.d || 0.55, from = { opacity: 0, filter: "blur(10px)", ...(YON[o.yon || "alt"] || {}) };
      tl.fromTo(q(el), from, { opacity: 1, x: 0, y: 0, scale: 1, filter: "blur(0px)", duration: d, ease: o.ease || "expo.out" }, t);
    },
    cik(tl, el, t, o = {}) {
      const to = { opacity: 0, filter: "blur(8px)", duration: o.d || 0.25, ease: "power3.in", ...(YON[o.yon || "yerinde"] || {}) };
      tl.to(q(el), to, t);
    },
    yay(tl, el, t, o = {}) { // spring entry: scale bounces, opacity does not
      tl.fromTo(q(el), { scale: o.s || 0.3, opacity: 0 }, { scale: 1, duration: o.d || 0.7, ease: "elastic.out(1,0.6)" }, t);
      tl.to(q(el), { opacity: 1, duration: 0.15 }, t);
    },
    kelimeler(tl, el, t, o = {}) { // reveals text word by word out of a blur
      el = q(el);
      if (!el.dataset.bolundu) { el.innerHTML = el.textContent.trim().split(/\s+/).map((w) => `<span class="kw">${w}</span>`).join(" "); el.dataset.bolundu = 1; }
      tl.fromTo(el.querySelectorAll(".kw"), { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.13, stagger: o.aralik || 0.08 }, t);
    },
    yaz(tl, el, t, metin, o = {}) { // typewriter: a function of the timeline, correct when seeking backwards
      el = q(el); const hiz = o.hiz || 28, d = metin.length / hiz, st = { n: 0 };
      tl.fromTo(st, { n: 0 }, { n: metin.length, duration: d, ease: "none",
        onUpdate: () => { el.textContent = metin.slice(0, Math.round(st.n)); } }, t);
      return t + d;
    },
    imlec(tl, el, t, x, y, o = {}) { tl.to(q(el), { x, y, duration: o.d || 0.6, ease: "power2.inOut" }, t); return t + (o.d || 0.6); },
    tik(tl, el, hedef, t) { // click: the cursor presses, the target sinks in and comes back (no ring)
      tl.to(q(el), { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out" }, t);
      if (hedef) tl.to(q(hedef), { scale: 0.94, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.out" }, t + 0.02);
    },
    anahtar(tl, el, t, acik = true) {
      el = q(el); const tr = el.querySelector(".an"), yv = el.querySelector(".an-yuvar");
      tl.to(yv, { x: acik ? 56 : 0, duration: 0.28, ease: "back.out(2)" }, t);
      tl.to(tr, { backgroundColor: acik ? "var(--iyi)" : "#c9c9cf", duration: 0.2 }, t);
    },
    sayac(tl, el, t, a, b, o = {}) {
      el = q(el); const s = el.querySelector(".sy") || el, st = { v: a }, ond = o.ondalik || 0;
      const fmt = (v) => v.toLocaleString(DIL, { minimumFractionDigits: ond, maximumFractionDigits: ond });
      tl.fromTo(st, { v: a }, { v: b, duration: o.d || 1.2, ease: o.ease || "power2.out", onUpdate: () => { s.textContent = (o.on || "") + fmt(st.v) + (o.son || ""); } }, t);
    },
    saat(tl, el, t, oran, o = {}) {
      el = q(el); const d = o.d || 0.8;
      tl.to(el.querySelector(".st-dolu"), { strokeDasharray: `${oran * 100} 100`, duration: d, ease: "power2.inOut" }, t);
      tl.to(el.querySelector(".st-ibre"), { rotation: oran * 360, svgOrigin: "50 50", duration: d, ease: "power2.inOut" }, t);
    },
    damga(tl, el, t) {
      el = q(el);
      tl.fromTo(el, { scale: 2.4, rotation: -18, opacity: 0 }, { scale: 1, rotation: -8, opacity: 1, duration: 0.22, ease: "power4.in" }, t);
      tl.fromTo(el.parentElement, { x: 0 }, { x: 6, duration: 0.05, yoyo: true, repeat: 3, ease: "none" }, t + 0.22);
    },
    ibre(tl, el, t, deger, o = {}) { // deger 0..1; the caller changes the label (WEAK -> STRONG)
      el = q(el); const d = o.d || 0.9;
      tl.to(el.querySelector(".ib-ibre"), { rotation: -90 + 180 * deger, svgOrigin: "100 100", duration: d, ease: "elastic.out(1,0.7)" }, t);
      tl.to(el.querySelector(".ib-yay"), { strokeDasharray: `${deger * 100} 100`, duration: d * 0.8, ease: "power2.out" }, t);
    },
    laptopAc(tl, el, t, o = {}) { // the laptop arrives, the screen opens
      el = q(el); const kapak = el.querySelector(".lp-kapak");
      tl.fromTo(el, { y: 700, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "expo.out" }, t);
      tl.fromTo(kapak, { rotationX: -88 }, { rotationX: 0, transformOrigin: "50% 100%", duration: 0.55, ease: "back.out(1.3)" }, t + 0.35);
      tl.fromTo(el.querySelector(".lp-ekran"), { opacity: 0 }, { opacity: 1, duration: 0.2 }, t + 0.75);
      return t + 0.95;
    },
    kilit(tl, el, t, kapali = true) { tl.to(q(el).querySelector(".kt-halka"), { y: kapali ? 0 : -14, duration: 0.25, ease: "back.out(3)" }, t); },
    klasorAc(tl, el, t) { tl.to(q(el).querySelector(".kl-kapak"), { skewX: -12, scaleY: 0.8, transformOrigin: "50% 100%", duration: 0.25, ease: "power2.out" }, t); },
    izgara(tl, el, t, k, o = {}) { // colours the first k cells one by one
      const h = [...q(el).querySelectorAll("i")].slice(0, k);
      tl.to(h, { backgroundColor: o.renk || "var(--vurgu)", scale: 1, duration: 0.12, stagger: (o.d || 1) / Math.max(1, k) }, t);
    },
    hata(tl, el, t) { // mark of a failed attempt: red line + shake, stays
      el = q(el);
      const iz = document.createElement("div"); iz.className = "hata-iz"; el.appendChild(iz);
      tl.fromTo(iz, { scaleX: 0 }, { scaleX: 1, transformOrigin: "0 50%", duration: 0.25, ease: "power3.out" }, t);
      tl.fromTo(el, { x: 0 }, { x: -10, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }, t);
    },
    ciz(tl, path, t, o = {}) { // draws an SVG path (pathLength="100")
      tl.fromTo(q(path), { strokeDasharray: "100 120", strokeDashoffset: 110 }, { strokeDashoffset: 0, duration: o.d || 0.6, ease: o.ease || "power2.inOut", autoRound: false }, t);
    },
    polarite(tl, zemin, t, renk, o = {}) { tl.to(q(zemin), { backgroundColor: renk, duration: o.d || 0.4, ease: "power2.inOut" }, t); },
    whip(tl, el, t, o = {}) {
      const dx = o.dx || 1400;
      tl.fromTo(q(el), { x: dx, filter: "blur(18px)" }, { x: 0, filter: "blur(0px)", duration: 0.28, ease: "power4.out" }, t);
    },
    kamera(tl, el, t, d, o = {}) { // slow camera within a scene: apply to the wrapper, not to a title
      // The screen stays fixed. Zoom, drift and framing jumps are OFF by default;
      // only if the user asks for them in a scene, set o.hareket = true. The objects carry the movement.
      if (o.hareket !== true) return;
      el = q(el);
      tl.fromTo(el, { scale: o.s0 || 1, x: o.x0 || 0, y: o.y0 || 0, rotation: o.r0 || 0 },
        { scale: o.s1 || 1.06, x: o.x1 || 0, y: o.y1 || 0, rotation: o.r1 || 0, duration: d, ease: "power1.inOut" }, t);
      // floating camera: circular drift at ~40 px/s (xPercent/yPercent, no conflict with x/y).
      if (o.yuzer !== false) {
        const p = { v: 0 }, w = 2.1, f = o.faz || 0;
        tl.fromTo(p, { v: 0 }, { v: d, duration: d, ease: "none",
          onUpdate: () => gsap.set(el, { xPercent: 0.7 * Math.sin(p.v * w + f), yPercent: 1.2 * Math.cos(p.v * w + f) }) }, t);
      }
      // jump-cut zoom: o.kes = [s, ...] times within the scene, placed on cue words, alternates between 1.0 and 1.06.
      // Applied to .sahne (multiplied with the scale of the world, no conflict).
      if (o.kes && o.kes.length) {
        // The background tone changes at the same time (lighter on dark, darker on light).
        const s = el.closest(".sahne"), zm = s.querySelector(".zemin");
        const rgb = (getComputedStyle(zm).backgroundColor.match(/\d+/g) || [0, 0, 0]).map(Number);
        const ton = (rgb[0] + rgb[1] + rgb[2]) / 3 < 128 ? "brightness(2)" : "brightness(0.92)";
        let z = 1;
        o.kes.forEach((k, i) => { z = z === 1 ? 1.06 : 1; const f = z === 1 ? "brightness(1)" : ton;
          if (i === 0) { tl.fromTo(s, { scale: 1 }, { scale: z, duration: 0.01, ease: "none" }, k); tl.fromTo(zm, { filter: "brightness(1)" }, { filter: f, duration: 0.01, ease: "none" }, k); }
          else { tl.to(s, { scale: z, duration: 0.01, ease: "none" }, k); tl.to(zm, { filter: f, duration: 0.01, ease: "none" }, k); } });
      }
    },
    yumruk(tl, el, t, o = {}) { // punch-in on the cue word
      tl.fromTo(q(el), { scale: 1 }, { scale: o.s || 1.12, duration: 0.18, ease: "power3.out" }, t);
    },
    // team map: a node lights up (others dim), its role label appears
    ekipYak(tl, kap, u, t, o = {}) {
      kap = q(kap); const hepsi = kap.querySelectorAll(".ek-dugum"), b = [...hepsi].find((x) => x.dataset.dugum === u);
      if (o.digerleriSoluk !== false) tl.to([...hepsi].filter((x) => x !== b), { opacity: 0.32, duration: 0.3 }, t);
      tl.to(b, { opacity: 1, duration: 0.2 }, t);
      tl.fromTo(b.querySelector(".ek-daire"), { scale: 1 }, { scale: 1.18, duration: 0.35, ease: "back.out(2.5)" }, t);
      if (o.rol) { const r = b.querySelector(".ek-rol"); r.textContent = o.rol; tl.fromTo(r, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out" }, t + 0.15); }
    },
    ekipOk(tl, kap, a, b, t) {
      const l = [...q(kap).querySelectorAll(".ek-ok")].find((x) => x.dataset.ok === a + "-" + b || x.dataset.ok === b + "-" + a);
      tl.fromTo(l, { strokeDashoffset: 100, opacity: 1 }, { strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }, t);
      tl.to(l, { stroke: "var(--vurgu)", strokeWidth: 1.6, duration: 0.2 }, t + 0.4);
    },
    ekipNotr(tl, kap, t) { tl.to(q(kap).querySelectorAll(".ek-dugum"), { opacity: 1, duration: 0.3 }, t); tl.to(q(kap).querySelectorAll(".ek-daire"), { scale: 1, duration: 0.3 }, t); },
    dalgaAk(tl, el, t, d = 1, o = {}) { // bars appear from left to right
      tl.fromTo(q(el).querySelectorAll(".dl i"), { scaleY: 0 }, { scaleY: 1, transformOrigin: "50% 50%", duration: 0.18, stagger: d / 80, ease: "power2.out" }, t);
    },
    parcacik(tl, kap, t, d, o = {}) { // seeded particles; finite and tied to the time
      kap = q(kap); const r = rng(o.tohum || 7), n = o.n || 24;
      for (let i = 0; i < n; i++) {
        const p = document.createElement("i"); p.className = "pc"; kap.appendChild(p);
        const x0 = r() * kap.clientWidth, y0 = r() * kap.clientHeight;
        tl.fromTo(p, { x: x0, y: y0, opacity: 0 }, { x: x0 + (r() - 0.5) * 160, y: y0 - 80 - r() * 200, opacity: 0.0001, duration: d, ease: "none",
          keyframes: { opacity: [0, o.opak || 0.6, 0] } }, t + r() * 0.4);
      }
    },
  };
  window.P = P; window.A = A;
})();
