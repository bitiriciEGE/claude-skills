---
name: ekip-video-edit
description: Edits footage the user has shot and adds animation that does not cover the screen when they are on camera. Use for "edit", "cut the silences", "add animation to my video" or "make it appear next to me while I talk". Removes silence, repetition and private information from screen recordings and speech, picks the best take, cleans the audio, and does framing, transitions, subtitles, J/L cuts and a Resolve EDL. Also for cleaning a voice recording before editing.
---

# Team video editing

First read `../ekip-ortak/CORE.md` (roles, language, bridge, DeepSeek rules).

**Principles**
- No paid software. Tools: ffmpeg, WhisperX (`<AI_HUB>/tools/whisperx`) and, if wanted, DaVinci Resolve (free) for final touches by hand.
- Claude makes the cuts; the user does not cut by hand.
- If the user is on camera, the [on-camera layer](references/on-camera-layer.md) applies: animation sits in the hand, on the free side or behind them and covers neither face nor screen. No face camera in a screen recording.
- Leave the words alone: the user's words are not changed. They are only put in order; repetitions and stumbles are removed, and awkward sentences are corrected at the script stage.
- Ranges with private information (notifications, mail, banking, API keys, billing pages, school or work accounts) never reach the output. A short notification does not show up in a frame taken every 3 minutes: before delivery, go through the whole final video at one frame per second (`fps=1`, contact sheets).
- In an edited screen recording the screen is the main element: it is not permanently split in two with animation in the lower half. Visuals come in rarely and briefly, only where they really add something; the default is the full-screen recording with subtitles.
- No "standard AI" look: no plain brand colours, flat fills or single-tone boxes. Colours carry shades, light and depth (the material principles in konusarak-video-uretme `references/principles.md` apply here too).
- Never skip the studio audio chain (`scripts/ses_studyo.py`); loudnorm + limiter alone is not enough. Before delivery check the report (`.studyo.json`).
- Source videos stay where they are and are not copied. Working files `<AI_HUB>/jobs/YYYY-MM_<Topic>_edit/work/`, output `out/`.

## Roles

| Who | What it does |
|---|---|
| Claude | Reads the transcript, writes the cut list, runs kes.py, checks the result, delivers |
| Gemini (bridge, optional, 1 call) | Watches a 360p proxy: private frames left over, broken cuts, jumps in the sound. List with time codes |
| DeepSeek (optional) | Lists candidate off-topic ranges in a very long transcript (30 min+). Claude decides |
| ChatGPT (`worker`, only for the on-camera layer, optional, 1 call) | From the transcript and `on-camera-layer.md`: which object and place suit which sentence, at most 6 suggestions. Claude chooses |

## Flow

`<JOB>` = `<AI_HUB>/jobs/YYYY-MM_<Topic>_edit`. `<S>` = `../ekip-video-edit/scripts`. `<whisperx python>` = the Python in `<AI_HUB>/tools/whisperx/.venv`.

1. **Get to know the sources.** Length and resolution with `ffprobe`. Give each source a letter (A, B, ...). Take a frame every 3 minutes as one contact sheet (`fps=1/180,scale=240:-1,tile=10x2`) and understand the content.
2. **Transcript.** For each source extract the sound (`-vn -ac 1 -ar 16000`) and run
   `<whisperx python> -B ../konusarak-video-uretme/scripts/hizala.py <wav> <JOB>/work/<letter>`
   (in the background; with a GPU about 3 min for 12 min of sound). Mistakes in names are common: Cloud→Claude, Jemina→Gemini, DeepSecure→DeepSeek.
3. **Cut list (`<JOB>/work/kesim_<letter>.json`).** Read the transcript and write these as `{"bas","son","neden"}` (start, end, reason; seconds in the source):
   - sentences started and said again: keep the clearest, most natural complete take, using [take selection](references/editing.md),
   - off-topic parts (games, songs, talking about other things, waiting),
   - private ranges (see above), with a margin of ±3 s,
   - the user's own notes such as "cut this".
   Do not list short silences; kes.py finds them.
4. **Script (if wanted).** For a new recording, write a reading script of 6–7 sections from the transcript (`out/recording-script.md`): the result in the first 15 s, `[SCREEN <letter> mm:ss-mm:ss]` marks in each section, sentences from another take marked "(from B)", `[CHECK]` for numbers to verify, and a "What I changed" list at the end.
   Read the [J-cut and L-cut guide](references/audio-bridges.md) for transitions. Keep the source margin before you cut.
   For two takes with sound, plan and apply separate cuts with scripts/jl.py. Report the audio boundaries in addition to the EDL.
5. **Try first.** `python <S>/kes.py <video> <JOB>/work/<letter> --cikar <cuts.json> --sadece-liste` shows length and number of parts. Then really cut the first minute with `--bitis 60` and listen to it (go on if no word is cut off).
   - Default: `--esik -35 --min-sessizlik 0.6 --pay 0.12` (fast, YouTube style). If the sound is quiet or word endings are swallowed: `--esik -40 --pay 0.18`. For a more natural rhythm: `--min-sessizlik 0.9`.
6. **Full cut.** Run without `--sadece-liste`. Outputs: `<name>_kesik.mp4`, `kesim.edl` (Resolve: File > Import > Timeline, then choose the source video), `kesim_plani.json`.
7. **Several sources / placing the screen (`[SCREEN B ...]` in the script).** First cut each B range as its own clip with `-ss/-to` (silent: `-an`), then place it with `overlay` or a straight cut at the word time of the matching sentence. Sentence times change after cutting: use a new transcript of the cut video.
   **If the user is in the frame**, apply the [on-camera layer](references/on-camera-layer.md) after the cut and the new transcript and before the subtitles: `kisi.py` → `katman.json` → `katman.py --kare` → render.
8. **Audio.** First the studio chain, for every recording: `python -B <S>/ses_studyo.py <audio> <JOB>/work/ses_studyo.wav --ornek 60`
   (driven by measurement: declip, 80 Hz HPF, noise reduction if needed, cut at 140/320 Hz, clarity at 4 kHz, de-esser, 3:1 compressor, expander for breaths; details in `.studyo.json`). Breaths are lowered: with word times, breath ranges drop by 24 dB (`nefes_ifadesi` in konusarak-video-uretme/scripts/ses_kes.py). Use the clean sound in the video, then two-pass loudnorm, target −14 LUFS, −1 dBTP:
   1. `ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -` and take the measured values,
   2. `loudnorm=I=-14:TP=-1:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true`, video `-c:v copy`.
   **If graphics are needed**, use the [shared drawing style](references/editing.md) (cable and wood; not in lesson videos).
9. **Check.** Apply the framing, transition, subtitle and output checks in the [FFmpeg guide](references/editing.md).
   Use ekip-shorts for separate short videos and ekip-referans-analiz for references.
   Make a 360p proxy; optionally let Gemini watch once (private frames, broken cuts, jumps in the sound). Fix what it finds; no second viewing.
10. **Delivery.** `out/<name>.mp4` + `kesim.edl`. Tell the user, one line each: how much shorter it is, what was removed (including private ranges) and how to open it in Resolve.

## Together with video from audio

If `konusarak-video-uretme` starts from a voice recording, pass the recording through steps 2, 3, 5 and 8 of this skill before the storyboard (audio only; extract a wav with `-vn` and use the cut wav). That keeps stumbles and gaps longer than 1 s out of the render.
