# Claude skills

45 skills for Claude: video production from your own voice, editing, scripts, lesson videos, business ideas, studying,
writing, research and code. Everything is in English. Some skill, script and option names are Turkish; the
[glossary](#glossary) explains them.

A skill is a folder with a `SKILL.md` file. Claude reads it when your request matches its description. You do not have to
call a skill by name, but you can: `/hook-generator`.

## Install

**Claude Code (all skills).** Copy the folders inside `skills/` to `~/.claude/skills/`.

```bash
git clone https://github.com/bitiriciEGE/claude-skills.git
mkdir -p ~/.claude/skills
cp -r claude-skills/skills/* ~/.claude/skills/
```

On Windows (PowerShell):

```powershell
git clone https://github.com/bitiriciEGE/claude-skills.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item claude-skills\skills\* "$HOME\.claude\skills\" -Recurse
```

If you already have a skill with the same name, copying overwrites it. Restart Claude Code afterwards.

**claude.ai or the desktop app (single skills).** Zip one skill folder and upload it in the skill settings. This works for the
skills in the "text only" tables. Skills whose name starts with `ekip-`, and `konusarak-video-uretme`, read files from
neighbouring folders, so install them together with `ekip-ortak`, as in Claude Code.

**Read before you install.** A skill is a set of instructions that Claude follows, and some of these contain scripts. Look
through a skill before you use it, as with any code from the internet.

## Skills

### Video

| Skill | What it does | Needs |
|---|---|---|
| `konusarak-video-uretme` | Turns your voice recording into an animated video; each thing you say appears on that word | ffmpeg, Python, Node.js, WhisperX |
| `ekip-video-edit` | Edits your footage: silences, retakes, private parts, sound, subtitles, animation beside you | ffmpeg, Python, Node.js, WhisperX |
| `ekip-shorts` | Cuts vertical clips from a long recording | ffmpeg, Python, WhisperX |
| `ekip-senarist` | Script, shooting plan and title package before you film | nothing |
| `ekip-referans-analiz` | Analyses a sample video and adds its technique to your library | ffmpeg, Python, yt-dlp |
| `ders-video-uretici` | Narrated Manim lesson videos from course PDFs | ffmpeg, Python, Manim, LaTeX, Google Cloud TTS |
| `ekip-ders-video` | The same with checks by a second model | as above |

### Working with several models

| Skill | What it does | Needs |
|---|---|---|
| `ekip-girisim` | Business idea to feasibility study, demand test, finance workbook and roadmap | Python |
| `ekip-skill` | Creates or improves a skill with a team of models | nothing |
| `ai-hub-ekip` | Team rules for a normal chat in Claude | nothing |
| `ekip-modu` | The same rules for ChatGPT/Codex | nothing |
| `deepseek-worker` | Local MCP server that gives large inputs and mechanical tasks to DeepSeek | Python, your own DeepSeek API key |
| `ekip-ortak` | Not a skill: `CORE.md`, the shared rules of all `ekip-` skills | |

The team skills can ask ChatGPT, Gemini and DeepSeek through an MCP server called `bridge`. **The bridge is not part of this
repository.** Without it Claude plays every role itself and the skills still work. If you have your own bridge, it needs the
tool names listed in `skills/ekip-ortak/CORE.md`.

### Text only: studying, applications, local AI

| Skill | What it does |
|---|---|
| `study-explainer` | Explains course material step by step in your language |
| `emf-networks-teacher` | Electromagnetic fields and circuits from zero, with the German terms |
| `lab-protocol-writer` | Lab reports with error analysis |
| `german-formal-email` | Formal German e-mails |
| `werkstudent-application-tailor` | CV and cover letter for working-student jobs in Germany |
| `arduino-engineering-project-builder` | Arduino projects with wiring, code and safety notes |
| `market-driven-idea-finder` | Business ideas based on real demand where you live |
| `local-ai-advisor` | Plans and offers for local AI systems |
| `local-ai-safety-reviewer` | Safety review of AI agents and MCP servers |

### Text only: writing, research, structure, code

| Skill | What it does |
|---|---|
| `hook-generator` | Opening lines |
| `video-script-generator` | Scripts for any platform |
| `video-editing-planner` | Structure, cuts and pacing |
| `caption-subtitle-formatter` | Readable subtitles |
| `content-repurposing-engine` | One long text into several formats |
| `structured-copywriting-skill` | Marketing text |
| `scqa-writing-framework` | Situation, Complication, Question, Answer |
| `tone-style-enforcer` | One consistent tone |
| `long-form-summary-compressor` | Short summaries |
| `knowledge-structuring-skill` | Order in loose notes |
| `infographic-builder` | Text into an infographic structure |
| `excalidraw-diagram-generator` | Concepts into diagrams |
| `flowchart-decision-builder` | Decision trees |
| `ui-ux-layout-advisor` | Interface layouts |
| `deep-research-synthesizer` | Insights from many sources |
| `source-validation-skill` | How far to trust a source |
| `competitive-intelligence-skill` | Product comparison |
| `onchain-transaction-analyzer` | Explains blockchain transactions |
| `software-architecture` | Architecture before code |
| `architecture-taskloop-manager` | Complex tasks in phases |
| `code-review-skill` | Bugs and improvements |
| `workflow-automation-agent` | A process into steps |
| `skill-creator-meta-skill` | A new skill from an idea |
| `github-push` | Pushes a project to GitHub, checks for secrets first |

## Setup for the video and team skills

1. **Working folder.** Jobs, projects and caches go to `~/ai-hub`. To use another place, set the environment variable `AI_HUB`.
2. **Tools.** Python 3.11+, [ffmpeg](https://ffmpeg.org) on the PATH and Node.js 22.19+. HyperFrames is started through `npx` and
   downloads itself.
3. **Python packages.** `pip install pydantic pillow numpy`. For lesson videos also `pip install manim pymupdf`.
4. **WhisperX**, for word times, in its own environment under `<AI_HUB>/tools/whisperx/.venv` (see the
   [WhisperX instructions](https://github.com/m-bain/whisperX)).
5. **Once, for `konusarak-video-uretme`:** downloads matter.js and four logos, with a checksum for each file.

   ```bash
   python ~/.claude/skills/konusarak-video-uretme/scripts/indir.py
   ```

6. **Lesson videos** use Google Cloud Text-to-Speech through your own `gcloud` login and project. This is a paid service with its
   own prices. `DERS_DIL` sets the language, for example `en-US`; the default is Turkish.

The scripts were developed on Windows 11. They should also run on macOS and Linux, but this has not been tested. There the
voice-trace design needs `SI_FONT` set to a `.ttf` font, because Bahnschrift comes with Windows.

You do not need to type the script commands. Claude runs them when a skill needs them.

## Privacy

- This repository contains no API keys, account names or personal data. Put your own keys into your environment or the
  Windows Credential Manager, never into a skill folder.
- Voice recordings are transcribed on your computer. If you connect other models, what you give them goes to their providers.
- The skills are written to ask before they publish, pay or delete anything.

## Glossary

| Word | Meaning | | Word | Meaning |
|---|---|---|---|---|
| `ekip` | team | | `konusarak video uretme` | making a video by speaking |
| `ortak` | shared | | `ders video uretici` | lesson video maker |
| `girisim` | venture | | `senarist` | script writer |
| `referans analiz` | reference analysis | | `modu` | mode |
| `dikey` / `yatay` | vertical / horizontal | | `is klasoru` | job folder |
| `sahne` | scene | | `altyazi` | captions |
| `ses` / `sessiz` | sound / silent | | `kur.py` | set up the project |
| `hizala.py` | align words with sound | | `ses_kes.py` | cut the sound |
| `kapilar.py` | quality gates | | `foto.py` | find photos |
| `indir.py` | download | | `maliyet.py` | cost |
| `kes.py` | cut | | `deneme.py` | compare takes |
| `kisi.py` | measure the person | | `katman.py` | animation layer |
| `ses_studyo.py` | clean the sound | | `ses_olc.py` | measure the sound |
| `klip.py` | clips | | `incele.py` | examine a video |
| `finans.py` | finance workbook | | `kotu` / `orta` / `iyi` | bad / middle / good |
| `--uygula` | apply | | `--duzelt` | fix |
| `--hedef` | target | | `--ornek` | example or sample |
| `--dil` | language | | `--cihaz` | device |
| `--sadece-liste` / `--sadece-plan` | list only / plan only | | `--kare` | still frames |
| `--profil` | format | | `--uret` | produce |

## Tests

```bash
python -B tests/test_konusarak_pipeline.py
cd skills/deepseek-worker && python -B -m unittest -v test_worker.py
cd ../ders-video-uretici/motor && python -B VL_cekirdek.py test
```

## Licence

[MIT](LICENSE). The textures are CC0, the bundled logos come from [Simple Icons](https://simpleicons.org) (CC0). Logos and
product names are trademarks of their owners. This project is not affiliated with them.
