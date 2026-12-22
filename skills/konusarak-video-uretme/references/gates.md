# Quality gates

Measurements and severity. The thresholds are based on `format.md` and the profile JSON files. All times are in seconds. Subcommands of `scripts/kapilar.py`: `tempo`, `kare` (frames), `senkron` (sync), `ses` (audio), `hepsi` (all).

## Measurable gates

| Name | Measures | Threshold | Portrait | Landscape | Severity | Subcommand |
|---|---|---|---|---|---|---|
| `max_static_sec` | Longest standstill | ≤ 1.5 s | above 1.2 s a warning (`minor`) | micro events measured separately | blocker / major ≥ 1.5; `minor` > 1.2 (portrait) | `tempo` |
| `beat_interval` | Time between visual changes | ≤ 8 s | aim for a change every 2–3 s | macro scene 8–15 s, micro event 3–5 s | major | `tempo` |
| `hareket / 10 sn` | Movements per 10 s | ~10 (portrait) | target | macro/micro counted separately | minor | `tempo` |
| Repeated pattern | Same template in two neighbouring scenes | forbidden | same | same | major | `tempo` |
| Forbidden layout | Box + text + bar, plain progress bar, neon, purple gradient, glassmorphism, emoji, characters | 0 | same | same | major | `tempo` |
| `max_words_per_frame` | Words in one frame | ≤ 12 | in burned-in subtitles | labels 1–3 words; no burned-in subtitles | blocker > 12; `minor` at the limit | `kare` |
| Luma | Brightness | no empty or blacked-out frame | same | same | major | `kare` |
| Contrast | Text against background | readable (profile) | same | same | major | `kare` |
| Special characters | Correct glyphs (such as İ/Ş/Ğ) | 0 broken | same | same | major | `kare` |
| Logo | Real vector logo, never drawn by a model | 0 violations | same | same | major | `kare` |
| Safe zone | Critical content outside | 0 | 288–1248 px vertical, 120–888 px horizontal (120–780 below 840 px); HyperFrames check | 5% per edge (96/54 px) | major | `kare` |
| Emphasis and event | Key word ↔ visual event + foley | must match (target ±0.3 s) | same | same | major | `senkron` |
| Foley time | Physical event ↔ short foley | must match | same | same | minor (major for a critical event) | `senkron` |
| Audio level | Narration LUFS | −14 LUFS (±1) | same | same | major | `ses` (`--duzelt` fixes it) |
| Music level | Music LUFS, if any | −45..−48 LUFS | same | same | minor | `ses` |

Command: `python -B scripts/kapilar.py hepsi <job> <video.mp4> [--duzelt]` (or `tempo|kare|senkron|ses`). Output: `kapilar.json`.
Method: 10 fps, 54×96 grey frames; movement = percentage of pixels whose difference between frames is > 6. Standstill < 0.15%; visual event peak > 1.5%;
large change (scene, background, framing) > 10%; sync: peak within ±0.35 s of the key word > max(1%, median×1.5).
`kare` reads `check.json` in the job folder and reports major if it is older than the scene files. Holding the closing frame (last 2 s) can give a
standstill warning, which counts as minor.

## HyperFrames' own checks

- `npx hyperframes check --json`: run for the scene unit after each scene render; the JSON belongs to render acceptance in `production.json` and to `qa.json`. With errors, the render is not accepted.
- `npx hyperframes snapshot`: run for the still storyboard (before code) and after each revision for the changed scenes.
- They do not replace the measurements of `scripts/kapilar.py`; report both. Results are dated by the time of the run, and a result that was not produced by a command is never written.

## Viewing rubric (Gemini)

- At most 2 viewings. The last viewing is tied to the SHA-256 of the last render.
- In `qa.json`, `issue.id` and `scene_id` are separate fields.
- Fields of `qa.json` (JSON, no free text): `metin_tasmasi` (text overflow, yes/no + second), `ses_kaymasi` (audio drift, yes/no + second), `gorsel_konuyla_uyumlu` (visual fits the topic, yes/no + note); for each finding `issue.id`, `scene_id`, `onem` (blocker/major/minor) and `zaman` (time).
- Mechanical corrections go to DeepSeek (`produce`), composition and broken movement to Claude; render and join only the changed scene.
- An error left after the second viewing is reported; an unverified file cannot be final.

## Finish

- `finish` = 0 blockers + 0 major. Minor findings are reported and do not block.
- Before `finish`: `status`, the `kare`/`senkron`/`tempo` reports, HyperFrames output, the last viewing and the render SHA-256 must agree with `qa.json`/`render.json`.
- The move to `finish` is made by `scripts/pipeline.py`, never by hand.

## Reels tempo and continuity

| Measure | Portrait target | Severity | How it is measured |
|---|---|---|---|
| `olay_ort_sn` (average time between events) | ≤ 2.5 | major | Starts where changed pixels are > 5% and twice the previous 0.5 s, at least 0.8 s apart |
| `olay_max_sn` (longest gap) | ≤ 4 | minor | Longest time between two events |
| `tasinan_oran` (share of carried objects) | ≥ 0.5 | major | Share of transitions with `tasinan` filled in `storyboard_final.json` (a declaration; checked in frames and viewing) |

Not applied in landscape. The threshold was set by measuring two fast-paced sample reels (1.7 and 1.9 s).

## Source of real photos

If a `kare_foto_*` file used in a scene has no licence in `gorsel_kaynak.json`, the `kare` gate reports major. The gate cannot tell whether the photo shows
what is being said; Claude checks that in the contact sheet and Gemini in the viewing.
