---
name: ders-video-uretici
description: Produces narrated Manim lesson videos from course PDFs (lecture and exercise slides, script, handwritten notes) in the style of a teacher drawing on an empty board, with strong animation and 3D visuals and a Gemini TTS voice. Leaves only MP4 files at the end. Use for "make a lesson video", "turn this lecture into a video".
---

# Lesson video producer (Manim + Google Cloud TTS)

Goal: narrated lesson videos from the PDFs in a course folder (slides, script, handwritten notes, exercises and solutions).
The narration is in the language the user wants, and the technical terms of the course language are kept. The video is **not a presentation that reads slides**:
it is a lesson in which a teacher talks, draws, thinks and solves on an empty board. The PDF is only the source of content; the main material on screen
is live drawing, animation, graphs and 3D models.

**Language of the engine.** The engine was built for Turkish narration with German technical terms: number and unit reading (`sayilari_oku`), the pronunciation
dictionary (`SOYLENIS`) and `test_okunus.py` are Turkish. For another narration language set `DERS_DIL` (for example `en-US`); the engine then skips the Turkish rules and
sends your text to the voice as it is, so write difficult numbers and units in words. Function names are Turkish; the most important ones are explained below.

## Folders

`<AI_HUB>` is the `AI_HUB` environment variable or `~/ai-hub`.
- Engine: the `motor/` folder of this skill (`VL_cekirdek.py`, `folien_hazirla.py`, `ekip_akisi.py`, `test_okunus.py`)
- Job folder: `<AI_HUB>/jobs/YYYY-MM_<Course>_<Topic>-video/` (`input/`, `work/`, `out/`)
- Finished videos: `<AI_HUB>/videos/<Course>/` (or where the user says)
- Course material: only read. Nothing is written, changed or uploaded there.

Requirements: Python 3.11+, Manim Community, a LaTeX installation, ffmpeg, PyMuPDF, a Google Cloud project with Text-to-Speech enabled and `gcloud` (the user signs in).

## 0) Engine: use what exists, do not write a new one

- `VL_cekirdek.py`: voice (Gemini 2.5 Pro TTS, Charon + pronunciation dictionary + number reading, gcloud ADC), loader for vector slide cards,
  scene base `VLSahnesi` (anlat = narrate / birim = unit / kutu = box / kt = box at a position / kart_goster = show card / tahta = board / Hemen = immediately), circuit helpers
  (tel = wire, dugum = node, kaynak = source, bobin = inductor, diyot = diode, anahtar = switch, direnc = resistor, kondansator = capacitor, akim_noktalari = current dots, isaretle = highlight),
  graph helpers (eksen = axes, xisaret, yisaret = ticks, bos, dolu = open/filled dot, darbe = pulse, cizgi = line, kutu_at) and `tr_sayi()` (number with a decimal comma).
- `folien_hazirla.py`: extracts PDF pages as vector SVG + photo PNG + meta.json.

Rules:
1. Never copy the engine into a course or job folder; there is one copy.
2. Fix engine bugs in the engine file. Before you change it, make a backup copy, and afterwards run the tests.
3. **Check at the start of every job:** `python VL_cekirdek.py test` (pronunciation tests; all must pass). With a new pronunciation rule, add a line with the expected output to `test_okunus.py`.
4. Move helper scenes that are useful in general (3D lattice, random walk, band diagram) into the engine.

Lesson scripts import the engine like this:
```python
import os, sys
from pathlib import Path
MOTOR = Path(os.environ.get("DERS_MOTOR_YOLU") or Path.home() / ".claude/skills/ders-video-uretici/motor")
sys.path.insert(0, str(MOTOR))
from VL_cekirdek import *
```

## 1) Start

- Clarify the scope: which chapters or exercises, how many videos. Do not cut content to make a video shorter.
- **Limit: one video (part) is at most 15 minutes.** Split a longer topic at sensible points into `Teil1`, `Teil2`, … (parts), each delivered as its own MP4.
  Plan the split while writing the script: measure the silent render (`DERS_SESSIZ=1`), compare it with the real length of the first part with voice, and note the ratio.
  Split if the silent length exceeds ~14 minutes (840 s). Every part starts with a short bridge ("in the previous part…") and ends with "in the next part…".
