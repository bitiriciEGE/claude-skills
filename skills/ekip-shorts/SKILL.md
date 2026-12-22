---
name: ekip-shorts
description: "Cuts self-contained Reels, TikTok and Shorts clips from a long recording, YouTube video or talk: selects, scores, cuts at natural boundaries, keeps the face in frame and adds subtitles. Use for \"find the best moments\" or \"make short clips from this video\". A script from scratch belongs to ekip-senarist."
---

# Short clips from a long recording

First apply ../ekip-ortak/CORE.md. The active brain selects, edits and delivers. Gemini, in its researcher role, gets one round for visual context and one for checking the finished clips. For a large transcript, DeepSeek preprocess may suggest time-coded topic groups once. Make no unnecessary calls for a short job, and do not repeat a check that another skill has already done.

## Selection

1. Start with a local video you may use or an approved URL. For a URL, follow the acquisition step of ekip-referans-analiz. Keep the job's work and out folders apart. If only candidates are wanted, do not render.
2. Use corrected word times if they exist. For output of konusarak-video-uretme, use the transcript.json of the same edit, and do not cut through a J/L transition. Otherwise create word_timestamps.json with `<whisperx python> -B ../konusarak-video-uretme/scripts/hizala.py VIDEO JOB` (`<whisperx python>` is the Python in `<AI_HUB>/tools/whisperx/.venv`). Every recording has its own timeline.
3. Take REELS CANDIDATE marks as a starting point, but scan the whole recording. Every candidate must make sense alone: the first sentence sets up the topic, the last keeps the promise. Follow the requested length, otherwise aim for 60–90 s and give a reason for exceptions. Do not cut off conditions, negations, sources or the context of numbers. A candidate that begins with "this", "that's why" or "as I said" is dropped or gets a different start.
4. The indices of the first and last word start at zero and are both included. Listen to the sentence boundaries. Compare silences with the ekip-referans-analiz measurement. Score each section separately in the candidate file, in this order: opening, coherence, emotion, density of information, result. 0 absent, 3 sufficient, 5 strong and concrete. Do not predict real view counts.

~~~json
[{"ilk":0,"son":12,"puan":[5,4,3,5,4],"bagimsiz":true,"gerekce":"Shows the problem in the first sentence; the result is visible."}]
~~~

Fields: `ilk`/`son` first/last word index, `puan` scores, `bagimsiz` self-contained, `gerekce` reason.

## Production

In the skill folder, run `python -B scripts/klip.py VIDEO WORDS CANDIDATES NEW_FOLDER`. plan.json is sorted by the evenly weighted score and overlapping candidates are dropped. If production is wanted, use a new output folder and `--uret N`. Without a number, produce up to the three best independent candidates. If there is none, say why.
- By default the whole picture is kept. If the focus is fixed, adding `"odak":[0.5,0.5]` crops around the centre (0 is left/top, 1 is right/bottom). If someone is speaking, create kisi.json with ekip-video-edit/scripts/kisi.py, set `"odak":"yuz"` and pass `--kisi kisi.json` to klip.py: the frame settles on the face and stays fixed; if the face does not fit, it reports an error. In a screen recording, check the cursor and its result at the start, middle and end. If the focus moves, split into shots or keep the whole picture. Add no artificial camera movement.
- The output is a 1080×1920 MP4 with an SRT per clip. For animated burned-in subtitles use HyperFrames captions, for plain ones the command in the ekip-video-edit FFmpeg guide. Do not duplicate existing subtitles. Check the three-word groups for meaning and safe area, and split long gaps.
- If a clip gets a chart, diagram or animation, use the [shared drawing style](../ekip-video-edit/references/editing.md): three-dimensional cable lines and wooden fills. Clips from a lesson video keep the style of the source. Do not add graphics unasked.
- Check first and last word, loudness, private information and the vertical crop. Apply the ekip-video-edit audio chain if needed. Deliver source range, reason for the score, title and files. Do not publish. Report the roles as in the core.
