# Technical rules: files, gates, tools

`<AI_HUB>` is defined in `../../ekip-ortak/CORE.md`. `<whisperx python>` is the Python of the WhisperX environment:
`<AI_HUB>/tools/whisperx/.venv/Scripts/python.exe` on Windows, `.../bin/python` elsewhere.

## Job folder

- `jobs/<job>/` inside the project. Every revision is its own job folder; old files are not overwritten.
- Large word dumps, sessions and raw logs stay local. Other models get only the relevant time range, words and scene requirement. The audio goes only to Gemini, for the prosody listening.
- Temporary model output is copied into the job folder at once.

## Files and gates

All times in ms; ranges are `[start, end)`; visual locks `[first frame, number of frames]`.
Schemas: `scripts/pipeline.py schema <folder>` (one JSON Schema per file).

| Stage | Files | Gate (`pipeline.py check`) |
|---|---|---|
| 1 Listen | `word_timestamps.json` (hizala.py), `prosody.json` (one Gemini listening), `transcript.json`, `cut_map.json` (ses_kes.py) | build |
| 2 Plan | `storyboard_final.json`, `approval.json` (review), `format_resolved.json` | draft → lock → build |
| 3 Visual language | `video/` (kur.py), `video/compositions/<scene>.html`, `foley.json`, `ipucu.json` | render |
| 4 Produce | `production.json` (owner, input, output path, render acceptance per unit) | render |
| 5 Render | `check.json`, `out/<job>.mp4`, `kapilar.json`, `render.json` (frames, SHA-256, LUFS) | qa |
| 6 Quality | `qa.json` (`issue.id` ≠ `scene_id`, at most 2 viewings) | finish |

- **Status:** `python -B scripts/pipeline.py status <job>` says which gate passed, why the next one does not, and which stage a missing file belongs to. Run it at the end of every stage; never invent a status or report.
- **build:** needs alignment, listening and, if required, the approval receipt. In `review` mode `approval.json` is written only with the user's explicit approval; in `auto` mode a record of the automatic decision is enough. The approval is tied to `storyboard_final.json`.
- **render:** shot card, owner and acceptance criterion for every scene; independent scene code in parallel, renders one at a time.
- **qa / finish:** the last viewing belongs to the last render; `finish` = 0 blockers and 0 major. Remaining minor findings are reported.

## 1. Listen

- **Studio sound (every recording, first step):** the raw recording is cleaned first and every later step uses the clean file:
  `<whisperx python> -B ../ekip-video-edit/scripts/ses_studyo.py <recording.wav> <job>/ses/kayit_studyo.wav --ornek 60`
  The chain follows the measurement (`ses_olc.py`): `adeclip` if clipped, 80 Hz high-pass, `afftdn` if the noise floor is above −65 dB, cuts at 140 and 320 Hz by measured mud, clarity at 4 kHz, high shelf at 9.5 kHz, de-esser, 3:1 compressor, then a soft expander for breaths. Details go into `<output>.studyo.json`; `_AB_ham.wav` / `_AB_temiz.wav` give a 30 s comparison (raw / clean). The final level (−14 LUFS, TP −1.5) is set in `ses_kes.py --uygula`.
  On the first try Gemini listens to the A/B once; only thresholds change, the chain stays. No de-reverb unless the echo is obvious (it sounds artificial).
- **Word times (local, required):** `<whisperx python> -B scripts/hizala.py <recording> <job>`
  WhisperX large-v3 + alignment in the chosen language (`--help` lists the options); a CUDA GPU is recommended. Models are cached under `<AI_HUB>/caches/huggingface`. Output: `word_timestamps.json`, `transcript.txt`, `akustik.json`.
- **Prosody (one Gemini listening):** emphasis, rhythm, ASR corrections and candidate cuts go into `prosody.json`. No separate critique of the rhythm.
- **If Gemini cannot listen:** `prosody.json` is not invented and the build gate does not pass; stop and tell the user why.
- No voice cloning. Draft times are estimates; every cut is mapped to the original recording at sample level.

## 2. Cut

- **Thresholds:** cut only silences longer than 400 ms and repeated slips. Leave 250 ms at the end of a sentence and 120 ms inside one. **Breaths are lowered:** `ses_kes.py` reduces every remaining gap between words (breath, mouth noise) by 24 dB with 30 ms ramps; `keep_breaths` is only for protecting a clipped word. Never cut inside a word.
- **Command:** `python -B scripts/ses_kes.py <recording> <job> [--uygula]`. It reads `fixes` (`{at, heard, asr}`; `heard: ""` = a word the ASR added that was never said), `cut_candidates` (slip/repetition, snapped to word boundaries) and `keep_breaths` from `prosody.json`. Before cutting, `silencedetect` (−35 dB, 0.35 s) finds the real silences, and word boundaries that WhisperX stretched into a pause are pulled back to the edge of the silence.
  Gemini's corrections attach to the first matching word within `at` ±2 s; a correction without a match is printed. Remove by hand a `cut_candidates` entry that falls inside a word. Brand names are corrected. 25 ms crossfade at joins. `--uygula` (apply) cuts the audio and brings it to −14 LUFS ±0.3 → `ses_kurgu.wav`.