- The output is only video; do not make a PDF unless the user asks.
- Job folder: `input/` (COPIED source PDFs), `work/` (`ders_videosu.py`, `folien/`, `ses_onbellek/`, `media/`), `out/` (MP4s).
- If you have no access to the course folder, ask the user to add it.

## 2) Slide assets

`python folien_hazirla.py <job>/work/folien "V1A=<pdf>" "S1=<script.pdf>:fig" "EK1=<notes.pdf>:full"`
- Slides: a coloured title and the footer are cropped; card name `<key>_<page:03d>`. Set the title colour of your slides with `FOLIEN_TITEL_RGB` (hex) and extra footer words with `FOLIEN_FUSSZEILE`.
- Script: `:fig` → the figure above each "Bild x.y" caption; check the automatic crop by eye.
- Handwritten notes: `:full` (whole page).
- Cards are only for **reference** (section 5.5): shown briefly to show the original of a figure. Never keep a card on screen all the time.

## 3) Read the sources completely

- All text with `pdftotext -layout`; for slides also look at contact sheets of 6×4 thumbnails.
- Include chapters of the script that are missing from the slides.
- Note errors in the source (formula, number, figure number) and verify them by your own calculation.

## 3.5) FIRST the teaching content, THEN the video (required)

Do NOT be a teacher who reads slides. Before the script, write `work/teaching_content.md`; the narration comes from this file, not from the slide text. No approval is needed: go on to the video when it is done.

- Interpret the PDF: for every slide answer "why is this here, what does it continue, what does it prepare?" Never read a slide sentence aloud; explain it in your own words, as to someone who knows nothing.
- Level: start at school level and rise to engineering level. For every concept say where it comes from and why we do it.
- If a derivative or integral only DERIVES a formula, do not teach the mathematics separately; focus on the result and its meaning. In solutions explain the mathematical steps from school level.
- Add prior knowledge that is missing on the slides (vector product, right-hand rule, phasors) and mark it "Prior knowledge".
- Order for every topic: a question or everyday example → why it is needed → intuition (analogy, drawing) → where the formula comes from → worked example (section 3.7) → common mistakes → short summary.
- Terms of the course language: always say and write them, with a translation in brackets where needed, because the exam uses them. Explain typical task wording too ("Berechnen Sie…", "Skizzieren Sie…").
- Drawings (field lines, circuit, graph, phasor diagram) grow step by step, as a teacher draws them, and each line is explained when it is added. For graphs: first axes and units, then characteristic points, then the curve.
- **Visual plan required:** write a `Visual:` line for every unit: which drawing, animation, graph or 3D model appears when and with which sentence. If the visual is only "card + box", think the unit over again.

## 3.6) Style of narration: a teacher at the board

1. **Speak while you write.** Every `anlat()` sentence says what appears at that moment: "First I draw the source…", "Let's call this current I and choose its direction like this…". No drawing without speech and no long speech without drawing.
2. **Question first, then the answer.** "Why is that?", "What does the current do here?" At least one question per unit, answered one or two sentences later.
3. **Bridges.** Open a new topic from something already known: "Remember the diode…".
4. **Analogy and story.** An everyday comparison or a short historical note for every main concept, shown as an animation (water tank for voltage, a full classroom for a filled band).
5. **Simple extreme case first.** The ideal case first, then "now let's make it more realistic".
6. **Short check questions.** "Is it small? It is, so we are safe." Filler words at most once or twice per unit.
7. **A rule with intuition.** Next to the formal rule one sentence with the intuitive "why".
8. **Interpret the result.** After every result: "what does this number tell us?"
9. **Name typical mistakes.** Do not make mistakes, but say "a common mistake here is the sign".
10. **Closing and bridge.** Short summary + "in the next video…".

Tone, as an example: "Let's look at this node. How many currents flow in, how many flow out? First I mark the ones flowing in, in blue…
We don't know the direction of this current, do we? No problem: we choose one, and if the result is negative, it flows the other way."

## 3.7) Solutions step by step (exercises, examples)

