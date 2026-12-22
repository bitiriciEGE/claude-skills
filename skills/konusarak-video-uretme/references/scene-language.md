# Scene language: show what you say

This file covers "what is told, and how is it shown". File formats, gates and the timing contract: `technical.md`; measurements and severity: `gates.md`; props and layouts: `library.md`; format rules: `format.md`.

## 1. Main rule: show what you say

The user's voice is the main narration. The recording is not rewritten, and no edit may change a claim in it. The goal is that the viewer follows what the narrator means in one listening.

- **Concrete match.** A concrete object, tool or action enters the screen at its word and does what is said. The action produces a visible change on the object; a scene does not end just because it "was told".
- **The test "would a listener alone understand it?"** Do not repeat on screen what the sound already makes clear; give the unclear part as a picture. A scene that only repeats the spoken sentence, or only decorates it, has failed.
- **One main focus.** One visual focus per scene; at most 3–5 words of emphasis on screen, plus separate, accessible subtitles. With subtitles off, the action must still be readable.
- **Movement tied to emphasis.** Movement follows the emphasis at word time; an object, a direction or a sound can carry over into the next scene.
- **Start → decision → result.** Every scene has a starting state, a decision or action, and a visible result. Write the input, the concrete action and the result first.
- **First three seconds.** Open a concrete question or promise; close it at the end.

## 2. Decision tree from sentence to scene

First find the main claim of the sentence. If there is nothing concrete to show literally, choose a pattern by type of sentence. The pattern is not a template; it decides which relation the picture carries. The examples do not depend on the content: every video uses the object and action of its own topic.

| Core of the sentence | Scene pattern | Example independent of content |
|---|---|---|
| Number, measurement, amount | Live counter, scaled object or grid; the value changes with the speech | A capacity gauge approaches the spoken value along its scale; the counter shows the final value at the same time. |
| Comparison, A–B | A and B in the same frame at the same scale; the difference can be read | Two options side by side on one grid; at the word, one is marked by the property that sets it apart. |
| Mechanism, how it works | Cross-section, laser-scan X-ray, or code left / live preview right | The path through a part becomes visible in section; a change on the left affects the result on the right at once. |
| Process, sequence of steps | Steps triggered in order in one visual world; the camera stays in the same place | Stations on a line start one after another from left to right; each visibly leaves the input for the next. |
| Risk, error, limit | Break, lock or warning; moment of risk and result in the same frame | A connection breaks, locks or lights a warning; source and effect of the break are visible together. |
| Abstract idea, ratio | An everyday object whose workings match | A lever or gate mechanically represents the balance or obstacle in the sentence; the source of the metaphor is noted. |
| Closing | The opening motif, changed to show the result | The opening object returns to the same place, fills up or changes colour; the opening question closes visibly. |

Write the choice with its reason into the shot card. The same pattern cannot be used in two scenes in a row; if it is really needed, change the transition, scale, direction or place.

## 3. Forbidden layouts

- **Box + text + bar alone is not a scene.** Allowed only if it shows a real control, measurement or process and the object changes with the speech.
- **No same template in two scenes in a row.** The same layout, transition and movement count as a template; changing the title does not change it.
- **No filler movement.** Random waves, spinning circles, swinging lamps, unrelated landscapes, list animations, fake gauges. Movement that explains neither a thought nor the state of an object is removed.
- **Text cannot carry a scene alone.** The relation, change or result must be readable without text.

## 3b. Avoid the "AI video" look

Without direction, a model always falls back to the same look, and viewers recognise it and move on. These are not used by default:

- a tilted stamp on the screen and exclamations such as "INCREDIBLE!"; a large headline on a tilted white label
- dark or gradient background + a single orange/yellow accent + bold Inter; faint grid lines
- one flat vector icon in the middle with a word highlighted by a coloured box below; a pill-shaped badge on top
- every element entering with the same "pop", a whoosh/pop sound on every entry
- sound wave / audiogram: at most once, only when the sound is the topic
- the same cards multiplied as a fan or stack
- purple/indigo gradient, frosted glass card, glowing blobs in the background
- a bouncing spring on every entry (`backOut`), evenly spaced staggered entries
- an object that sways or floats while it is read: the movement ends and the object stands still

