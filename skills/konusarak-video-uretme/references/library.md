# Library of props and stylised interfaces

Which scene is built with which object. The order depends on the format profile; the props are in one file,
`scripts/sablon/assets/props.js`. Layout and safe zone: `format.md`. Names in code are Turkish; the tables give their meaning.

## Portrait (Reels/Shorts)

### P1: first choice in every video

| Prop | When | Basic states | Which spoken action it shows |
|---|---|---|---|
| Phone | Portrait interface, message, notification | awake / locked / notification arrives | "I got a notification", "I opened the app" |
| Single switch | One on/off decision, permission, preference | on / off / grey (cancelled) | "I cancelled it" (turns grey), "I switched it on" |
| File / folder | Moving, transferring, tidying | in the source card / moving / at the target | "I moved it", "I deleted it", "I archived it" |
| Cursor | Click, selection, focus | still / clicking / dragging | "I chose", "I clicked", "I dragged" |
| Card with clock | Duration, delay, waiting, progress | empty / filling ring / done | "it took three seconds", "time was up" |

### P2: supporting

| Prop | When | Basic states | Which spoken action it shows |
|---|---|---|---|
| Compact stylised Claude / ChatGPT / Gemini window | What a tool does | empty / typing the answer / output | "I asked the model", "it wrote the code" |
| Corner telemetry | Watching live progress or a number | start / rising / target | "the number went up" |
| Red error trace | A failed attempt | fresh / faded / solved | "the first attempt failed" |
| `WEAK` gauge | Weak result or below a threshold | low / at the threshold / on target | "it stayed weak" |

In portrait use a background polarity shock every 10–15 s and one live progress object; no plain progress bar.

## Landscape (YouTube)

### P1: first choice in every video

| Prop | When | Basic states | Which spoken action it shows |
|---|---|---|---|
| Section tower / map (backbone) | Return at the start of every section | active layer lit / next parts dimmed | "now step one", "in this section…" |
| Laptop and file tree | Real workflow, setup, repository | empty / folder opens / file selected | "I opened the folder" |
| 2–3 columns command–file–result | Input, step and result of an operation | before / processing / result | "I ran the command", "the file appeared" |
| Code / live preview pair | Mechanism and result in one frame | matching / updating / result | "I wrote this", "I saw it in the preview" |

### P2: supporting

| Prop | When | Basic states | Which spoken action it shows |
|---|---|---|---|
| Scaled grid | Number, measurement, comparison | empty / marked / full | "I measured", "it passed the threshold" |
| Cross-section layers | Mechanism, inner structure | closed / layer opens / labelled | "I looked inside" |
| Lock | Constraint, protected quality, final decision | open / locking / locked | "I locked it" |
| Stylised viewer question | Loop opened in the first 90 s | open / being answered / closed | "the question is…" |
| Tear-off calendar | Duration, date, delay | empty / torn off / marked day | "a week later" |
| Handwritten note | Emphasis of 1–3 words | being written / still | "don't forget this" |

Landscape: macro scene 8–15 s, micro event 3–5 s; no burned-in subtitles; labels and handwritten notes are on.

## Rules for stylised interfaces

- Show only the control being described: one toggle, 4 folders, 1 row. Nothing more.
- The label `EXAMPLE` (`ÖRNEK` with `--lang tr`) stays visible.
- A logo is a real vector file and is never drawn by a model. The model decides only place and size.
- Price or version claims get a dated footnote.
- No screenshots; an interface is always stylised.
- No characters, talking heads, neon, purple gradient, glassmorphism, shiny plastic 3D, emoji, stock laptop people, plain progress bar or box + text + bar alone; never the same template in two scenes in a row.

## In code (`scripts/sablon/assets/props.js`)

Placeholder: `<div id="s03-x" data-prop="<name>" ...>`; `P.kur(R)` fills it at the start of the scene (from outside in; props inside laptop,
phone and window are built too). Movement: `A.<action>(tl, selector, t, ...)`.

| `data-prop` | Attributes | Actions |
|---|---|---|
| `laptop` | content = screen | `A.laptopAc` (arrives, lid opens, screen lights up) |
| `telefon` (phone) | content = screen | `A.gir`, `A.yumruk` |
| `pencere` (window) | `data-uygulama` (claude, chatgpt, gemini, deepseek, notion, github, perplexity, genel), `data-baslik` (title), `data-etiket="yok"` (no label) | inside: `.balon.ben/.o` (bubble me/other), `.giris` (input); `A.yaz` |
| `logo` | `data-logo`, `data-boyut` (size), `data-renk` (colour) | `A.gir`, `A.yay` |
| `anahtar` (switch) | `data-durum="acik"` (on), `data-ad` (name) | `A.anahtar(tl, s, t, on)` |
| `dosya` / `klasor` (file / folder) | `data-ad` (the extension sets the colour) | `A.klasorAc`, drag with `tl.to` |
| `imlec` (cursor) | — | `A.imlec(x, y)`, `A.tik(cursor, target)` (no ring; the target sinks) |
| `sayac` (counter) | `data-bas` (start), `data-birim` (unit) | `A.sayac(a, b, {on, son, ondalik})`; without a source the window must carry the example label |
| `saat` (clock) | — | `A.saat(ratio)` |
| `damga` (stamp) | `data-metin` (text) | `A.damga` (pressed down + shake) |
| `ibre` (gauge) | `data-ad` | `A.ibre(0..1)`; only for a measured value |
| `kilit` / `izgara` (lock / grid) | `data-n`, `data-sutun` (columns) | `A.kilit`, `A.izgara(k)` |
| `foto` (photo) | `data-src="assets/kare_foto_<name>.jpg"`, `data-konum` (position), `data-kaynak="yok"` (only on a copy whose source is already on the same screen); left/top/width/height on the box | `A.fotoAc(tl, s, t, {don, son})`; the source line is written automatically |
| `isaret` (marker) | `data-ad`, `data-yon="sag/sol"`; inside `foto`, left/top in percent | `A.isaret(tl, s, t, {son})` |
| `.sim-etiket` | CSS class, text `SIMULATION` | — |
| `elips` / `bag` (ellipse / link) | `data-renk`, `data-kalin` (thickness); `bag`: `data-yon`; left/top/width/height in CSS | `A.elips(tl, s, t, {son})`, `A.bag(...)`; `son` = moment of the solution |
| `gonder` (send) | — (inside `.giris.satir`) | `A.komut(tl, {t, metin, giris, gonder, imlec, sonuc, tikT})` |

