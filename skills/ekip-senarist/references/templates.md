# ekip-senarist · file templates

Example topic: "Plato's allegory of the cave and social media algorithms" (YouTube, mixed mode).
`[QUOTE: ...]` and `[SOURCE: ...]` are placeholders: the real text comes from G1/G2 and is never invented.

## 1. script.md

```markdown
# <Working title>
Format: YouTube 1920x1080 · target 8–9 min · mode: mixed · narrator: we/you · pace: 140 words/min (estimate)
Main idea: <one sentence>
Promise (first 30 s): <what the viewer will have learned at the end>

## S01 · Hook  (0:00–0:30 · budget ≈ 65 words)
FULL TEXT
Every morning you open your phone.
Did you choose the world you see there?
2400 years ago a philosopher
asked this question with a cave.
[PAUSE]
Today the walls of that cave are screens.
Action: "open your phone" → the lock opens, the feed scrolls · "a cave" → the feed goes dark, shadows appear on the wall

## S02 · What the allegory says  (0:30–1:45 · budget ≈ 160 words)
[SPEAK FREELY]
TALKING POINTS
- Main idea: the chained people see only shadows and take them for reality
- Point: cave, fire, shadows, chains
- Point: one gets out, the light hurts
- Point: he comes back, nobody believes him
FULL TEXT (sensitive)
[QUOTE: Republic, 514a–517a, to be verified in G2]  (Plato, Republic)
Bridge line: So who chooses our shadows?
Action: "shadows" → the shapes on the wall move · "one gets out" → a figure walks towards the light

REELS CANDIDATE · S02 (start: "The chained people..." · end: "...nobody believes him.")
Its own hook: "A 2400-year-old story is about you." · Result: "Not everything we see is real."

## S07 · Closing  (8:00–8:40 · budget ≈ 90 words)
FULL TEXT
<short summary that keeps the promise, in lines of 6–9 words>
Call: Tell me in the comments: what in your feed today was a shadow?
```

## 2. notes.md

```markdown
# <Title> · talking points
S01 Hook — phone = cave wall · question: did you choose what you see?  → bridge: "2400 years ago..."
S02 Allegory — chains, fire, shadows · one gets out · comes back  → bridge: "So who chooses our shadows?"
...
To learn by heart (full text): S01 hook, S02 quote, S07 closing
```

## 3. sahne_plani.json (scene plan)

```json
{
  "thesis": "Like the fire in Plato's cave, algorithms choose what we see; knowing that is the first step out.",
  "format": "youtube",
  "ortak_nesne": "phone: the screen of the same phone changes in every section and switches off at the end",
  "claims": [
    {
      "id": "cave-quote",
      "scope": "S02",
      "source": "[SOURCE: Plato, Republic, 514a–517a; to be verified in G2]",
      "date": "2026-01-01",
      "value": "Short attribution on screen: (Plato, Republic)"
    }
  ],
  "scenes": [
    {
      "id": "S01-hook",
      "voice": "Every morning you open your phone. Did you choose the world you see there?",
      "goal": "Raise the question in the first 3 seconds: who chooses the feed?",
      "action": "At 'open your phone' the lock opens and the feed scrolls; at 'a cave' the screen goes dark and shadows appear.",
      "camera": "Close-up of the screen, slow pull back",
      "sound": "Narration only, short silence when it goes dark",
      "focus": "Phone screen",
      "transition": "The light of the screen turns into the fire in the cave",
      "claims": [],
      "lock": null,
      "reels_adayi": false
    },
    {
      "id": "S02-allegory",
      "voice": "The chained people see only the shadows on the wall and take them for reality.",
      "goal": "Set up the allegory in one picture.",
      "action": "At 'shadows' the shapes on the wall move; at 'one gets out' a figure walks towards the light.",
      "camera": "Wide shot, sideways move following the figure",
      "sound": "Crackling fire, low",
      "focus": "Shadows on the wall",
      "transition": "The light turns into a notification light in the next scene",
      "claims": ["cave-quote"],
      "lock": null,
      "reels_adayi": true
    }
  ]
}
```