One of these is used only if the words are about that very thing (a real seal, a real pile), and once per video.
When the plan is done, ask: "Could this frame come from another AI video?" If so, rebuild the scene.
Keep the user's voice, text and opinion; do not have topic and text written by a generic prompt.

## 4. Proof and storytelling

- **Trace of a failed attempt.** A failed attempt is not deleted; a red trace, a `not yet` state or a `WEAK` gauge stays visible until the solution. Then the old trace and the new result are readable in the same frame.
- **Result and mechanism in one frame.** If a claim is shown, its mechanism and result appear together: split screen, laser X-ray, code left / live preview right, or cross-section.
- **Self-referential proof.** At 2–3 moments show the data of that very moment: the real transcript of that second, the running code of that scene or a real production counter. While transition code is visible, the same transition runs. Values that only represent something carry the label `ÖRNEK/SKEÇ` (example/sketch) or its equivalent in the language of the video.
- **Numbers.** A counter, gauge or percentage without a source is never shown as a real measurement: either write the source into `claims`, or label the interface as an example and show only the idea (up/down). Showing it without a number (hearts burst out, a pile grows) is often more honest.
- **Claim record.** The thesis (`thesis`) is one sentence. Each claim has source URL, date, scope and the short wording for the screen in `claims`. Personal experience is kept apart from measured results; a number without a source does not appear.
- **Source time and edit time are separate.** `source` is the range in the original recording, `edit` the range in the film. Subtitles and shots move to edit time; do not mix the two.
- **Locks.** Sections that carry the meaning are locked with `lock`; from then on picture, sound, subtitles and inner timing are kept. A locked section is not produced again.

## 5. Visual language and system

- **Palette.** 1 main background, 1 warm accent and 1–2 functional colours. Red = problem or error, green = confirmation. Number and role of colours stay the same through the film.
- **Background polarity shock.** Every 10–15 seconds the background switches dark ↔ light ↔ full accent colour, at a boundary in the story.
- **Section transitions.** Halftone, breaking glass, colour wipe or curtain at large boundaries. For sub-steps a hard cut or `spring` is enough; do not repeat the same transition in every scene.
- **Secondary movement.** No standing frames, but movement has a reason: the interface working, cursor, counter, finite particles. Breathing or pulsing loops, click rings and everything sliding and fading in look "generated" and are forbidden.
- **Motion craft (HyperFrames motion.md).** Arrivals have a long tail (`expo.out`), exits take 50% of the entry and accelerate (`power3.in`); camera and colour floods go both ways (`power2.inOut`). Spring only on position and scale, never on opacity. The next element starts at 30–50% of the previous one. A line to be read stays 0.5 s + 0.3 s per word; the closing line at least 2 s. 3–5 kinds of transition per film, each with a reason on screen (object turns into the world, colour flood, whip, morph, iris from a click).
- **Live progress object.** Instead of a plain progress bar, one thematic object that updates with the real step: in portrait a card with a clock, a stamped step card or corner telemetry; in landscape a section tower or map whose active layer lights up.
- **Stylised interface.** Simple; shows only the element in the sentence and carries the example/sketch label. Logos are real vectors, never drawn by a model. Price or version claims get a dated footnote.
- **Realistic key image.** First look for a real photo of what exists (§5c). Use a realistic Gemini key image when there is none or the scene is fictional; a depth map and layers give a 2.5D camera, and graphics can pass behind the subject. If not needed, prefer code-based animation.
- **No characters.** No characters, talking heads, avatars or stock laptop people. Optionally a small reacting object (cursor, status indicator) that does not cover the screen.
- **Forbidden list.** Neon, purple gradient, glassmorphism, shiny plastic 3D, emoji, stock laptop people, characters/talking heads, copies of screenshots, box + text + bar alone, the same template twice in a row.

## 5b. Connected, living scenes

The camera is fixed; in all of these the object carries the movement. Names in code: [library](library.md).

