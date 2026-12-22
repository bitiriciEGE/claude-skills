# Default design language: realistic images + one line

Default for all videos except lesson videos (portrait and landscape); if the user wants another style, use the
[style guide](style-guide.md). The drawing style is **cable and wood**; a flat line with a flat fill looks like a standard AI video and is not used.
Write `dil.json` into the folder of every new job: `{"dil":"ses-izi","koyu":["ids of scenes with a full-screen image"]}`.
In landscape the same drawing area sits in the middle (`kur.py` sets it up) and coordinates stay the same; there are no subtitles, and 420 px remain at each side for labels and photos.

- **Realistic image first:** the first question in every scene is "could this have a real picture?" At least half of the time shows a realistic image, full screen, as a strip or as a slice.
  Order: real photo (`foto.py`) → if there is none or the scene is fictional, let Gemini make one (below). The same image in at most two scenes.
- **Line:** ideas, proportions and mechanisms that a photo cannot show are drawn with a single line. An object turns out of the previous shape or rises from the ground line (`M60 1180 H1020`).
- **A sound wave at most once**, and only when the words are about the sound or the recording itself. Not as an opening, transition, waiting or decoration on a photo (`SI.iz` is off by default):
  it is a cliché of AI videos. No scene of wave + bare logo; a logo sits on a real object or in the drawing.
- **Material in three dimensions:** the line is a round cable in front of a plastered wall (28 px, highlight, reflection, two layers of shadow);
  fills are real pieces of wood 18 px thick. Thickness, light and shadow come from the engine and are not drawn by hand; give thin parts `derin: 8`. Wood is only for what is being said right now.
  Light always comes from the upper left and shadows fall to the lower right; everything you add follows that. No flat fills, icons or tilted labels.
- **Colour set (`"renk"` in `dil.json`), one set per video:**

  | Name | Cable | Wood | Background | Text |
  |---|---|---|---|---|
  | `gece` (night, default) | orange | oak | dark petrol | cream |
  | `yesil` (green) | emerald | walnut | warm off-white | dark |
  | `mavi` (blue) | cobalt | birch | powder | dark |
  | `kirmizi` (red) | red | plywood | grey concrete | dark |

- **Claude chooses the set** by topic, without asking: technology, night and energy → `gece`;
  money, nature, calm narration → `yesil`; software, order, tutorials → `mavi`; warning, risk, error → `kirmizi`. Prefer a set that does not clash with the photos.
- **Text:** Bahnschrift; the colour comes from the set, never by hand. Text on wood: `class="si-yazi tahta"`. The textures are CC0 (`assets/doku/`) and need no attribution.
- **Logo:** `.si-logo.rozet` stands on a wooden disc in one colour taken from the set.
- **Cable rule:** at least 48 px between two parallel lines; closer lines stick together. Text on wood at least 44 px.
- **Subtitles:** left, directly below the drawing, without a box; white on a photo.
- **Sound:** only visible contact (brick, lid). No transition sound.
- **Recognition:** write or show what is inside a plain shape such as a jar or box; never leave it unlabelled.
- **Closing:** the object of the first scene returns and solves the problem.

## Having Gemini make an image

`delegate_task(agent_role="researcher", tier="agir", background=true)`; at most 2 images per call, all at once when the storyboard is final. In the prompt: the object and what it does, portrait 9:16,
documentary photo, natural light, real material with signs of use, 35–50 mm lens; main object in the upper 60%, calm lower part for the subtitles; no text, logo, face or watermark; no 3D render look.
If a logo is needed, ask for an empty surface and add the real vector logo later. Copy the file at once to `uretim/kareler/<name>.jpg` and add `{"<name>.jpg": {"tur": "yapay"}}` to `gorsel_kaynak.json`
(`yapay` = artificial); label it on screen as an AI image. Claude looks at every image: ask once more in case of a broken hand, invented text or wrong object. Never present it as a photo of a real brand, person or event.

## Code (`scripts/sablon/assets/sesizi.js`)

The drawing style is cable by default; `duz`, `hat` or `nakis` through `"cizim"` in `dil.json` only if the user asks. Root `<div class="si">`; drawing and labels inside `.si-dunya` (moved up 110 px), coordinates 1080x1920, ground line y=1180, objects x 120–900, y 400–1180.
`T0` is the start of the scene in the video; the wave uses it to match the real sound.

| Call | Does |
|---|---|
| `SI.cizgi(tl, "#svg", T0, sure, [{t, s, d}], [{t, son, s, d, kontur}], {y, g})` | `s`: SVG path or `"dalga"` (wave); the second list holds the fills and returns their elements (to move them) |
| in an event `f: (k) => path` instead of `s` | when the same object only moves (a crane lifts, a lid opens): `k` 0→1; a transformation would bend the body |
| `SI.iz(tl, "#svg", T0, sure)` | sound line over a photo; only when the sound is the topic |
| `SI.dilim(tl, "#foto", t, "sag/orta/alt", kal)` | opens a photo in slices; after a light background use `alt` (covers the subtitle band at once) |
| `SI.goster(tl, s, t, son)` · `SI.kutu(x,y,w,h)` · `SI.jeton(y)` | label, brick, token |
| `SI.S` | ready shapes: vinc (crane), kule (tower), basamak (step), araba (car), kavanoz (jar), istem (prompt), kopru (bridge), kitap (book) |

Write a new shape in one stroke: it starts with `M60 1180`, goes back over the same line if needed and ends with `H1020`. A complex shape is sampled with 520 points; leave out fine detail.

The gates are tuned for filled scenes: with a thin line, `senkron` and `tempo` can underrate a movement that is visible at the right moment. Do not change the threshold; confirm such a warning with frames and mention it in the report.
