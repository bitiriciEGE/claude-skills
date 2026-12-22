# Format profiles

How the format is resolved, the measures of the portrait and landscape profiles, and the backbone of landscape sections.
The prop list is in `library.md`, the gates in `gates.md`.

## Resolving the format

1. Read the `format` field in the `ekip-senarist` plan.
2. If it is empty, ask the user one question.
3. Without an answer in `auto` mode, assume portrait and say so in the report.
4. In `review` mode wait for the answer; do not start production before approval.
5. If the plan contradicts an explicit choice, align the plan with the user's choice before producing scenes.
6. The result goes into `format_resolved.json`; the profile JSON comes from `scripts/sablon/profiller/` (`dikey` = portrait, `yatay` = landscape).

## Profiles

| Measure | Portrait Reels/Shorts | Landscape YouTube |
|---|---|---|
| Canvas | 1080x1920 | 1920x1080, 8–9 min |
| Safe zone | top 288 px, bottom 672 px, left 120 px, right 192 px (300 px on the right for y > 840) | 5% on every edge: left/right 96 px, top/bottom 54 px |
| Tempo | picture changes every 2–3 s; max_static_sec ≤ 1.5; warning above 1.2 s; ~10 movements per 10 s | macro scene 8–15 s, micro event 3–5 s |
| Density | one focus, one live progress object; hard cut or spring for sub-steps | 2–3 columns, labels of 1–3 words, handwritten note |
| Subtitles | burned in by word time, groups of 3 words, dark band, lower edge y 1236, x 120–780 | no burned-in subtitles |
| Audio | narration −14 LUFS; music off or −45..−48 LUFS; foley for every physical event | same targets |
| Proof | 2–3 self-referential proof moments | 2–3 self-referential proof moments, a backbone that returns in every section |

Shared limits: `max_words_per_frame ≤ 12`, `beat_interval ≤ 8 s`, luma, empty frames, contrast, correct special characters (such as İ/Ş/Ğ),
logo and safe zone. How they are measured and how serious they are is in `gates.md`.

## Portrait layout

- Critical content stays within 288–1248 px vertically and 120–888 px horizontally; below 840 px the right limit is 780 px (TikTok rail).
  This is the shared Reels/Shorts/TikTok area of HyperFrames `check`.
- Burned-in subtitles sit above the lower platform controls and stay in the safe zone. Subtitle band y ≈ 1080–1236:
  scene elements (phone, logo, file, card) end at y 1060 and do not go under the subtitles.
- Every 10–15 s the background polarity flips (dark ↔ light ↔ accent colour).
- The key word matches a visual event and foley; the emphasis starts 0.3 s earlier.

## Backbone of landscape sections

- Every section returns to the same map or tower; the active part is highlighted, the others are dimmed.
- The background palette is constant within a section; dark interface and bright room alternate.
- One example scenario runs from start to end; the concrete promise of the first 90 s is kept at the end.
- An untested idea is shown with the label "NOT TESTED"; at the climax the parts come together in one simultaneous demo.
- Use a special transition at section boundaries (halftone, breaking glass, colour wipe, curtain).
- Nothing critical outside the 5% safe zone (96/54 px).

## Application

- Canvas, design variables, safe zone, tempo and subtitle settings are in `scripts/sablon/profiller/dikey.json` and `yatay.json`.
- The chosen profile is recorded in `format_resolved.json` and `production.json`; the latter also holds scene ownership and render acceptance.
- A changed scene is rendered again and joined with the edit map; the whole film is not produced again.