- **Scenes connect.** A scene starts by taking over the previous object in the same place and state, or the object turns into a new state: a window opens out of the clicked icon (`A.iris`), the icon settles in the title, the document flies to the window (`A.tasi`). Write the carried object into `tasinan`. In portrait at least half of the transitions have one; leave it empty when the section changes.
- **Command → click → live result.** If a tool is explained, the command is typed, the cursor presses at the key word and the result runs in the same card (`A.komut`). A window with only typed text is an unfinished scene.
- **Physics.** When the words describe piling, pouring, colliding or throwing, the objects really fall (`A.fizik`, Matter.js). It is not decoration. A pile must have settled before the key word.
- **Hand-drawn emphasis.** The problem spot is circled with an ellipse at the key word, a relation is drawn as a line (`A.elips`, `A.bag`, ≤ 0.5 s). It fades when the problem is solved. At most one ellipse per scene.
- **Subtitles do not repeat.** Large text on screen (title, bubble) is written exactly into `ekran_yazisi`; kur.py hides a subtitle group that carries the same words (≥ 60%).
- **Reels tempo.** In portrait a new event at least every 2.5 s on average and at most 4 s between two events. No such rule in landscape.

## 5c. Documentary narration: real photo and simulation

If something from the real world is described (machine, place, person, event, product, production process), the viewer first sees the real thing.

| Topic | On screen | How |
|---|---|---|
| Exists and can be photographed | Real photo | `scripts/foto.py` |
| Invisible structure or process (inside a chip, current, signal) | Simulation in code | A photo of the real thing beside it, label `SIMULATION` (simulation); "not to scale" if so |
| No photo found, or an abstract scene | Gemini image | Never presented as a photo of a certain real machine, person or event; labelled "AI image" |
| App, website | Stylised interface | No screenshots |

- **Amount:** at least half of the time is realistic imagery. Without a photo, have Gemini make one ([how](design-language.md)).
- **Order:** real photo → the named part, by marker or ellipse → the simulation that opens from that part. The part's name appears at its word (`A.isaret`).
- **Size:** the main topic in a large frame; a passing example as a small photo from the side that leaves when done.
- **Movement:** fixed screen, no zoom inside the photo. It arrives as if laid on a table, then the markers work. The same photo in at most two scenes.
- **Accuracy:** the photo must show the thing itself. If there is only something similar, say on screen what it is ("university laboratory"). Read the file's description before you choose it.
- **Doubtful speech recognition:** if the name of an object does not fit the topic, correct it from the context and tell the user.
- **Portrait:** the photo stays in the safe area above the subtitle band; set the crop with `data-konum`.

## 6. Shot card and storyboard

- **One shot card per sentence.** Source and edit time, key word, main claim, visual contribution, pattern, prop, action, camera, foley and any proof note go into the `shot-card.json` schema. No empty fields; write `yok` (none) explicitly.
- **Plan before code.** Make the board (`storyboard_draft.json`, shot cards) and a still contact sheet. Check transitions, repetition, match of sentence and picture, and text overflow; no code before approval.
- **Quality gate.** `max_static_sec ≤ 1.5`, `max_words_per_frame ≤ 12`, `beat_interval ≤ 8 s`, movements per 10 s; in portrait a standstill above 1.2 s is a warning. Repeated patterns and forbidden layouts are flagged.
- **Approval.** In `review` mode `approval.json` is taken for the current `storyboard_final.json`; the approval digest is the file's SHA-256, so a changed plan invalidates it. After approval the audio cut is applied and production starts.

## 7. One GPT critique

One critique before any storyboard code. It checks in this order: thesis, claims and sources, correctness of measurements and numbers, order of the story, match of sentence and scene, repeated patterns and forbidden templates. Decisions go into `critique.json`, are applied once and give `storyboard_final.json`. GPT does not invent new scenes; it only checks the draft and proposes corrections with reasons.

## 8. Showing prices and measurements

- Compare the same unit and the same tier. API price, subscription, credits and real token use are different things.
- `claims` holds model/version, provider, input/output, cache state, period and date of the tariff.
- Show hourly or weekly cost only with an explicit volume and price condition. If you have not measured the same task, do not present a price table as a test of efficiency or quality. Choose few numbers and put the full conditions in a footnote.
- Do not promise cache hits; claim no saving without a comparative measurement.

## 9. Preview quality

Check frames that miss the meaning, missing sources, wrong associations, readability on a narrow screen, sync, continuity of speech, audio level and the identity of the last version. Turn feedback into a principle that does not depend on the content and write it into `principles.md`; on the second repetition it becomes a code gate.