A solution does not show a finished answer; it is **built again on an empty board together with the student**:
1. **Stage the question:** draw the circuit or system from zero (the card is visible for only 2–3 s). Label the given values in colour and mark what is asked with a question mark.
2. **Plan aloud:** "What is asked? What do we know? Which tool helps, and why not the other one?" First list the steps of the method.
3. **One step, one change on screen:** highlight the changed place with `isaretle()` or colour; the previous step fades.
4. **Write the equation while speaking:** term by term with `Write`, and say where each term comes from. When simplifying use `TransformMatchingTex`; box the result.
5. **Check in between:** unit and order of magnitude after every intermediate result.
6. **Verify in the drawing:** write the value back into it; where possible vary a parameter with ValueTracker and show how the result reacts.
7. **Plausibility check + common mistake:** a rough check by another route (extreme case, energy, limit), then the typical mistake.
8. **Generalise:** a recipe of 2–3 points for this type of question (`sinav` box).
Numbers are calculated in Python and inserted by f-string; no number is typed by hand.

## 4) Content rules

- Do not skip any subheading, data, figure or hint of the source; but it is rebuilt on the board, not shown as a slide.
- Order: physical intuition and law → formula → calculation with numbers and units → plausibility check.
- If the source has no numerical example, add your own and label it "Our own example, not in the source".
- If your calculation differs from the official source, say so in a `dikkat` box and show which one is right and why.
- At the end of a series: collection of formulas, common mistakes, exam tips, list of errors in the source, and any quiz questions with answers.
- Coloured boxes: konu (topic), formel, cozum (solution), ornek (example), kontrol (check), dikkat (warning), terim (term), soru (question), ozet (summary), hata (mistake), sinav (exam). For results and summaries; at most 2 per screen.
- The narration must be speakable: write formulas in words ("U a equals D times U e").
  In Turkish you may write numbers as digits; the engine reads them correctly (section 7.5).

## 5) Writing the script (API of VLSahnesi)

- `self.birim("<card>", "title", "subtitle", ("narration", ("formel", "$...$", "text")), ...)`:
  clears everything, brings title + card, then adds narration + box in each step. In a step `"F:<card>"` changes the card and `"TEMIZ"` clears the right column.
  Give a box title as the last element: `{"baslik": "..."}`. This is the older, card-centred pattern; use it only for definitions and summaries.
  Topics and solutions are written with `self.tahta(...)` + own drawing + `self.anlat(text, *animations)`.
- `self.anlat(text, *steps)`: the length of the speech is divided among the steps. A plain animation takes at most `ANIM_SINIR` (2.2 s) and the rest is waited;
  a tuple `(anim, weight)` has no limit (drawing a wave, flow, ValueTracker).
  **One `anlat()` = one complete thought of 2–3 sentences (≈150–300 characters).** Every call is its own TTS request; very short pieces sound robotic.
  Create the "speak while you write" effect with several animation steps in one `anlat`, not by splitting sentences.
- Lines: entirely `$...$` = formula; text mixed with `$...$` is set side by side; `<sub> <sup> <b>` work, `<` and `&` are escaped.
- Wide boxes (`genislik > 5.7`) are centred; own drawings (axes, circuit) stay in the left half (x ≈ −2.7), the right column x ≈ 1.1…6.9 is for boxes. Without a card a drawing may use the full width.
- `temizle()` (clear) removes updaters: create `always_redraw` objects again afterwards.
- 3D scenes: `class X(VLSahnesi, ThreeDScene)`; fix title and boxes with `add_fixed_in_frame_mobjects`; match `move_camera`/`begin_ambient_camera_rotation` to the narration;
  return to 2D with `set_camera_orientation(phi=0, theta=-90*DEGREES)`.
- 30 fps; scene names `<Topic>_Teil<n>`.
- **Parts:** write topic methods (`k11_...`, `k12_...`) in a shared base class (`Kap1A(VLSahnesi)`, with 3D `Kap1B(Kap1A, ThreeDScene)`); every part is a subclass whose `construct()` only calls them in order.
  Part 2+ starts with `acilis(teil, konu, kopru)` (opening), parts end with `kapanis(metin)` (closing). `VL_ETIKET` = "<Course> · Ch. n · Part k/N".