- **Applying:** every cut is written to `cut_map.json` with source range, position in the edit and reason. `auto` mode applies the cut; `review` mode ties the candidate map to the storyboard and applies it after approval.
- Storyboard and subtitles use the timeline of the same corrected `transcript.json`.
- **Checking locks:** store the SHA-256 and source frames of locked sections. In every new version compare the decoded frame and audio range with the source and compute the hashes again. If an input changed, do not accept the new source automatically. Look for clipped words, overlapping subtitles and wrong names.

## 3. Visual production: HyperFrames

- **Engine:** HyperFrames 0.10.57 (HTML/CSS/SVG/GSAP; Node ≥ 22.19). Below, `HF` stands for `npx hyperframes@0.10.57`, run in the job's `video/` folder. The official documentation is in the HyperFrames repository under `skills/hyperframes/` (`references/format.md` contract, `motion.md`, `captions.md`, `types/vertical.md`). PIL is not used for frames.
- **Once per installation:** `python -B scripts/indir.py` downloads Matter.js and four coloured logos (MIT) and checks their hashes.
- **Setup:** `python -B scripts/kur.py <job> [--profil dikey|yatay] [--lang en]` (portrait|landscape; `--lang` sets the page language, the number format and the fixed labels). Once before the first use: `python -B scripts/indir.py`. The voice-trace language uses the Windows font Bahnschrift; on other systems set `SI_FONT` to a `.ttf` file → `video/` (template, `assets/props.js|css`, real logos, synthesised foley), `index.html` (scene slots, narration, foley, subtitles) and `ipucu.json` (length of each scene, key word time inside the scene, word times). It lists missing scene files. Run it again when a scene, `storyboard_final.json` or `foley.json` changes.
- **Writing scenes:** `<scene>.html` from the pattern `video/compositions/_ornek.html`; times from `ipucu.json`. Everything inside `<template>`, ids prefixed with the scene, `fromTo`, elements hidden at the start through CSS (`tl.set` at 0 is not drawn), no network requests, `Math.random` or timers (`A.rng` is seeded). Foley events go into `foley.json` (`t` in absolute seconds).
- **Check and render:** `HF check --json > ../check.json`; no render without `ok: true`. Fix `error` findings and weigh the `warning`s (safe zone, reading time, text under 28 px, contrast). Then `HF render -o ../out/<job>.mp4 --quality looks`. For a look: `HF snapshot --at 1,3,5`.
- **Real photo:** `python -B scripts/foto.py ara "<English query>" <job>` gives candidates and a contact sheet (Wikimedia Commons; public domain, CC0, CC BY). Claude looks at the sheet and chooses: `foto.py al "File:..." <job> --ad <name> --ne "<what it is>"`. The file goes to `uretim/kareler/`, the source to `gorsel_kaynak.json`; then run `kur.py`. If the search says "too busy", try again a few minutes later. If you do not know the right term, ask Gemini (`researcher`) only for terms and file names. Image search, stock and press photos are not used unless the licence clearly allows it. On delivery give the output of `foto.py atif <job>` for the video description.
- **Gemini key image:** when no real photo exists or the scene is fictional, use `delegate_task("researcher")` with an image generator. Copy the result into the job folder at once, write its source into `production.json` and add `{"<file>.jpg": {"tur": "yapay"}}` to `gorsel_kaynak.json`.
- **2.5D layers:** depth map and separate layers for a key image; graphics can pass behind the subject. Movement follows the emphasis of the speech.
- **Ownership:** routine scenes go to DeepSeek, hard scenes to Claude. `production.json` holds owner, input, output path and render acceptance. In a revision only the changed scene is rendered and joined with the edit map.

## 4. Sound, gates and delivery

- **Sound:** narration −14 LUFS through `ses_kes.py`. Music off or −45..−48 LUFS. Foley: `tik, tus, pop, kayma, muhur, hata, ding` (click, key, pop, slide, seal, error, ding; synthesised by kur.py, no licence needed); value in `foley.json` × `--foley-kazanc` (0.3). After the render, `python -B scripts/kapilar.py hepsi <job> out/<job>.mp4 --duzelt` writes `<job>_lufs.mp4` if the mix is outside −14 ±1 (picture copied); that is the file to deliver.
- **Gates:** `kapilar.py hepsi` measures tempo, frames (check.json), sync and audio → `kapilar.json`; fix major/blocker findings, render and measure again. Details in `gates.md`.
- No global normalisation over locks; the target is −14 LUFS and locks come first. A deterministic check does not replace the Gemini viewing.
- **Accept from the file:** frames and length with `ffprobe`, damaged media by full decoding, sound with `ebur128`, and contrast, overflow, focus and standstill with sample frames. The whole film is not produced again for a one-second correction.

## Security

- Before running untrusted code, check paths, network, deletion and commands.
- Sources, licences and stylised screens are recorded in `production.json`.
- Publishing, payment and transfer of data to third parties are never automated.

## DeepSeek cost

The worker writes the `usage` of every call to `<AI_HUB>/logs/comms_trace.jsonl`. At the end of the job:
`python -B scripts/maliyet.py <job_id> --hit <..> --miss <..> --cikti <..> --para USD --tarife-tarihi <YYYY-MM-DD>`
(cache hit, cache miss, output, currency, tariff date). Refresh the tariff on the provider's page first; unit, currency and tariff date are required.
