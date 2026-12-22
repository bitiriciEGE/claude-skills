# Principles (notebook of dislikes)

## How to use it

- Every negative note from the user becomes an entry here. The entries below are a starting set; grow it with your own feedback.
- Write the principle independently of the content: the example of that topic is not repeated in another video.
- Read this file at the start of every plan and tie the relevant principles to the reasons in shot cards and storyboard.
- When the same mistake happens a second time, its test becomes a gate in `scripts/kapilar.py` and in the table in `gates.md`.
- Principles are not deleted; mark them "closed" with a date when they no longer apply.

## Pattern

`observed problem → effect on the viewer → principle independent of the content → acceptance test`

## Entries

### Ordinary, simple animation
- Problem: dark background + box + text + bar; the animation adds nothing.
- Effect: the story moves on but the picture does not carry the viewer.
- Principle: every scene shows an action; box + text alone is not a scene. Choose the type of scene from the main claim (number, comparison, mechanism, process, risk, abstract metaphor, closing).
- Test: does every shot card have an action and a visible result? Do neighbouring scenes share a template? (`kapilar.py tempo`)

### Animation unrelated to the topic
- Problem: the picture is decoration, unrelated to what is being said.
- Effect: sound and picture drift apart; hard to follow in one listening.
- Principle: show what you say; a concrete object or action enters at its word, does its job, and the result stays readable in the same scene. Do not repeat the sound as text.
- Test: does every sentence match key word ↔ visual event ↔ foley? (`kapilar.py senkron`)

### A word in the subtitles that was never said (ASR insertion)
- Problem: the subtitles contain a word that is not in the speech.
- Effect: the viewer reads something they do not hear and trusts the video less.
- Principle: before rendering, subtitles are tied to the timeline of `transcript.json`, corrected by listening (`prosody.json`); inserted words are removed.
- Test: do the subtitles match the corrected transcript word for word? Is there proof of listening (`listened: true`)?

### Empty title screen
- Problem: a title screen without content; ~4 s of standstill.
- Effect: attention breaks.
- Principle: no standstill longer than 1.5 s; secondary movement goes on for a reason.
- Test: `max_static_sec ≤ 1.5` (warning at 1.2 s in portrait).

### Counter and gauge without a source
- Problem: a counter or gauge showed values nobody measured as if they were results.
- Effect: the picture adds a claim the narrator does not make.
- Principle: a number on screen has a source or stands inside a stylised interface labelled as an example; otherwise show it without a number.
- Test: does every counter or gauge in the storyboard have a `claims` entry or an example label?

### Subtitles that opened too early because of a stretched word
- Problem: the end of a word before a pause was stretched to the next word, so the next word appeared 2 s early.
- Effect: words are read before they are said; the surprise is spoiled.
- Principle: a subtitle group also splits at a gap of 0.9 s or more between word starts; the stretched word is trimmed.
- Test: grouping rule in `kur.py`.

### Scene elements under the subtitles, logo as an empty box
- Problem: parts of a phone, logo, file name and cards went under the subtitle band; a logo without a colour was invisible on white.
- Effect: the object cannot be read at the very moment it is named.
- Principle: in portrait, scene elements end above the subtitle band (y ≤ 1060); a logo is always drawn in a defined colour.
- Test: safe zone in `npx hyperframes check` + viewing.

### Too much movement, repeated visuals
- Problem: constant camera drift and zoom jumps on key words; the same props in many scenes.
- Effect: tiring and dizzying, and the video looks monotonous.
- Principle 1: the screen (camera) stays fixed. No zoom, drift or framing jumps (`A.kamera` is off by default). The movement of objects, a new object, a change of background or a change of scene meets the standstill and 8 s gates.
- Principle 2: use a visualisation pattern (prop + layout) at most twice per video. Vary: chart, map, timeline, illustration, photorealistic image.
- Principle 3: give realistic images more weight (key image + 2.5D layers); consider them first for every concrete object or place.
- Test: no `hareket: true` in the scene HTML; the same `pattern` + `prop` in at most 2 scenes; ask about camera movement and repetition in the viewing.

### Real things with real photos
- Request: for topics such as chip production, real photos of chip and machine; a simulation for the inside; small photos for examples from life.
- Effect: the viewer sees that the thing exists and understands its workings through the simulation.
- Principle: a real photo for what exists, a labelled simulation for invisible inner workings ([scene language §5c](scene-language.md)). No artificial image in place of an existing real photo.
- Test: source check in `kapilar.py`; a source line on screen for every photo; a label on every simulation.

### The look of a ready-made AI template
- Problem: videos made with AI look the same. Typical traces: black background, orange accent, bold Inter, tilted stack of labels, stamp.
- Effect: the viewer recognises the look and moves on without listening.
- Principle: the default look is forbidden ([scene language §3b](scene-language.md)); build the video with one design language of the user's own. Try a few candidates; the user chooses.
- Test: the §3b question in the storyboard; in the viewing, "does this look like a ready-made AI template, and at which second?"

### Less sound wave, more realistic images
- Problem: a sound-wave scene is a cliché of ready-made AI videos.
- Effect: a cliché makes an original language ordinary.
- Principle: a wave at most once and only when the sound itself is the topic. At least half of the time shows realistic images; without a real photo, Gemini makes one ([design language](design-language.md)).
- Test: total length of scenes with realistic images ≥ 50%; wave in ≤ 1 scene.

### Flat drawing looks standard
- Problem: straight lines of one thickness and flat fills.
- Effect: even with original movement the picture looks like a template.
- Principle: a drawing looks as if made from real material: cable lines, wooden fills, concrete background ([details](design-language.md)). Applies to all video skills except lesson videos.
- Test: no flat fill and no straight line of a single thickness in the frames.

### Material that looks flat
- Problem: cable and wood look flat.
- Effect: weak sense of material.
- Principle: every part has thickness, light from one direction and a soft shadow; the colour set comes from `dil.json`.
- Test: the side of the wood and the shadow of the cable are visible; text on wood is readable.

### Constant animation in a screen recording
- Problem: the screen was split in two from start to end and the lower half was filled with animation at almost every sentence. Brand colours were flat. The audio skipped the studio chain.
- Effect: the actual content goes into the background; the picture looks ready-made and the sound like a home recording.
- Principle 1: in a screen recording the screen is the main element. Default: full screen; visuals only where they add something, rare and brief.
- Principle 2: no flat brand or standard colours; shades, light and depth are required.
- Principle 3: the studio audio chain (`ekip-video-edit/scripts/ses_studyo.py`) is the first step of every job.
- Test: split or animated time ≤ 30% of the video; no flat brand fill in the frames; `.studyo.json` exists.