- **Box positions:** `self.kutu()` stacks from the top of the right column and can collide with a drawing. With a board or axes, place boxes explicitly:
  `self.kt((x, y), "type", *lines, baslik=..., genislik=..., yerine=True|False)`; `yerine=True` replaces the previous `kt` box.
- **Title:** `self.baslik("1.3 Mean value and energy", "subtitle")`: the leading number becomes a badge.

## 5.5) Visual language: no "reading a PDF" (required)

**Screen time (per part):**
- Slide cards at most ~15% of the total time; at most 6 s at once, then removed or shrunk into a corner (scale ≈ 0.25) with a source label.
- At least one **moving** element per unit. No standing screen longer than 20 s.
- At least one **graph** per topic, whose curve changes live with a parameter, and a **3D model** for every spatial concept.

**Typical 3D topics:**
- Fields: circular field lines around a wire, field in a coil, right-hand rule, surface with normal vector, Biot–Savart, Lorentz force path.
- Semiconductors: crystal lattice, dopant atom, pn junction as blocks, MOSFET cross-section, band energy over position.
- Circuits and signals: rotating phasor and projection, resonance surface |Z(ω,R)|, |H(s)| over the s-plane with poles and zeros, transformer core and flux path.
- Machines: motor winding and rotating field, torque.
**Turn the model while explaining it**: the speech describes the side the camera shows; no empty full turns.

**Animation patterns:**
- A drawing grows as on a board: wire or element, direction arrow, label; one "why" sentence per element.
- Current: moving dots with `akim_noktalari`, speed proportional to the current; fade the resistive branch in a short circuit.
- Parameter sweep: ValueTracker + `always_redraw`; live value with `DecimalNumber`.
- Equation: `Write` term by term, `TransformMatchingTex` when simplifying, cancelled terms are struck out.
- Comparison: ideal ↔ real model side by side, two curves on the same axes.
- Transitions: the board is wiped from left to right and the new title arrives.

**Theme "night board" (default, `DERS_TEMA=tahta`)**: dark background with coloured chalk; `DERS_TEMA=acik` gives a light one. The colours are in the engine's theme dictionary.
- Fixed meaning of colours: given = blue, asked/unknown = yellow, result = green, warning/mistake = pink-red, term = purple, helper line = grey, current arrows = orange.
- Boxes: dark background with a thin coloured left edge and a slightly transparent fill.
- **Font check (before rendering):** the engine's `FONT` must be installed on the rendering machine. If the Manim log warns about a missing font, stop: install it (Inter: github.com/rsms/inter) or switch to an installed one.
- Show slide cards in a light panel with rounded corners.

## 6) Quality control (before rendering)

1. Every scene: `DERS_SESSIZ=1 manim -ql -s --disable_caching ders_videosu.py <Scene>` without errors.
2. Render scenes with own animations fully with `DERS_SESSIZ=1 manim -ql`, take frames with `ffmpeg -vf fps=1/20` and check a contact sheet: overflow, overlap, missing figure, empty card, unreadable colour.
3. **"Reading a PDF" check:** if a card is visible in more than half of the frames, or 2 frames in a row are the same, rewrite that section with animation, a graph or 3D.
4. **Number reading (Turkish):** `python VL_cekirdek.py test` must pass; pass the collected texts through `okunus()`; no digit may remain and `okunus_uyarilari(text)` must be empty.
5. Run text collection (`DERS_TOPLA`) **one after another**, not in parallel (shared cache).
6. **No leaking instructions:** the texts to be spoken contain only narration. Search for style instructions ("speak fast", "stay calm", "emphasise"). A style instruction in Gemini TTS can be read aloud: do **not** send one. After rendering listen to 2–3 random places.
7. No font warnings in the render log.

## 7) Voice

