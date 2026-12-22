---
name: ekip-ders-video
description: Produces a lesson video exactly as ders-video-uretici does and adds one ChatGPT check of the calculations, viewer feedback from Gemini, a live progress page and a YouTube package. Use only when the user says "lesson video with the team" or "team video".
---

# Lesson video, team mode

First read and apply `../ekip-ortak/CORE.md` (roles, language, bridge workflow, DeepSeek rules, writing and reporting).
This skill adds only the following.

**Principle:** the lesson video standard does not change. `ders-video-uretici` produces the video **as it is**: engine, paths, teaching content,
narration, visual language, voice, render, quality control, delivery. First read `../ders-video-uretici/SKILL.md` and follow it step by step. The team only adds:
1. ChatGPT: one check of the calculations (before rendering, only for parts with calculations or solutions),
2. Gemini: viewer feedback (after rendering, once per part),
3. a live progress page,
4. a YouTube package,
5. DeepSeek: two optional mechanical helpers (D1, D2 below).

## When

Only when the user explicitly asks for a video with the team. For a normal request `ders-video-uretici` works alone.
If Gemini or ChatGPT cannot be reached in the check of core §1, ask the user; if they say "alone", go on with `ders-video-uretici`.

## Roles

| Who | What it does | When · how many calls |
|---|---|---|
| Claude (active brain) | Produces everything: content, script, Manim, voice, render, corrections, delivery | Always |
| ChatGPT (`critic`) | Numerical results, units, steps of the solution, sign errors, check points in the CSV | Before rendering · at most 1 per part · only with calculations |
| Gemini (`researcher`) | Watches the video like a student, feedback with time codes; checks the YouTube package in the same call | After rendering · 1 per part |
| DeepSeek | D1: preprocessing long sources · D2: skeleton of the YouTube package | Optional · 1 attempt per subtask |

No repeated check and no second viewing. `job_id`: `<YYYYMMDD>-lesson-video-<Course>-<Topic>`.

## Flow

`<JOB>` = the job folder of ders-video-uretici.

1. Follow sections 0–3.7 of ders-video-uretici. Also open `<JOB>/work/ekip/`, write the first live line and open `canli.html` for the user in a side window.
   - **D1 (optional):** if the sources are long (about 40+ pages), copy the relevant pages to `input/<job_id>/` and get a summary with `preprocess`: "which page has which definition, formula or example for this part".
     It is only a map for reading: Claude writes the content from its own reading.
2. **ChatGPT check.** When `teaching_content.md` is ready and contains calculations or solutions, send one call and go on with the script:
   `delegate_task("critic", <task>, context_files=[teaching_content.md, work/veri/*.csv if any], background=true)`
   > Check the content of a lesson video once; there will be no follow-up. Look only at: numerical results and units (calculate them yourself),
   > logic of the solution steps, sign and direction errors, check points given in the CSV. Report only errors: position, what is wrong,
   > what is right. If there are none, write "no errors found". No comments on style.
   Save it as `01_check_chatgpt.md`. Recalculate every item once in Python and decide: correct it if the item is right, otherwise Claude's value stays. No debate. Write decisions into `decisions.md`, one line each.
   The full-quality render does not start before this check is settled (silent low-quality trials may).
3. Follow sections 4–8 of ders-video-uretici. If data for a simulation or curve is calculated, save it as `work/veri/<name>.csv` so that Manim and the text use the same numbers.
4. **Draft of the YouTube package** (below).
   - **D2 (optional):** put unit titles, start times and topics into a small text file and have `produce` make the skeleton (chapter list, description points, tag candidates).
     Criteria: chapter times exactly as given, first line 00:00, no invented chapter. Title, thumbnail text and final choice are Claude's.
5. **Gemini viewing**, one call per part:
   `delegate_task("researcher", <task>, context_files=[<part>.mp4, <package>.md], background=true)`
   > Watch this lesson video like a student who meets the topic for the first time. List with time codes: places you did not understand or that
   > went too fast, mismatch of sound and picture, a standing screen longer than 20 seconds, overflowing or overlapping text, words or numbers
   > read wrongly, places that could be explained better visually. Then look at the attached YouTube package: give 3 suggestions for title and
   > thumbnail text and say whether the chapter times match the video. No praise, at most 15 items.
   Save it as `02_viewing_gemini_part<n>.md`. If Gemini cannot open the MP4, try once with contact sheets (1/20 fps) and the narration text; if that fails too, skip it and say so.
   Claude corrects only **clear** errors and renders only the affected scene again. Matters of taste go into `decisions.md` as "later".
6. **Approval and delivery.** Give the user the final report and get approval. Then deliver and clean up as in section 9 of ders-video-uretici.

## Live progress page

Add a short line for every event (1–3 sentences, like a conversation between colleagues):
```bash
python ../ders-video-uretici/motor/ekip_akisi.py ekle <JOB>/work/ekip <Claude|Gemini|ChatGPT|DeepSeek|User|System> "<text>" [report_file.md]
```
- Claude writes what it does and whom it asks what; the lines of the others are the essence of their report, with a link to the file.
- A `System` line while waiting for approval; the last line is `System "DONE"` (the page stops refreshing).
- `<JOB>/work/ekip/canli.html` refreshes every 4 seconds. Never write a secret or token.

## YouTube package

For every part write `<Topic>_Teil<n>_youtube.md` next to the video. Nothing is uploaded or published here.
- Title (≤ 100 characters), in the language of the video with the course term in brackets.
- Description: summary in 2–3 sentences, topics, `#tags`.
- Chapters: `00:00 Introduction`, from the starts of the units; first line 00:00, at least 3 chapters, each ≥ 10 s.
- Tags (comma-separated), suggested playlist.
- Thumbnail text (2–4 words). If a PNG is wanted: 1280×720 in the theme colours.
Claude takes over Gemini's suggestions where they are better.

## Final report

Table: part · length · path of the video · path of the YouTube package. Below it one line per role: the error ChatGPT found, what was corrected
after Gemini's feedback, what DeepSeek produced, and why a step was skipped. Then ask for approval of the delivery.