There are no `source`/`edit` times; konusarak-video-uretme adds them after recording. `format`: `"reels"` | `"youtube"`. `ortak_nesne` (shared object): text or `null`. `reels_adayi` = Reels candidate.

## 4. title_package.md

```markdown
# Title package
## Titles
Test A: <most direct promise>
Test B: <as a question>
Test C: <as a contradiction>
Spare 1: <...>
Spare 2: <...>
Check: do title + cover + hook make the same promise? Does the script keep it? (yes/no, note)

## Cover text (3–5 words)
<e.g. "Your feed is a cave">

## Hook, first 3 s
<what is said in the first 3 s (≈ 7 words) and the action seen; shorten the first sentence if it runs over>

## Description
<2–3 sentences: promise + what the viewer learns>

## Chapters (YouTube; estimated times, check in the final video)
00:00 <Hook>
00:30 <Allegory>
...

## Bibliography (APA)
[SOURCE: Plato. (year). *Republic* (trans. ...). Publisher.]

## Tags
<8–15 tags, comma-separated>
```

## 5. materials.md

```markdown
# Materials
| Material | Place | Scene | Purpose |
|---|---|---|---|
| Phone screen recording | <path given by the user> | S01 | Scrolling the feed |

# Real photos (documentary style; leave out if not needed)
| Object / place / person | Scene | At which word | English search term | Simulate the inside? |
|---|---|---|---|---|
| Lithography machine | S02 | "machine" | photolithography | yes, light transferring the pattern |

# Missing
| Needed | Scene | What it must show |
|---|---|---|
| Recording of the feed settings | S04 | The moment "you can change the feed too" |
```

## 6. sources.md

```markdown
# Sources
| Claim | Source (URL/reference) | Primary? | Page/section | G2 status |
|---|---|---|---|---|
| The allegory of the cave is in the Republic | [SOURCE] | yes | 514a–517a | correct / fix / remove |
Not verified: <list or "none">
Disputed interpretations: <places with "According to one view..." and the opposing view>
```

## 7. Types of opening

Choose the type whose promise the script keeps. The first sentence can be understood alone, without a greeting or "in this video".

| Type | What the first sentence does | Suits |
|---|---|---|
| Question | asks what the viewer is already asking | Reels, tutorials |
| Short story | starts with a certain moment, place and person | history, philosophy |
| Contradiction | sets two things that both seem true against each other | Reels, analysis |
| False belief | states a common belief and breaks it at once with evidence | technology, science (evidence must be in G1) |
| Middle of the event | enters at the most critical moment, then goes back | essay, making-of |
| Result first | shows the finished result and raises "how?" | app presentation, your own project |
| Opposing view | voices a strong objection honestly | social analysis |
| Open piece | shows a missing piece and says in which section the answer comes | 8–9 min YouTube |

An open piece is always closed; write the scene where it closes into the `goal` field of `sahne_plani.json`.

## 8. shooting_plan.md (only if the user is on camera)

```markdown
| Scene | Length | Position and framing | Free side | Hand | Object and trigger word | Line |
|---|---|---|---|---|---|---|
| S02 | 6 s | left of the screen, chest shot | right | free | scales · "outweighs" | <first sentence> |
| S03 | 4 s | same | right | left palm open at chest height, still for 2 s | drum · "24 hours" | <sentence> |
| S04 | 8 s | same | — | free | none, only the speaker | <sentence> |
```

JSON fields: `"kadraj_konumu": "sol|orta|sag"` (position: left|centre|right), `"el_eylemi": "left palm open, 2 s"` or `null` (hand), `"bos_alan_yonu": "sol|sag|ust|yok"` (free side: left|right|top|none). All as seen on the screen.