- **Voice sample first, then the video:** for a new voice or speed, first make ~15 s samples with `python VL_cekirdek.py karsilastir <folder>`; other voices through `DERS_GEMINI_SES` (Fenrir, Orus, Iapetus, Algieba, Alnilam). Let the user choose before you render.
- **Default:** `DERS_MOTOR=gemini`, `DERS_GEMINI_MODEL=gemini-2.5-pro-tts`, `DERS_GEMINI_SES=Charon`, `DERS_GEMINI_HIZ=1.0`, no style instruction (`DERS_GEMINI_STIL` empty). Keep the settings in `work/ses_env.sh` and `source` it before rendering.
  Gemini does not know `[pause ...]` tags and the engine removes them; make pauses with punctuation and "…". Low-level noise in pauses is faded to silence by `sessizlik_temizle()` (`DERS_SES_TEMIZ=0` turns it off). On error 429 (quota) use `uret --is 4`.
- **Format:** `DERS_SES_BICIM=wav` (LINEAR16, 24 kHz) and `DERS_SES_KAZANC=-2` dB. Do not go back to MP3.
- **Natural sound comes mostly from the text:** a complete thought of 2–3 sentences per `anlat()`; spoken language, no telegram style; build a formula into the sentence; full stop or comma instead of `;` and `:`; question marks for questions, few exclamation marks; foreign terms set off by commas; no brackets, slashes, bullet points or piles of abbreviations in the spoken text.
- Sign-in (done by the user): `gcloud auth login --update-adc` + `gcloud auth application-default set-quota-project PROJECT_ID`.
- Collect all narration with `DERS_TOPLA=<file>.jsonl`. For Turkish narration, find foreign words and add each to `SOYLENIS` with its Turkish pronunciation (Tastgrad → "Tastgraat"); spell abbreviations letter by letter.
- Check: `python VL_cekirdek.py soylenis "..."`; try: `python VL_cekirdek.py dene`.
- Speech is produced in parallel (`python VL_cekirdek.py uret texts.jsonl --is 8`) and cached in `ses_onbellek/`; the key contains voice settings and text. Gemini 2.5 Pro TTS costs money (a part is about 13–17 thousand characters), so avoid producing it again needlessly.

## 7.5) Reading numbers and units (Turkish, `sayilari_oku`)

TTS reads "1,12" digit by digit; in Turkish the part after the comma is read as **one number**, with leading zeros one by one. A thousands point (10.000) is "on bin". Units are expanded only right after a number.
Examples: `1,12 eV` → bir virgül on iki elektronvolt · `0,05 A` → sıfır virgül sıfır beş amper · `5–10 kΩ` → beş ile on kiloohm · `10⁻³ s` → on üzeri eksi üç saniye.
- Insert calculated numbers with `tr_sayi(x, digits)`: `tr_sayi(0.005, 3)` → "0,005".
- "1.250" is ambiguous and is read as thousands; `okunus_uyarilari()` lists such cases.
- A hyphen with spaces is a minus (`5 - 3`); a dash, or a hyphen without spaces, is a range (`5–10 V`).
- Letter + digit is a variable: `R1` → "R bir". `T` and `C` alone are deliberately not units.
Digits stay as they are on screen. Add new units to `BIRIM` in the engine. For another narration language write an equivalent function and test it the same way.

## 8) Rendering

```bash
cd <AI_HUB>/jobs/YYYY-MM_<Course>_<Topic>-video/work
. ./ses_env.sh
PYTHONUTF8=1 python -m manim -qh --frame_rate 30 --disable_caching --media_dir media_<Scene> ders_videosu.py <Topic>_Teil1
```
On a machine with many cores render 3–6 scenes in parallel, each with its own `--media_dir` (a graphics card does not speed up the Cairo renderer). PowerShell: `$env:DERS_MOTOR="gemini"`.

## 9) Delivery and clean-up

Clean up **only after all videos are rendered and the user has approved them**:
1. Check every MP4 with `ffprobe` (length > 0, audio stream, 1920×1080).
2. Copy the MP4s to `<AI_HUB>/videos/<Course>/<Topic>_Teil<n>.mp4` or where the user says. Never overwrite an existing video; ask.
3. Move temporary files of the job (`input/`, `out/`, `folien/`, `ses_onbellek/`, `media*/`, logs) to `_TO_DELETE/` and let the user delete them, or delete them after explicit permission. Keep `ders_videosu.py`, `teaching_content.md`, `ses_env.sh` and the text files.
4. **Never delete:** source PDFs, the engine, credentials, earlier videos.
5. Report in a short table which videos are where and what was removed.