Linking scenes: `A.iris(tl, window, t, {ikon})` (opens out of the icon; `kapan: true` shrinks back), `A.tasi(tl, el, t, target)`
(to the place and size of the target), `A.git(tl, cursor, t, target)`, `A.konum(el, container)`. If the same window continues in the next scene, start it
with the same `left/top/width/height`; it shrinks only on purpose.

Physics: `A.fizik(tl, container, t, items, {d, dusus, birak, ac, bas, ...})`. Items are direct children of the container with fixed width and height;
`data-daire="1"` for a round one. `d` must be long enough to settle (a 900 px fall ≈ 1.1 s, a pile of 14 ≈ 3 s). `ac`: the floor opens and everything pours out.
It returns the final positions; the next scene makes the same call with `null` instead of `tl` and passes them as `bas:`, so the pile stays.
Physics writes the `transform` of the item: use a wrapper before you add another movement. If the container has `overflow: hidden`, the
check warning `escaped_container` is expected for falling parts (minor).

General: `A.gir/cik` (in/out: direction, blur), `A.yay` (spring), `A.kelimeler` (words), `A.yaz` (typewriter), `A.hata` (lasting red trace),
`A.ciz` (SVG path), `A.polarite` (background flood), `A.whip`, `A.kamera` (OFF by default; only with `hareket: true` if the user wants it),
`A.yumruk` (punch-in), `A.parcacik` (seeded, finite particles), `A.rng`. Real logos: simple-icons (CC0) in the repository and
@lobehub/icons (MIT) downloaded by `scripts/indir.py`; sources in `assets/logolar/KAYNAK.txt`. Add a new logo as `assets/logolar/<name>.svg`.

## Mechanical objects (`scripts/sablon/assets/mekanik.js`)

11 small mechanisms of cable and wood; each shows one physical event and stops. They load automatically with the `ses-izi` language. Which one for which words, and the `ayar` fields:
[on-camera layer, Object table](../../ekip-video-edit/references/on-camera-layer.md). The same objects are used in videos with the user on camera.

```js
// in the scene: <div id="s04-mek" style="position:absolute;left:240px;top:460px;width:600px;height:600px"></div>  (inside .si)
MEK.kur(tl, "#s04-mek", "terazi", t, { sol: "Style", sag: "Meaning", agir: "sag", sure: 1.4 });
```

- `t` is the time of the key word inside the scene. The container is at least 300 px so that the text is readable. One mechanism per scene, the same one at most twice per video.
- New mechanism: add `name: (ayar, {tah, yazi, levha}) => (p) => svg` to the `M` object; the drawing depends only on `p` (0..1), without randomness; add a row to the table and look at frames in two colour sets.

## Props first made for landscape

| Prop / action | When | Basic states | Which spoken action it shows |
|---|---|---|---|
| `ekip` + `A.ekipYak/ekipOk/ekipNotr` | Team of models, roles; backbone in landscape | node lights up (others go dark), role label, arrow is drawn | "I assigned Gemini" |
| `dalga` (`data-zarf` = envelope of the real recording) + `A.dalgaAk` | Sound, recording, cut; self-referential proof with a real envelope | drawn / cut range in red / shortens | "it removed the gaps" |
| `baret` (`data-logo`, `data-ad`) | Division of labour (architect, engineer, worker); a fixed role sign, not a character | comes down / logo badge appears | "ChatGPT is the architect" |
| `jeton` (token) | Cost, fees, token use (no number, labelled as example) | pile grows / pours / payment | "you pay more" |

## Growing the library

- Every new prop goes into `scripts/sablon/assets/props.js` and into the matching list here, with name, use, states and the action it shows.
- If a prop would repeat in the same template in two scenes in a row, make a variant or a new prop.
- Write the choice and its reason into the shot card; unused props may stay in the list.
- Do not use template strings (`${...}`) inside `querySelector`; they break the HyperFrames bundler. Do not start with `transform: scale(0)` in CSS; start with `fromTo` (lint error).
