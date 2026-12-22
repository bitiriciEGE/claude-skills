# Take selection and local editing

First group neighbouring sentences with the same meaning by time code. Check by hand repetitions for emphasis, corrections, numbers and negations. In a correction only the last correct version counts. Do not mix the times of separate files. Listen to the word endings and the breaths on both sides. Prefer the nearest natural gap for a cut.
For each group score the complete and correct alternatives from 0 to 5 for clarity, naturalness and continuity with the neighbouring sentence. `durum` (status) is `tam` (complete), `yarim` (unfinished) or `gecersiz` (invalid). Do not score a take you have not listened to.

~~~json
[[{"bas":1.1,"son":4.2,"durum":"tam","puan":[5,5,4],"neden":"Clean and natural"},{"bas":5,"son":8,"durum":"tam","puan":[3,4,4],"neden":"Microphone bumped at the end"}]]
~~~

In the skill folder, `python -B scripts/deneme.py takes.json suggestions.json` makes suggestions. Weights 2/2/1; on a tie the last correct take wins. Listen to the suggestions and resolve conflicts with the cut list. Keep the kes.py and EDL flow. After editing, compare the sentences with the source and look for lost words and hidden second starts. With a fixed frame, cover a hard jump with the matching screen detail. Do not add pictures that have nothing to do with the sound.

## FFmpeg commands

Keep the existing roles and approvals. Run commands in the job folder, and give every output a new name.

~~~powershell
# information
ffprobe -v error -show_format -show_streams -of json input.mp4
# 9:16, whole picture stays visible
ffmpeg -n -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:-1:-1" -c:a copy portrait.mp4
# first 60 s
ffmpeg -n -i input.mp4 -t 60 -c:v libx264 -crf 18 -c:a aac trimmed.mp4
# 0.3 s fade (offset = length of a.mp4 − 0.3)
ffmpeg -n -i a.mp4 -i b.mp4 -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.3:offset=4.7[v];[0:a][1:a]acrossfade=d=0.3[a]" -map "[v]" -map "[a]" joined.mp4
# burn in subtitles
ffmpeg -n -i portrait.mp4 -vf "subtitles=clip.srt" -c:a copy subtitled.mp4
# music that ducks under speech
ffmpeg -n -i portrait.mp4 -i music.wav -filter_complex "[0:a]asplit[k][s];[1:a][s]sidechaincompress=threshold=0.03:ratio=8[m];[k][m]amix=inputs=2:duration=first:normalize=0[a]" -map 0:v -map "[a]" -c:v copy mix.mp4
~~~

- For a portrait frame, first check the content with cropdetect and with frames from the start, middle and end. If the focus is lost, use padding or blur. Complete sentences matter more than the target length. Change the speed only when asked. Subtract the overlap of transitions from the subtitle times.
- Keep verified word times for animated word emphasis. If the SRT group has no word times, use HyperFrames captions. Remove private information from the subtitles. Music must be licensed. Do not apply the studio chain twice.
- Check length, framing, audio stream, LUFS, peak, transitions and sync in the output. A platform check does not measure creative quality. Explain errors and warnings on delivery.

## Shots with the user on camera

Animation layer: [on-camera layer](on-camera-layer.md). For editing ideas, see section B of `../konusarak-video-uretme/references/example-notebook.md`. These are candidates: choose at most 1–2 that suit the shot.

## Supporting with a real photo

When the user talks on camera about something real, a small framed real photo comes in from the side at that word and stays for 2–4 s; it covers neither face nor subtitles.
Use `../konusarak-video-uretme/scripts/foto.py` to find it and record licence and attribution; for the rules see
[documentary narration §5c](../../konusarak-video-uretme/references/scene-language.md).

## Style of charts and animation

Every drawing, diagram and animation added to footage uses the [shared design language](../../konusarak-video-uretme/references/design-language.md): three-dimensional cable lines, wooden fills, plaster background, and its colour sets;
movements turn one shape into the next. Lesson videos are exempt. Use another drawing style only if the user wants it.

1. Save the cut sound of the range that needs a graphic as `ses_kurgu.wav` in its own job folder; with `storyboard_final.json`, `transcript.json`, `cut_map.json` and `dil.json` run
   `konusarak-video-uretme/scripts/kur.py`, write the scene by the rules there and render. If the footage has its own subtitles, leave `words` empty in `transcript.json` so that subtitles do not appear twice.
2. Place the graphic clip silently (`-an`) at the same second, full screen or framed (`overlay`); the sound goes on from the footage. If the face stays in the frame, the graphic covers neither face nor subtitles.
