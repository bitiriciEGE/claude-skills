# On-camera layer: animation that does not cover the screen while the user is in the frame

Goal: in a video where the user appears, the animation works together with their movement or their topic and does not take over the whole screen.
Tools: `scripts/kisi.py` (face, hand, optional person mask) → `kisi.json`; `scripts/katman.py` (placement, drawing, render).
The objects come from the shared library `konusarak-video-uretme/scripts/sablon/assets/mekanik.js`.

## Decide first

Choose the type of visual with the first three questions and stop at the first "yes"; ask question 4 for every visual you chose:
1. Are the words and the face enough? Add nothing.
2. Is it about something real? A small framed real photo ([editing.md](editing.md)).
3. Is it a proportion, comparison, cause and effect, limit or number? A mechanical object.
4. Can it be read at the real output size? If not, first simplify it or move it; if it still cannot be read, use a 3–5 s full-screen scene and return to the face.

The user's own picture is the main visual: the rule that half of the time is realistic imagery does not count for scenes on camera.

At most 3–4 objects per minute; the same mechanism at most twice in a video. One object at a time, with at least 2 s of only the user in between.

## Place

| `yer` | When | When not |
|---|---|---|
| `bos` · `bos:sol/sag/ust/alt` (free: left/right/top/bottom) | Default, for any object tied to the topic; `alt` only at chest height in portrait | The frame is full of the face (the tool says there is no room) |
| `el:sol` · `el:sag` (hand: left/right) | The user opens the hand and holds it still for at least 1.5 s while naming the object | The hand comes close to the face, moves fast or leaves the frame |
| `arka` (behind) | One large object behind the shoulder; at most once per video | The hair edge flickers in the mask: do not use it before you have watched the first 2 s |

Left and right are as seen **on the screen**. The tool rejects an object that enters the face, exceeds 35% of the screen, is shorter than 1.5 s, comes less than 2 s after the previous one or falls into a range without a face measurement. Change the place or the object instead of forcing it with `boyut`.
In a portrait close-up usually only the top or chest height is left; an object at the side needs room in the shot (see below).

## Object

| `nesne` | What the words say | `ayar` (settings) |
|---|---|---|
| `tambur` (drum counter) | one number and unit | `sayi`, `birim` |
| `terazi` (scales) | which one outweighs the other | `sol`, `sag`, `agir: sol/sag/esit` |
| `bobin` (spool) | difference between two amounts (the ratio needs a source) | `sol`, `sag`, `oran: [1, 0.35]` |
| `kaliper` (caliper) | measure, tolerance, margin | `deger`, `enCok`, `yazi` |
| `disli` (gears) | when one turns, the other turns the opposite way | `sol`, `sag` |
| `kam` (cam) | the cause pushes the result | `neden`, `sonuc` |
| `mandal` (latch) | limit, threshold, lock | `yazi` |
| `kiris` (beam) | bending under load, risk | `yazi`, `yuk: 0..1` |
| `devre` (circuit) | works once two parts are connected | `sol`, `sag` |
| `sonum` (damping) | a fluctuation settles | `yazi` |
| `levha` (plate) | only a name, if nothing else fits | `yazi` |

Labels have 1–2 words. A number without a source does not go into `tambur`, `bobin` or `kaliper`.

## Trigger

`t` is the start of the word that names the object (from a new transcript of the cut video). The object enters at that moment and its mechanism starts 0.3 s later.
The object finishes its movement in about 1.4 s and then **stands still**: no swaying or floating while it is read. `son` is the end of the sentence.
For an object in the hand also look at those frames: is the palm really open?

## Patterns

- **Object in the palm:** at "24 hours" a drum turns above the palm. `el` + `tambur`
- **Gap between the fingers:** while two fingers open, `kisi.py --nokta pinch`, `el` + `kaliper`
- **Choosing with a glance:** the user looks to one side and the pan on that side goes down. `bos:<side>` + `terazi`
- **Latch on a nod:** at "okay" the head goes down and the latch falls. `bos` + `mandal`; timed by the word, the nod itself is not measured
- **Gears behind the shoulder:** a process running in the background. `arka` + `disli`
- **Closing circuit:** at the verb "connect". `bos` + `devre`
- **Before/after on the side bench:** two states in the same place, as two layers one after the other

## While filming

- Landscape: sit on one side and leave a shoulder's width free on the other. Portrait: put the phone a little further away so that a quarter of the frame above the head stays empty.
- If an object should sit in the hand, open the palm at chest height, away from the face, and hold it still for 2 s.
- Fixed camera, light from the front. Move at the same moment as the word, then wait.
- With an `ekip-senarist` plan, the fields `kadraj_konumu`, `el_eylemi` and `bos_alan_yonu` come from there.

## Running it

```powershell
$S='../ekip-video-edit/scripts'
python -B "$S/kisi.py" kesik.mp4 work/katman --eller 5.9-9.8
python -B "$S/katman.py" kesik.mp4 work/katman --sadece-plan
python -B "$S/katman.py" kesik.mp4 work/katman --kare 1,3,7
python -B "$S/katman.py" kesik.mp4 work/katman
```

Example `katman.json`:
```json
{"format":"yatay","renk":"gece","katmanlar":[
 {"id":"k1","yer":"bos:sag","nesne":"terazi","ayar":{"sol":"Decoration","sag":"Meaning","agir":"sag"},"t":0.6,"son":3.8},
 {"id":"k2","yer":"el:sol","nesne":"tambur","ayar":{"sayi":"24","birim":"hours"},"t":5.9,"son":8.2}]}
```

- Look at the frames, then render. Subtitles are added **after** the layer; if they collide with an object, move the object.
- The face, hand and `--maske` (176 MB) models are downloaded separately; do not download them without the user's approval. Without a model, `kisi.py` stops with exit code 3. If there is no measurement, `kisi.json` can be written by hand from the frames; say so in the report.
- When `hyperframes check` sees a face in a video, it downloads a model file of about 12 MB into the user folder without asking. Without permission, do not run `check` in such a project; look with `--kare`.
- Limits: head direction is not measured. With several people, the largest face is followed. The mask is made frame by frame, so its edge can flicker.
